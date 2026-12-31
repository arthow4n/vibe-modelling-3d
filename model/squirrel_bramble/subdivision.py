"""One sewn bicubic skin from a closed quad cage, in millimetres.

The cage stays small enough to edit. Refined quads are a sampling grid
only. No triangles or planar approximations are sent to the STEP writer.
"""
import numpy as np
from scipy.interpolate import BSpline


def _adjacent(quads):
    # Edges start at each corner and end at the next corner of the face.
    a = quads.ravel()
    b = np.roll(quads, -1, axis=1).ravel()
    ids = a.max() + 1
    keys = a * ids + b
    order = np.argsort(keys)
    reverse = np.argsort(b * ids + a)
    if np.any(np.diff(keys[order]) == 0) or not np.array_equal(
            keys[order], (b * ids + a)[reverse]):
        raise ValueError('Open seam or repeated directed edge in the cage')
    opposite = np.empty_like(order)
    opposite[order] = reverse
    return a, b, opposite


def _sum(index, points):
    return np.stack([np.bincount(index, w) for w in points.T], axis=1)


def _split(points, quads):
    a, b, reverse = _adjacent(quads)
    n = np.bincount(a)[:, None]
    centres = points[quads].mean(axis=1)
    f = centres.repeat(4, axis=0)
    # Catmull–Clark face, edge and vertex rules for a closed mesh.
    old = ((n-2) * points + _sum(a, f + points[b]) / n) / n
    first = np.arange(len(a)) < reverse
    mid = (points[a[first]] + points[b[first]] + f[first] + f[reverse[first]]) / 4
    indices = np.empty_like(a)
    indices[first] = indices[reverse[first]] = np.arange(len(mid)) + len(points)
    ab, bc, cd, da = indices.reshape(-1, 4).T
    p, q, r, s = quads.T
    c = np.arange(len(centres)) + len(points) + len(mid)
    # Keep the axes of all four children parallel to the parent patch.
    children = np.stack([[p, ab, c, da], [ab, q, bc, c],
                         [da, c, cd, s], [c, bc, r, cd]], axis=-1)
    return np.vstack([old, mid, centres]), children.transpose(1, 2, 0).reshape(-1, 4)


def samples(points, quads, levels):
    """Catmull–Clark limit positions on a dyadic grid per original face."""
    for _ in range(levels):
        points, quads = _split(points, quads)
    a, b, _ = _adjacent(quads)
    n = np.bincount(a)[:, None]
    across = np.roll(quads, -2, axis=1).ravel()
    limit = (n*n*points + _sum(a, 4*points[b] + points[across])) / (n*(n+5))
    # The child order interleaves V and U bits from coarse to fine.
    blocks = quads[:, [0, 1, 3, 2]].reshape(-1, *([2, 2] * (levels+1)))
    order = [0, *range(1, blocks.ndim, 2), *range(2, blocks.ndim, 2)]
    size = 2 ** (levels+1)
    indices = blocks.transpose(order).reshape(-1, size, size)
    take = [0, *range(1, size, 2)]
    return limit[indices[:, take][:, :, take]]


# Regular faces are single bicubics. Concentrate spans near extraordinary
# corners without splitting the CAD face into smaller faces.
KNOTS = {4: (0., 1.), 9: (0., .125, .25, .5, .75, .875, 1.)}


def basis(count, t):
    knots = [0.]*3 + list(KNOTS[count]) + [1.]*3
    return BSpline.design_matrix(t, knots, 3).toarray()


def patches(points, quads):
    """Fit the limit at dyadic parameters, with matching boundary curves."""
    regular = (np.bincount(quads.ravel())[quads] == 4).all(axis=1)
    values = samples(points, quads, 4)
    result = [None]*len(quads)
    for indices, take in ((regular, [0, 4, 12, 16]),
                          (~regular, [0, 1, 2, 4, 8, 12, 14, 15, 16])):
        # An edge between the two kinds has only regular end points.
        # Its underlying cubic lies in both spaces. Edges terminating
        # at a branch have the same nine samples on both sides.
        inverse = np.linalg.inv(basis(len(take), np.array(take)/16))
        grid = values[indices][:, take][:, :, take]
        poles = np.einsum('ij,fjkd,lk->fild', inverse, grid, inverse, optimize=True)
        for i, patch in zip(np.flatnonzero(indices), poles, strict=True):
            result[i] = patch
    return result


def sew(control):
    import cadquery as cq
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
    from OCP.Geom import Geom_BSplineSurface
    from OCP.gp import gp_Pnt
    from OCP.TColgp import TColgp_Array2OfPnt
    from OCP.TColStd import TColStd_Array1OfInteger, TColStd_Array1OfReal

    def spline(count):
        values = KNOTS[count]
        knots = TColStd_Array1OfReal(1, len(values))
        mult = TColStd_Array1OfInteger(1, len(values))
        for k, u in enumerate(values, 1):
            knots.SetValue(k, u)
            mult.SetValue(k, 4 if u in (0., 1.) else 1)
        return TColgp_Array2OfPnt(1, count, 1, count), knots, mult

    arrays = {n: spline(n) for n in KNOTS}
    faces = []
    for grid in control:
        poles, knots, mult = arrays[len(grid)]
        for j, row in enumerate(grid, 1):
            for i, point in enumerate(row, 1):
                poles.SetValue(i, j, gp_Pnt(*point))
        surface = Geom_BSplineSurface(poles, knots, knots, mult, mult, 3, 3)
        faces.append(cq.Face(BRepBuilderAPI_MakeFace(surface, 1e-7).Face()))
    shell = cq.Shell.makeShell(faces)
    if not shell.Closed() or len(shell.Faces()) != len(control):
        raise ValueError('Incomplete skin')
    return cq.Solid.makeSolid(shell)
