"""Small cubic control cages for sculpting the animal in mm.

Rows run up the body (or along a limb), columns wrap around it. Each
periodic section is a control polygon, not an interpolated outline.
The side is a single smooth B-spline face. Both end rings are planar.
"""
from math import cos, sin, tau

import cadquery as cq
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.Geom import Geom_BSplineSurface
from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array1OfInteger, TColStd_Array1OfReal


def _knots(count, *, closed):
    n = count + 1 if closed else count - 2
    knots, mult = TColStd_Array1OfReal(1, n), TColStd_Array1OfInteger(1, n)
    for i in range(1, n + 1):
        knots.SetValue(i, i - 1)
        mult.SetValue(i, 1 if closed or 1 < i < n else 4)
    return knots, mult


def skin(rings):
    """Sew the clamped end faces to one periodic surface."""
    n, m = len(rings[0]), len(rings)
    if n < 4 or m < 4 or any(len(row) != n for row in rings):
        raise ValueError('Expected at least four equal rings of four or more points')
    poles = TColgp_Array2OfPnt(1, n, 1, m)
    for j, ring in enumerate(rings, 1):
        for i, point in enumerate(ring, 1):
            poles.SetValue(i, j, gp_Pnt(*point))
    u, mu = _knots(n, closed=True)
    v, mv = _knots(m, closed=False)
    surface = Geom_BSplineSurface(poles, u, v, mu, mv, 3, 3, True, False)
    side = cq.Face(BRepBuilderAPI_MakeFace(surface, 1e-7).Face())
    ends = [cq.Face.makeFromWires(cq.Wire.assembleEdges([e]))
            for e in side.Edges() if e.IsClosed()]
    if len(ends) != 2:
        raise ValueError('Open or folded cage')
    return cq.Solid.makeSolid(cq.Shell.makeShell([side, *ends]))


def oval(rows, *, axis='z', n=12, contour=None):
    """Each row is (level, centre a, centre b, half-width a, half-width b).

    Cyclic axes: XY at a given Z, YZ at X, or ZX at Y. A contour may
    adjust individual controls, e.g. for full cheeks or a flatter breast.
    """
    rings = []
    # Uniform cubic basis weights 1:4:1 at a knot. Keep the requested
    # cardinal radii as the pole count changes.
    scale = 3 / (2 + cos(tau / n))
    for j, (level, a, b, ra, rb) in enumerate(rows):
        ring = []
        for i in range(n):
            angle = tau * i / n
            ca, cb = cos(angle), sin(angle)
            if contour is not None:
                ca, cb = contour(j, angle, ca, cb)
            q, r = a + ra * ca * scale, b + rb * cb * scale
            ring.append({'z': (q, r, level), 'x': (level, q, r), 'y': (r, level, q)}[axis])
        rings.append(ring)
    return skin(rings)


def vertical(rows):
    """Silhouette shorthand (height, rear X, front X, half-width Y)."""
    return oval([(z, (x0 + x1) / 2, 0, (x1 - x0) / 2, r) for z, x0, x1, r in rows])
