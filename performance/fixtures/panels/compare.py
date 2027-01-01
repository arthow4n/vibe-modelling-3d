"""Compare matching liner or cup studies after their own exchange and fit checks."""
from collections import Counter
import json
from math import gcd
from pathlib import Path
import sys

import cadquery as cq
import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeSolid


def mesh(path):
    triangles = np.frombuffer(path.read_bytes(), dtype='3<f4,(3,3)<f4,<u2', offset=84)['f1']
    points, index = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    faces = index.reshape(-1, 3)
    # Rotate to the smallest vertex, keeping the winding.
    order = (faces.argmin(axis=1)[:, None] + np.arange(3)) % 3
    oriented = set(map(tuple, np.take_along_axis(faces, order, axis=1)))
    assert len(oriented) == len(faces)
    return points, oriented


def boundaries(points, triangles):
    # All binary32 coordinates have a common power-of-two denominator.
    # Work in integers, so no geometric tolerance can join different planes.
    scale = max(float(x).as_integer_ratio()[1] for x in points.flat)
    xyz = [tuple(int(float(x)*scale) for x in p) for p in points]
    edges = Counter()
    for i, j, k in triangles:
        a, b, c = xyz[i], xyz[j], xyz[k]
        x, y, z = (v-u for u, v in zip(a, b))
        r, s, t = (v-u for u, v in zip(a, c))
        normal = (y*t-z*s, z*r-x*t, x*s-y*r)
        divisor = gcd(*normal)
        assert divisor
        n = tuple(v//divisor for v in normal)
        plane = (*n, sum(u*v for u, v in zip(n, a)))
        # Opposite uses of an internal diagonal cancel on this oriented plane.
        for u, v in ((i, j), (j, k), (k, i)):
            edges[plane, min(u, v), max(u, v)] += 1 if u < v else -1
    return edges


def point(p):
    return tuple(round(x, 8) for x in p.toTuple())


def segment(edge):
    assert edge.geomType() == 'LINE'
    return tuple(sorted((point(edge.startPoint()), point(edge.endPoint()))))


def polygon(face):
    assert face.geomType() == 'PLANE'
    wires = [tuple(sorted(map(segment, w.Edges()))) for w in face.Wires()]
    return point(face.normalAt()), tuple(sorted(wires))


def solids(path):
    parts = cq.importers.importStep(str(path)).solids().vals()
    assert len(parts) == 2
    for part in sorted(parts, key=lambda p: p.Center().x):
        assert part.isValid()
        exterior = cq.Solid(BRepBuilderAPI_MakeSolid(part.outerShell().wrapped).Solid())
        assert exterior.isValid()
        cavities = [tuple(sorted(map(polygon, s.Faces()))) for s in part.innerShells()]
        yield exterior, sorted(cavities)


def study(root, case):
    model, stem = {
        'liner': ('dental_travel_case_liner', 'rotary_l20_uniform_liner'),
        'sample': ('tpu_damping_box', 'uniform_l20'),
    }[case]
    folder = Path(root) / 'model' / model
    notes = folder / 'notes/uniform_l20'
    cad = json.loads((notes / 'cad.json').read_text())
    del cad['source_sha256']
    return cad, folder / '.execution' / (stem + '.stl'), folder / (stem + '.step')


def compare(case, original, candidate):
    cad, stl, step = study(original, case)
    other, new_stl, new_step = study(candidate, case)
    assert cad == other
    vertices, faces = mesh(stl)
    points, triangles = mesh(new_stl)
    assert np.array_equal(vertices, points)
    assert boundaries(vertices, faces-triangles) == boundaries(points, triangles-faces)
    print(f'{len(points)} common vertices, {len(faces-triangles)} triangles replaced on the same planes')
    for (a, left), (b, right) in zip(solids(step), solids(new_step), strict=True):
        assert left == right
        for first, second in ((a, b), (b, a)):
            difference = first.cut(second)
            assert difference.isValid() and not difference.Solids()
        print(f'Exterior differences empty, {len(left)} matching cavities with {sum(map(len, left))} faces')


if __name__ == '__main__':
    compare(*sys.argv[1:])
