"""Locate an early contact worth checking in CAD during a straight approach."""
import math

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopLoc import TopLoc_Location

from .configuration import geometry, members

# Projection roundoff in mm at desktop scale. This is not a fit allowance.
_ROUNDING = 1e-10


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
    z = np.asarray(tuple(from_side), dtype=float)
    length = math.hypot(*z) if z.shape == (3,) else 0
    if not math.isfinite(length) or not length:
        raise ValueError('Expected a finite nonzero direction')
    if isinstance(deflection_mm, bool) or not math.isfinite(deflection_mm) or deflection_mm <= 0:
        raise ValueError('Use positive finite mesh deflection')
    z = z/length
    x = np.cross(z, np.eye(3)[np.argmin(abs(z))])
    x /= np.linalg.norm(x)
    basis = np.column_stack((x, np.cross(z, x), z))
    return _first(_triangles(moving, deflection_mm, basis),
                  _triangles(obstacle, deflection_mm, basis))
