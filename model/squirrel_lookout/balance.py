"""Can the folded and raised brush stand without friction or a hand?

Use with the output of bed.py. All forces are illustrative. No material
strength, pull-out force or dynamic response is inferred.
"""
from math import cos, radians, sin
from pathlib import Path
import json
import sys

import numpy as np

from model.squirrel_lookout.joint import FIT, PIVOT, placed
from model.squirrel_lookout.operate import objects
from physical_analysis.statics import PointContact, PointLoad, equilibrium


def stop_points(raised):
    """Interior points of the actual unrounded contact faces, in world mm."""
    pivot = np.array(PIVOT)
    if raised:
        for x in (FIT.land[0]+.10, FIT.land[1]-.10):
            for y in (-1.47, 1.47):
                yield pivot+(x, y, -FIT.heel), np.array([0., 0., 1.])
        return
    a = radians(FIT.arc)
    # Keep both witnesses inside the sole. At the final release angle
    # x=-5.57 is on the void side of the entrance's first-layer bevel.
    b = radians(FIT.entry)
    edge = -(FIT.flat+FIT.track+FIT.heel*cos(b))/sin(b)
    for x in (FIT.toe+FIT.bevel+.10, edge-FIT.bevel-.25):
        for y in (-1.47, 1.47):
            p = (x*cos(a)+FIT.heel*sin(a), y, x*sin(a)-FIT.heel*cos(a))
            yield pivot+p, np.array([-sin(a), 0., cos(a)])
    u = radians(FIT.incline)
    inward = np.array([sin(u), 0., -cos(u)])
    for d in (FIT.pad[0]+.12, FIT.pad[1]-.12):
        for y in (-.20, .20):
            p = np.array([d*cos(u), y, d*sin(u)]) + FIT.lip*sin(u)*inward
            yield pivot+p, inward


def contact(shape, point, inward):
    if (not shape.isInside(tuple(point), 1e-5)
        or not shape.isInside(tuple(point+.02*inward), 1e-6)
        or shape.isInside(tuple(point-.02*inward), 1e-6)):
        raise ValueError(f'Check contact location and normal at {point} along {inward}')


def check(body, tail, still, moving):
    feet = []
    for x, y in ((-28, 10), (13, 14)):
        for side in (-1, 1):
            p = np.array([x, side*y, 0.])
            up = np.array([0., 0., 1.])
            contact(body, p, up)
            feet.append(PointContact('squirrel', tuple(p), tuple(up), 0.))
    body_load = PointLoad('squirrel', still, (0, 0, -.16))
    results = {}
    for raised, centre in enumerate(moving):
        brush = placed(tail, FIT.arc if raised else 0)
        contacts = []
        for point, normal in stop_points(raised):
            contact(brush, point, normal)
            contact(body, point, -normal)
            contacts.append(PointContact('brush', tuple(point), tuple(normal), 0., other='squirrel'))
        loads = [body_load, PointLoad('brush', tuple(np.array(PIVOT)+centre), (0, 0, -.12))]
        result = equilibrium(loads, contacts+feet)
        if result.status != 'possible':
            raise ValueError(result)
        forces = np.linalg.norm(result.forces_N[:len(contacts)], axis=1)
        if raised:
            results['raised_load_N'] = round(float(forces.sum()), 5)
        else:
            results['toe_and_high_face_N'] = [round(float(group.sum()), 5) for group in np.split(forces, 2)]
            cut = equilibrium(loads, contacts[:4]+feet)
            if cut.status != 'impossible':
                raise ValueError('Removing all high contacts should break this balance')
            results['without_high_face'] = cut.status
    return results


if __name__ == '__main__':
    data = json.loads(Path(sys.argv[1]).read_text())
    still = data['plates']['body']['build'][0]['path_centre_mm']
    print(json.dumps(check(*objects(Path('model/squirrel_lookout'), False),
                           still, data['brush_centres_from_axis_mm']), indent=2))
