"""Small-signal lateral compliance at the opening features, in mm/N.

Run with ./execute.py --isolated, the fixture, mesh size and an output path.
The force is distributed over the selected faces. New runs stay separate
from the recorded mesh pair in notes/compliance.json.
"""
import json
import sys
from pathlib import Path

from physical_analysis import Material, Region, StructuralQuestion, Support, SurfaceForce
from model.sunglasses_slide import slide as s
from model.sunglasses_wrap import roll

PETG = Material('PETG', 1500, .36, 'Illustrative middle setting as in sunglasses_shell/catch.md.')
TPU = Material('TPU 95A', 40, .44, 'Assumed only, small-strain sensitivity, not measured.')


def fixture(key):
    if key == 'loop':
        section = roll.curled()['face'].intersect(s.box(0, 16.5, -56, -39, 0, 34))
        pad = Region((8.05, -44, 20), (8.05, -42, 29))
        holds = (Support(Region.plane('z', 34)),
                 Support(Region.plane('x', 0), (0, None, None), name='centre'))
        return section, pad, holds, 1, TPU

    extent = s.box(54, 89, -57, -16, -4, 76)
    holds = (Support(Region.plane('x', 54)), Support(Region.plane('y', -16), name='section'))
    if key == 'leg':
        patch = Region((s.NOSE, -50, 30), (s.NOSE, -44, 34))
        return s.cover().intersect(extent), patch, holds, 1, PETG
    if key == 'wall':
        patch = Region((s.RIDGE, -44, 30), (s.RIDGE, -42, 36))
        return s.body().intersect(extent), patch, holds, -1, PETG
    raise ValueError(key)


def check(key, mesh, destination):
    part, patch, holds, sign, material = fixture(key)
    assert part.val().isValid() and len(part.solids().vals()) == 1
    job = StructuralQuestion(
        name=key, part=part, material=material, supports=holds,
        forces=(SurfaceForce(patch, (sign, 0, 0)),), observations={'tip': patch},
        mesh_size_mm=mesh, mesh_min_size_mm=.45*mesh, mesh_curvature_points=10,
        nonlinear=False, max_increment=1.)
    result = job.run(destination)
    if not result.completed:
        raise RuntimeError(result.status)


def summary(folder):
    case = json.loads((folder/'case.json').read_text())
    row = json.loads((folder/'result.json').read_text())
    p, m = row['provenance'], row['metrics']
    assert row['completed'] and not (row['errors'] or row['warnings'])
    assert m['force_balance_relative'] < 1.e-5 and p['mesh']['part']['min_jacobian'] > 0
    return dict(name=case['name'], mesh_mm=case['parts'][0]['mesh_size_mm'],
                backend=p['backend'], gmsh=p['gmsh'], cadquery=p['cadquery'],
                load=p['loads'][0], **p['mesh']['part'], input_sha256=p['input_sha256'],
                case_sha256=p['case_sha256'], force_balance_relative=m['force_balance_relative'],
                mm_per_N=m['load_travel_mm']['0'])


if __name__ == '__main__':
    if sys.argv[1] == 'read':
        rows = [summary(Path(folder)) for folder in sys.argv[2:]]
        print(json.dumps(rows, indent=2))
    else:
        folder = Path(sys.argv[3])
        check(sys.argv[1], float(sys.argv[2]), folder)
        print(summary(folder))
