"""Screen tipping using centred primary Q2C paths. Pass the retained body and tail runs."""
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import ConvexHull

from cad_inspection.exchange import compare
from cad_inspection.sliced import retained_plate
from model.squirrel.lock import AXIS, FIT, SEAT
from physical_analysis.manufacturing import orca_linear_paths


def plate(step, run):
    # Confirm the slice is for this exact STL and compare it to the reopened STEP.
    # Fast mass integration on the fluted surface is approximate. See the
    # independent adaptive volume calculation in check_animal.py.
    pair = compare(step, mm=.05, fraction=.003, slice_run=run)
    report, stl, gcode = retained_plate(run)
    xyz = np.memmap(stl, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1'].reshape(-1, 3)
    lo, hi = xyz.min(0), xyz.max(0)
    if report['placement'] != 'center' or abs(lo[2]) > .001:
        raise ValueError('Check bed placement')
    offset = (135, 135, 0) - (lo+hi)*(.5, .5, 0)
    # Constant nominal 0.20 mm layers. Approximate material by path
    # length times width. Ignore brim and bridge flow differences.
    wall, layers = [], {}
    for x, y, u, v, z, w, role in orca_linear_paths(gcode):
        if role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            continue
        if role == 'Outer wall' and abs(z-.2) < .001:
            wall.extend(((x,y), (u,v)))
        weight = w * math.hypot(u-x, v-y)
        layer = layers.setdefault(z, np.zeros(4))
        layer += weight * np.array(((x+u)/2, (y+v)/2, z-.1, 1))
    if not np.allclose(sorted(layers), .2*np.arange(1, len(layers)+1), atol=.001):
        raise ValueError('Expected 0.20 mm layers')
    hull = ConvexHull(np.array(wall)-offset[:2]).equations
    totals = np.cumsum([layers[z] for z in sorted(layers)], axis=0)
    centres = totals[:, :3] / totals[:, 3:] - offset
    return pair, hull, centres, totals[-1, 3]


def reserve(hull, centres):
    # Distance inside the convex hull of first-layer outer-wall
    # centrelines. Static only. No brim, adhesion or impact credit.
    margins = -(centres[:, :2] @ hull[:, :2].T + hull[:, 2])
    return float(margins.min())


def assess(folder, runs):
    jobs, parts = {}, {}
    for name, run in zip(('body', 'tail'), runs, strict=True):
        pair, hull, centres, weight = plate(folder/(name+'.step'), run)
        jobs[name] = pair
        pair['path_centre_mm'] = centres[-1].round(3).tolist()
        pair['least_build_margin_mm'] = round(reserve(hull, centres), 3)
        parts[name] = (hull, centres[-1], weight)
    hull, still, b = parts['body']
    _, tip, t = parts['tail']
    positions = []
    for theta in np.linspace(-FIT.swing, FIT.swing, 81):
        c, s = math.cos(math.radians(theta)), math.sin(math.radians(theta))
        turned = np.array(((c,-s,0), (s,c,0), (0,0,1))) @ tip + (AXIS,0,SEAT)
        positions.append((b*still + t*turned) / (b+t))
    seated = round(reserve(hull, np.array(positions)), 3)
    if min(seated, *(j['least_build_margin_mm'] for j in jobs.values())) <= 0:
        raise ValueError('Check for tipping')
    return dict(plates=jobs, least_seated_margin_mm=seated)


if __name__ == '__main__':
    print(json.dumps(assess(Path(__file__).parent, sys.argv[1:]), indent=2))
