"""Static equilibrium of a specified set of touching rigid bodies, in mm and N."""
import math
from dataclasses import dataclass
from typing import Literal

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

Vector = tuple[float, float, float]


@dataclass(frozen=True)
class PointLoad:
    body: str
    point_mm: Vector
    force_N: Vector
    couple_Nmm: Vector = (0., 0., 0.)


@dataclass(frozen=True)
class PointContact:
    """Normal points into body. Other receives the opposite force (None is ground)."""
    body: str
    point_mm: Vector
    normal: Vector
    friction: float
    other: str | None = None
    normal_limit_N: float | None = None


@dataclass(frozen=True)
class Balance:
    status: Literal['possible', 'impossible', 'unresolved']
    forces_N: tuple[Vector, ...] | None
    detail: str
    peak_MPa: float | None = None


def _vector(v):
    a = np.asarray(v)
    if a.shape != (3,) or a.dtype.kind not in 'iuf' or not np.isfinite(a).all():
        raise ValueError('Expected three finite coordinates')
    return a.astype(float)


def _coefficient(x):
    if np.asarray(x).dtype.kind not in 'iuf' or np.ndim(x) or not math.isfinite(x) or x < 0:
        raise ValueError('Friction and force limits must be finite and nonnegative')
    return float(x)


def _area(x):
    if np.asarray(x).dtype.kind not in 'iuf' or np.ndim(x) or not math.isfinite(x) or x <= 0:
        raise ValueError('Use positive finite patch areas in square millimetres')
    return float(x)


def _wrenches(loads, contacts):
    """Stack six equilibrium rows per body. Centre and scale moments locally."""
    points = {}
    for item in loads + contacts:
        pair = [item.body]
        if isinstance(item, PointContact) and item.other is not None:
            if item.other == item.body:
                raise ValueError('A body cannot support itself')
            pair.append(item.other)
        for name in pair:
            if not isinstance(name, str) or not name.strip():
                raise ValueError('Each free body needs a name')
            points.setdefault(name, []).append(_vector(item.point_mm))

    origins = {k: np.mean(p, axis=0) for k, p in points.items()}
    lengths = {k: np.max(np.abs(p-origins[k])) or 1. for k, p in points.items()}
    rows = {name: slice(6*i, 6*i+6) for i, name in enumerate(points)}

    def wrench(name, p, f):
        arm = (p-origins[name])/lengths[name]
        return np.concatenate([f, np.cross(arm, f)], axis=-1)

    target = np.zeros(6*len(points))
    for load in loads:
        w = wrench(load.body, load.point_mm, _vector(load.force_N))
        w[3:] += _vector(load.couple_Nmm) / lengths[load.body]
        target[rows[load.body]] -= w

    blocks = []
    for c in contacts:
        block = np.zeros((len(target), 3))
        block[rows[c.body]] = wrench(c.body, c.point_mm, np.eye(3)).T
        if c.other is not None:
            block[rows[c.other]] = -wrench(c.other, c.point_mm, np.eye(3)).T
        blocks.append(block)
    scale = np.max(np.abs(target)) or 1.
    return target / scale, blocks, scale


def _rays(n, mu, sides, outer):
    """Every ray carries one unit of compression. Zero friction needs one ray."""
    if not mu:
        return n[None, :]
    u = np.cross(n, np.eye(3)[np.argmin(abs(n))])
    u /= np.linalg.norm(u)
    v = np.cross(n, u)
    angle = np.arange(sides)[:, None] * (2 * math.pi / sides)
    radius = mu / math.cos(math.pi / sides) if outer else mu
    return n + radius * (np.cos(angle) * u + np.sin(angle) * v)


# Dimensionless numerical controls, independent of manufacturing tolerances.
_OPTIONS = {'primal_feasibility_tolerance': 1e-9, 'dual_feasibility_tolerance': 1e-9}


def _separate(target, blocks, cones, limits, bounds, sides):
    """Test infeasibility independently with a separating direction (LP dual)."""
    outer = np.hstack([block @ _rays(n, mu, sides, True).T
                       for block, (n, mu, _) in zip(blocks, cones)])
    # Seek a direction in which required effort exceeds the maximum available.
    # An unlimited contact must contribute <= 0. Maximise slack on those rays.
    # A capped contact contributes at most its cap times its best positive ray.
    strict = 1.-limits.sum(axis=0)
    constraints = np.block([[outer.T, -limits.T, strict[:, None]],
                            [-target[None, :], bounds[None, :], np.zeros((1, 1))]])
    dual = linprog(np.r_[np.zeros(len(target)+len(bounds)), -1.],
                   A_ub=constraints, b_ub=np.r_[np.zeros(outer.shape[1]), -1e-6],
                   bounds=[(-1., 1.)]*len(target)+[(0., None)]*len(bounds)+[(0., 1.)],
                   method='highs-ipm', options=_OPTIONS)
    ambiguous = 'No separation established. Try more sides or test the input range.'
    if not dual.success:
        return Balance('unresolved', None, ambiguous if dual.status == 2 else dual.message)

    # Recheck against the round Coulomb cones. Even a small positive dual
    # error multiplied by an unlimited compression is unbounded.
    direction = dual.x[:len(target)]
    gap = direction @ target
    for block, (n, mu, cap) in zip(blocks, cones):
        v = direction @ block
        normal = v @ n
        best = normal + mu*np.linalg.norm(v-normal*n)
        if cap is not None:
            gap -= cap*max(0., best)
        elif not best <= 0.:
            return Balance('unresolved', None, ambiguous)
    if np.isfinite(gap) and gap > 1e-7:
        return Balance('impossible', None, 'No contact forces can balance this specified load and moment.')
    return Balance('unresolved', None, ambiguous)


def equilibrium(loads, contacts, *, sides=32, areas_mm2=None) -> Balance:
    """Can these closed point contacts balance every body's forces AND moments?

    Supply weight explicitly. All inputs in one world frame. Friction is static
    Coulomb friction. No adhesion, contact moments or automatic contact detection.
    The returned forces act on contact.body, in input order. They are ONE
    distribution of least total normal load for an inscribed friction polygon.
    Alternatively pass one area per contact (None for e.g. a pivot) to
    minimise the largest normal load per area. Each area must represent a
    distinct patch that can actually carry load. This is ideal redistribution,
    with no elasticity or penalty for squeezing or sliding to make contact.
    A possible balance need not be stable, attainable or robust.
    """
    loads, contacts = tuple(loads), tuple(contacts)
    if not loads or not contacts:
        raise ValueError('Supply loads and closed contacts')
    if type(sides) is not int or sides < 4:
        raise ValueError('Use at least four polygon sides')
    target, blocks, scale = _wrenches(loads, contacts)
    cones = []
    for c in contacts:
        n = _vector(c.normal)
        norm = math.hypot(*n)
        if not norm or not math.isfinite(norm):
            raise ValueError('Expected a finite nonzero contact normal')
        cap = None if c.normal_limit_N is None else _coefficient(c.normal_limit_N)/scale
        cones.append((n/norm, _coefficient(c.friction), cap))

    rays = [_rays(n, mu, sides, False) for n, mu, _ in cones]
    a = np.hstack([block @ r.T for block, r in zip(blocks, rays)])
    ends = np.cumsum([0]+[len(r) for r in rays])
    limited = [i for i, (_, _, cap) in enumerate(cones) if cap is not None]
    limits = np.zeros((len(limited), a.shape[1]))
    for row, i in enumerate(limited):
        limits[row, ends[i]:ends[i+1]] = 1.
    bounds = np.array([cones[i][2] for i in limited])
    count = a.shape[1]
    objective = np.ones(count)
    matrix, rhs = limits, bounds
    if areas_mm2 is not None:
        areas = np.array([0. if x is None else _area(x) for x in areas_mm2])
        if len(areas) != len(contacts) or not np.any(areas):
            raise ValueError('Supply one area or None per contact and at least one patch')
        # One sparse row per patch. The sum of the ray coefficients is
        # compression. With thousands of patches a dense matrix won't fit.
        indices = np.flatnonzero(areas)
        row = np.repeat(np.arange(len(indices)), np.diff(ends)[indices])
        col = np.flatnonzero(np.repeat(areas > 0, np.diff(ends)))
        pressure = csr_matrix((np.r_[np.ones(len(row)), -areas[indices]],
                              (np.r_[row, np.arange(len(indices))],
                               np.r_[col, np.full(len(indices), count)])),
                              shape=(len(indices), count+1))
        matrix = vstack((np.column_stack((limits, np.zeros(len(bounds)))), pressure))
        rhs = np.r_[bounds, np.zeros(len(indices))]
        a = np.column_stack((a, np.zeros(len(target))))
        objective = np.r_[np.zeros(count), 1.]
    result = linprog(objective, A_eq=a, b_eq=target, A_ub=matrix,
                     b_ub=rhs, method='highs-ipm', options=_OPTIONS)
    if areas_mm2 is not None and result.status == 4:
        # HiGHS IPM can report a solve error on a plainly infeasible
        # pressure problem (e.g. the centre of load outside two feet).
        result = linprog(objective, A_eq=a, b_eq=target, A_ub=matrix,
                         b_ub=rhs, method='highs-ds', options=_OPTIONS)
    if result.status == 2:
        return _separate(target, blocks, cones, limits, bounds, sides)
    if not result.success:
        return Balance('unresolved', None, result.message)

    x = np.maximum(0., result.x)
    weights = x[:count]
    forces = [weights[ends[i]:ends[i+1]] @ r for i, r in enumerate(rays)]
    residual = sum(block @ f for block, f in zip(blocks, forces))-target
    error = np.max(abs(residual.reshape(-1, 6)), axis=1)
    demand = np.max(abs(target.reshape(-1, 6)), axis=1)
    peak = None
    if areas_mm2 is not None:
        # Check the forces on the actual patches, including any clipping
        # of tiny negative coefficients and the rescaling of the loads.
        peaks = [np.dot(cones[i][0], forces[i])/areas[i] for i in indices]
        peak = float(max(peaks)*scale)
        if not math.isfinite(peak) or max(peaks) > x[-1]*(1+1e-7)+1e-10:
            return Balance('unresolved', None, 'Pressure check failed.')
    if (np.all(error <= 1e-8*np.where(demand, demand, 1.))
            and np.all(limits @ weights <= bounds*(1+1e-8))
            and np.isfinite(np.array(forces)*scale).all()):
        return Balance('possible', tuple(tuple(map(float, f*scale)) for f in forces),
                       'One possible static balance. Check required preload, play and stability separately.',
                       peak)
    return Balance('unresolved', None, 'Reaction check failed.')
