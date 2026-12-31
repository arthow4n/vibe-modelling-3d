"""One curved CAD skin from the sculptor's editable quad control net.

The regular regions are uniform bicubic B-splines expressed in Bernstein
form. At a pole with other than four neighbours, use the Catmull-Clark
limit point and project the boundary handles to a common tangent plane.
Faces share all four control points along each edge. This gives positional
continuity, with approximate tangent matching around extraordinary points.
"""
from collections import defaultdict
import json
from pathlib import Path
from face import tufts

import cadquery as cq
import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_Sewing
from OCP.Geom import Geom_BezierSurface
from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array2OfPnt


def patch(control):
    rows, cols, dim = control.shape
    if dim != 3 or not np.isfinite(control).all():
        raise ValueError('Expected finite XYZ control points')
    poles = TColgp_Array2OfPnt(1, rows, 1, cols)
    for i, j in np.ndindex(rows, cols):
        poles.SetValue(i+1, j+1, gp_Pnt(*control[i, j]))
    return BRepBuilderAPI_MakeFace(Geom_BezierSurface(poles), 1e-7).Face()


def sew(faces):
    sewing = BRepBuilderAPI_Sewing(1e-6)
    for face in faces:
        sewing.Add(face)
    sewing.Perform()
    shell = cq.Shape.cast(sewing.SewedShape())
    if not isinstance(shell, cq.Shell) or not shell.Closed() or sewing.NbFreeEdges():
        raise ValueError(f'Open skin with {sewing.NbFreeEdges()} open edges')
    solid = cq.Solid.makeSolid(shell)
    if solid.Volume() <= 0:
        solid = cq.Shape.cast(solid.wrapped.Reversed())
    if not solid.isValid():
        raise ValueError('Invalid solid after sewing')
    return solid


def boundaries(p, faces):
    rings = defaultdict(list)
    across = defaultdict(list)
    for quad in faces:
        for i in range(4):
            a, b, d, c = np.roll(quad, -i)
            rings[a].append((b, d, c))
            across[a, b].append(c)
            across[a, c].append(b)
    limit = np.empty_like(p)
    handles = {}
    for a in range(len(p)):
        b, d, c = np.array(rings[a]).T
        n = len(b)
        if set(b) != set(c) or len(set(b)) != n:
            raise ValueError(f'Broken fan at {a}')
        limit[a] = (n*n*p[a] + 4*p[b].sum(0) + p[d].sum(0)) / (n*(n+5))
        normal = np.cross(p[b]-p[a], p[c]-p[a]).sum(0)
        normal /= np.linalg.norm(normal)
        for j in b:
            u, v = across[a, j]
            w, x = across[j, a]
            handle = (2*(4*p[a]+p[u]+p[v]) + 4*p[j]+p[w]+p[x]) / 18
            if n != 4:
                edge = p[j]-p[a]
                handle = limit[a] + (edge - normal * np.dot(normal, edge)) / 3
            handles[a, j] = handle
    return limit, handles


def nets():
    cage = json.loads(Path(__file__).with_name('control.json').read_text())
    faces = np.array(cage['faces'])
    p = tufts(np.array(cage['vertices'], dtype=float))
    # Recover some of the shrinking of high curvature features.
    p += .48 * (p - boundaries(p, faces)[0])
    limit, h = boundaries(p, faces)
    for quad in faces:
        net = np.empty((4, 4, 3))
        for i in range(4):
            a, b, d, c = np.roll(quad, -i)
            net[0, 0] = limit[a]
            net[1, 0] = h[a, b]
            net[0, 1] = h[a, c]
            net[1, 1] = (4*p[a] + 2*p[b] + 2*p[c] + p[d]) / 9
            net = np.rot90(net, -1)
        yield net


def blank():
    return sew(patch(net) for net in nets())
