"""Fit skin marks to task surfaces using the native arm.

Marks come from markPad in action.mjs. A successful fit says only that the
specified material points and pad orientations are reachable. Search both
meshes again. Check clearance, contacts, support and the whole trajectory.
"""
from dataclasses import dataclass

import mujoco as mj
import numpy as np
from scipy.optimize import least_squares

from examples.fit.coordination import FLEXION, Coordination


def _vector(v, *, unit=False):
    a = np.asarray(v, dtype=float)
    if a.shape != (3,) or not np.isfinite(a).all():
        raise ValueError('Expected finite 3D vector')
    if unit and abs(np.linalg.norm(a) - 1) > 1e-6:
        raise ValueError('Expected unit direction')
    return a


def palm_axes(wrist, index, middle, little, side):
    """Palmar, radial and distal axes from wrist and three MCP positions.

    The distal axis points to the middle knuckle. Project little-to-index
    across the palm, removing the distal component. Use the same convention
    for an observed hand and the model. Positions can be in any length unit.
    """
    if side not in ('r', 'l'):
        raise ValueError('Specify r or l')

    def direction(v):
        length = np.linalg.norm(v)
        if not length > 1e-8:
            raise ValueError('Degenerate palm landmarks')
        return v / length

    distal = direction(_vector(middle) - _vector(wrist))
    across = _vector(index) - _vector(little)
    radial = direction(across - distal * (across @ distal))
    palmar = np.cross(radial, distal) * (1 if side == 'r' else -1)
    return np.array([palmar, radial, distal])


@dataclass(frozen=True)
class PalmTarget:
    """Match one world direction in the observed anatomical frame.

    E.g. take world up in an instrumented demonstration or the normal
    to an observed panel. Rotation about this direction stays free.
    """

    profile: tuple[float, float, float]
    world: tuple[float, float, float]
    cosine: float

    def __post_init__(self):
        _vector(self.profile, unit=True)
        _vector(self.world, unit=True)
        if not 0 < self.cosine < 1:
            raise ValueError('Specify a positive palm cosine below one')


@dataclass(frozen=True)
class PadTarget:
    """A marked point, its desired position (mm) and direction into the part.

    Specify the skin location including any deliberate air gap. The cosine
    bounds the angle between the anatomical flexor side and the push.
    """

    mark: dict
    point: tuple[float, float, float]
    into: tuple[float, float, float]
    cosine: float

    def __post_init__(self):
        _vector(self.point)
        _vector(self.into, unit=True)
        if not 0 < self.cosine < 1:
            raise ValueError('Specify a positive pad cosine below one')
        if self.mark['body'] not in (9, 15, 19, 23, 27):
            raise ValueError('Expected distal body')
        _vector(self.mark['axis'], unit=True)
        total = 0.
        for term in self.mark['terms']:
            if not (isinstance(term['j'], int) and 1 <= term['j'] < 28 and 0 <= term['w'] <= 1):
                raise ValueError('Invalid skin binding')
            _vector(term['p'])
            total += term['w']
        if abs(total - 1) > 1e-6:
            raise ValueError('Expected normalized skin weights')


def fit_contacts(arm, setup, side, q, targets, *, freedom, tolerance, coordination,
                 obstacles, palm=None):
    """Fit one or more pad targets at once, from an observed or authored seed.

    freedom is a 27-vector of relative angular excursions. Use zero to lock
    an angle. Nonzero entries scale the penalty for leaving the seed, in
    radians. coordination weights the measured MCP/PIP cost relative to
    the seed. Use zero to compare without it. The previous solution can
    seed the next frame. Pass Obstacles for the work scene, or explicitly
    pass None for a reach-only comparison. Supply a PalmTarget when a
    reference constrains more than the contacts.
    """
    if not targets or not all(isinstance(t, PadTarget) for t in targets):
        raise ValueError('Expected pad targets')
    if not np.isfinite(tolerance) or tolerance <= 0:
        raise ValueError('Specify a positive endpoint tolerance in mm')
    if not np.isfinite(coordination) or coordination < 0:
        raise ValueError('Specify a nonnegative coordination weight')
    if obstacles is not None and obstacles.arm is not arm:
        raise ValueError('Use the same native arm for search and obstacles')
    seed = np.asarray(q, dtype=float)
    xyz, basis = arm.pose(setup, side, seed)
    if palm is not None:
        wrist = arm.radius + 1
        # MCP locations are fixed relative to MyoArm's lunate. Work in
        # the hand's local frame so reflection changes no angle signs.
        axes = palm_axes(*xyz[arm.radius + np.array([1, 13, 17, 25])], side)
        local_up = basis[wrist].T @ axes.T @ palm.profile
    freedom = np.asarray(freedom, dtype=float)
    if (freedom.shape != seed.shape or not np.isfinite(freedom).all()
            or np.any(freedom < 0) or not freedom.any()):
        raise ValueError('Specify nonnegative freedom for each independent joint')
    active = np.flatnonzero(freedom)
    if coordination:
        prior = Coordination()
        preference = prior.matrix @ np.eye(27)[FLEXION][:, active]
    frame = setup.frame(side)
    turn = np.linalg.det(frame) * frame
    m, d = arm.model, arm.data
    rates = arm.expand[:, active]
    linear, angular = np.empty((2, 3, m.nv))

    def pose(x):
        angles = seed.copy()
        angles[active] = x
        xyz, basis = arm.pose(setup, side, angles)
        rows = []
        jac = []
        for target in targets:
            p, dp = np.zeros(3), np.zeros((3, len(x)))
            for term in target.mark['terms']:
                body = arm.radius + term['j']
                offset = term['p']
                p += term['w'] * (xyz[body] + basis[body] @ offset)
                local = d.xpos[body] + .001 * d.xmat[body].reshape(3, 3) @ offset
                mj.mj_jac(m, d, linear, None, local, body)
                dp += term['w'] * 1000 * frame @ linear @ rates
            body = arm.radius + target.mark['body']
            n = basis[body] @ target.mark['axis']
            mj.mj_jacBody(m, d, None, angular, body)
            spin = turn @ angular @ rates
            # Give an orientation miss a fingertip-scale moment arm.
            slack = n @ target.into - target.cosine
            rows.extend([p - target.point, [10 * min(0., slack)]])
            jac.extend([dp, 10 * (slack < 0.) * np.cross(n, target.into) @ spin])
        if palm is not None:
            n = basis[wrist] @ local_up
            mj.mj_jacBody(m, d, None, angular, wrist)
            slack = n @ palm.world - palm.cosine
            rows.append([40 * min(0., slack)])
            jac.append(40 * (slack < 0.) * np.cross(n, palm.world) @ turn @ angular @ rates)
        if obstacles is not None:
            distances, derivative = obstacles.evaluate(setup, side, xyz, basis, rates)
            rows.append(distances)
            jac.append(derivative)
        if coordination:
            rows.append(weight * coordination * prior.cost(angles[FLEXION]))
            jac.append(weight * coordination * preference)
        rows.append(weight * (x - seed[active]) / freedom[active])
        jac.append(np.diag(weight / freedom[active]))
        return np.concatenate(rows), np.vstack(jac)

    # Cache only identical residual/Jacobian queries of this solve.
    x = seed[active]
    bounds = arm.bounds[active].T
    for weight in (1., .001):
        previous = None

        def evaluate(candidate):
            nonlocal previous
            if previous is None or not np.array_equal(candidate, previous[0]):
                previous = (candidate.copy(), *pose(candidate))
            return previous[1:]

        x = least_squares(lambda y: evaluate(y)[0], x, jac=lambda y: evaluate(y)[1],
                          bounds=bounds).x
    residuals = pose(x)[0]
    errors = residuals[:4*len(targets)].reshape(-1, 4)
    gap = np.linalg.norm(errors[:, :3], axis=1).max()
    if not (gap <= tolerance and min(errors[:, 3]) >= -1e-4):
        raise ValueError(f'Unresolved pad target, {gap:.6g} mm, '
                         f'cosine shortfall {-min(errors[:, 3])/10:.6g}')
    if palm is not None and residuals[4*len(targets)] < -1e-4:
        raise ValueError('Unresolved palm orientation')
    if arm.body_gap()[0] < 0:
        raise ValueError('Torso or arm collision at pad target')
    result = seed.copy()
    result[active] = x
    if obstacles is not None:
        xyz, basis = arm.pose(setup, side, result)
        misses, _ = obstacles.evaluate(setup, side, xyz, basis, rates)
        if min(misses) < -tolerance:
            raise ValueError(f'Unresolved clearance, {-min(misses):.6g} mm')
    return result
