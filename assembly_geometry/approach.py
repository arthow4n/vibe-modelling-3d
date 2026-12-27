"""Locate the first touch on a straight approach from outside."""
from dataclasses import dataclass
from itertools import product
import math

import cadquery as cq
import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Precision import Precision
from OCP.TopLoc import TopLoc_Location

from .configuration import geometry, members
from .queries import _checked_gap

# Projection roundoff in mm at desktop scale. This is not a fit allowance.
_ROUNDING = 1e-10
_CONFUSION = Precision.Confusion_s()


def _direction(from_side):
    z = np.asarray(tuple(from_side), dtype=float)
    length = math.hypot(*z) if z.shape == (3,) else 0
    if not math.isfinite(length) or not length:
        raise ValueError('Expected a finite nonzero direction')
    return z/length


@dataclass(frozen=True)
class BallContact:
    """A first-touch witness. Normal points from the ball INTO the object."""
    offset_mm: float
    center_mm: tuple[float, float, float]
    point_mm: tuple[float, float, float]
    normal: tuple[float, float, float]


class ContactSurface:
    """Snapshot native geometry once to try different ball sizes and approaches."""

    def __init__(self, obstacle):
        source = geometry(obstacle)
        if source.isNull() or not source.isValid() or next(members(source), None) is None:
            raise ValueError('Expected nonempty valid geometry')
        self._shape = source.copy(mesh=False)
        b = self._shape.BoundingBox()
        self._corners = tuple(cq.Vector(*p) for p in product(
            (b.xmin, b.xmax), (b.ymin, b.ymax), (b.zmin, b.zmax)))

    def touch(self, center_mm, *, radius_mm, from_side) -> tuple[BallContact, ...]:
        """Approach the target centre from far outside, as in first_touch_offset.

        Returns representative tied witnesses, or () for a miss. Positive
        offset means early contact. A graze need not block travel. Assumes
        desktop-scale CAD. Tangencies and near ties are kernel-sensitive.
        """
        coords = np.asarray(tuple(center_mm))
        if coords.shape != (3,) or coords.dtype.kind not in 'iuf' or not np.isfinite(coords).all():
            raise ValueError('Expected three finite coordinates for the ball centre')
        if (np.ndim(radius_mm) or np.asarray(radius_mm).dtype.kind not in 'iuf'
                or not math.isfinite(radius_mm) or radius_mm <= _CONFUSION):
            raise ValueError('Use a positive finite radius above kernel resolution')
        r = float(radius_mm)
        origin = cq.Vector(*coords)
        direction = cq.Vector(*_direction(from_side))
        projections = [(p-origin).dot(direction) for p in self._corners]
        start, end = max(projections)+r+1., min(projections)-r-1.
        if not all(math.ulp(x) < _CONFUSION for x in (*coords, start, end)):
            raise ValueError('Cannot resolve approach at this coordinate scale')

        def at(offset):
            return origin + direction.multiply(offset)

        distance = BRepExtrema_DistShapeShape()
        distance.LoadS2(self._shape.wrapped)

        def gap(shape):
            distance.LoadS1(shape.wrapped)
            if not distance.Perform():
                raise ValueError('Kernel distance calculation did not complete')
            return _checked_gap(distance)

        # Distance cannot decrease by more than the distance travelled.
        # Usually only a few point queries are needed, even for a thin stop.
        offset = start
        for _ in range(12):
            step = gap(cq.Vertex.makeVertex(*at(offset))) - r
            if abs(step) < _CONFUSION/10:
                break
            if step < 0:
                raise ValueError('Distance advance crossed the surface')
            offset -= step
            if offset < end:
                return ()
        else:
            # Near grazing, point advances can stall. The minimum over the
            # entire centre path so far is monotone, even across many gaps.
            top = at(start)

            def clear(h):
                return gap(cq.Edge.makeLine(top, at(h))) > r + _ROUNDING

            if clear(end):
                return ()
            while start-end > 2*_CONFUSION:
                middle = (start+end)/2
                if clear(middle):
                    start = middle
                else:
                    end = middle
            offset = start
            gap(cq.Vertex.makeVertex(*at(offset)))

        center = at(offset)
        hits = []
        for i in range(1, distance.NbSolution()+1):
            point = cq.Vector(distance.PointOnShape2(i).Coord())
            delta = point-center
            if not (delta.Length > 0 and abs(delta.Length-r) <= 10*_CONFUSION):
                raise ValueError('Kernel witness is off the approaching ball')
            hits.append(BallContact(offset, center.toTuple(), point.toTuple(), delta.normalized().toTuple()))
        return tuple(hits)


def _triangles(obj, deflection, basis):
    shape = geometry(obj)
    if shape.isNull() or not shape.isValid():
        raise ValueError('Invalid input geometry')
    if any(not part.Faces() for part in members(shape)):
        raise ValueError('Approach needs surfaces on every member')
    # Never inherit an old triangulation or mutate a future export.
    shape = shape.copy(mesh=False)
    mesh = BRepMesh_IncrementalMesh(shape.wrapped, deflection, False, .19, False)
    if not mesh.IsDone():
        raise ValueError('Surface tessellation failed')
    triangles = []
    for face in shape.Faces():
        loc = TopLoc_Location()
        data = BRep_Tool.Triangulation_s(face.wrapped, loc)
        if data is None or not data.NbTriangles():
            raise ValueError('A surface is missing from the approach')
        tr = loc.Transformation()
        points = np.array([data.Node(i+1).Transformed(tr).Coord() for i in range(data.NbNodes())])
        indices = np.array([t.Get() for t in data.Triangles()])-1
        faces = (points @ basis)[indices]
        # Spherical poles, for example, can have repeated mesh vertices.
        normals = np.cross(faces[:, 1]-faces[:, 0], faces[:, 2]-faces[:, 0])
        keep = np.any(normals != 0, axis=1)
        if not keep.any():
            raise ValueError('Surface has no non-degenerate triangles')
        triangles.append(faces[keep])
    if not triangles:
        raise ValueError('No surfaces')
    tri = np.concatenate(triangles)
    if not np.isfinite(tri).all():
        raise ValueError('Invalid mesh coordinates')
    return tri


def _offsets(a, b):
    # Moving triangle A + s Z. Each axis restricts s to an interval where
    # the projections overlap. The largest common s is first touch from +Z.
    # Include in-plane axes for coplanar triangles. See Eberly, Method of
    # Separating Axes, sections 5, 6 and 9.
    ea = np.roll(a, -1, axis=1)-a
    eb = np.roll(b, -1, axis=1)-b
    na, nb = np.cross(ea[:, 0], ea[:, 1])[:, None], np.cross(eb[:, 0], eb[:, 1])[:, None]
    axes = np.concatenate((na, nb, np.cross(na, ea), np.cross(nb, eb),
                           np.cross(ea[:, :, None], eb[:, None]).reshape(-1, 9, 3)), axis=1)
    # A zero axis imposes no condition. Allow projection roundoff at shared edges.
    size = np.linalg.norm(axes, axis=2)
    axes /= np.where(size == 0, 1., size)[:, :, None]
    pa, pb = a @ axes.transpose(0, 2, 1), b @ axes.transpose(0, 2, 1)
    lo = pb.min(1)-pa.max(1)-_ROUNDING
    hi = pb.max(1)-pa.min(1)+_ROUNDING
    z = axes[:, :, 2]
    apart = np.any((z == 0) & ((lo > 0) | (hi < 0)), axis=1)
    inv = 1/np.where(z == 0, 1., z)
    upper = np.where(z == 0, np.inf, np.where(z > 0, hi, lo)*inv).min(1)
    lower = np.where(z == 0, -np.inf, np.where(z > 0, lo, hi)*inv).max(1)
    ceiling = b[:, :, 2].max(1)-a[:, :, 2].min(1)
    return np.where(apart | (lower > upper), -np.inf, np.minimum(upper, ceiling))


def _first(a, b):
    # Visit leading triangles first. Keep only pairs whose projected boxes
    # overlap and whose Z separation could beat the earliest contact so far.
    amin, amax = a.min(1), a.max(1)
    bmin, bmax = b.min(1), b.max(1)

    def candidates(low, high, other_min, other_max):
        return np.flatnonzero(((low[:, :2] <= other_max[:, :2].max(0)+_ROUNDING)
                              & (high[:, :2] >= other_min[:, :2].min(0)-_ROUNDING)).all(1))

    row = candidates(amin, amax, bmin, bmax)
    col = candidates(bmin, bmax, amin, amax)
    row = row[amin[row, 2].argsort()]
    first = -np.inf
    start = 0
    while start < len(row):
        col = col[bmax[col, 2]-amin[row[start], 2] > first]
        if not len(col):
            break
        # Bound temporary projection arrays for detailed parts.
        end = start+max(1, 65536//len(col))
        part = row[start:end]
        start = end
        low, high = amin[part].T[:, :, None], amax[part].T[:, :, None]
        bottom, top = bmin[col].T, bmax[col].T
        i, j = np.where((low[0] <= top[0]+_ROUNDING) & (high[0] >= bottom[0]-_ROUNDING)
                      & (low[1] <= top[1]+_ROUNDING) & (high[1] >= bottom[1]-_ROUNDING)
                      & (top[2]-low[2] > first))
        for k in range(0, len(i), 4096):
            aa, bb = a[part[i[k:k+4096]]], b[col[j[k:k+4096]]]
            first = max(first, _offsets(aa, bb).max())
    return float(first) if first > -np.inf else None


def first_touch_offset(moving, obstacle, *, from_side, deflection_mm=.01) -> float | None:
    """Estimated mm short of the target pose on straight entry from far outside.

    Supply both parts at the intended destination. From above use (0,0,1).
    Positive means first touch before arrival, negative beyond it, None means
    no projected mesh contact. This is a fixed-orientation mesh estimate.
    A graze need not block travel. Thin contacts may disappear. Confirm on
    native geometry. The mesher setting does not bound the error in travel.
    """
    z = _direction(from_side)
    if isinstance(deflection_mm, bool) or not math.isfinite(deflection_mm) or deflection_mm <= 0:
        raise ValueError('Use positive finite mesh deflection')
    x = np.cross(z, np.eye(3)[np.argmin(abs(z))])
    x /= np.linalg.norm(x)
    basis = np.column_stack((x, np.cross(z, x), z))
    return _first(_triangles(moving, deflection_mm, basis),
                  _triangles(obstacle, deflection_mm, basis))
