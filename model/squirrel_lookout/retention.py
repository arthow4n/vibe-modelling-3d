"""A planar obstruction even if the pull drifts across the slot.

Close a loop around the pivot centre. Every edge but the last is inside
the slotted tongue. Across the gap, the two end points would fit inside
the pivot together, if its centre were on their midpoint. The pivot
section is convex, hence at any point on that last edge the pivot would
contain at least one of the two ends. There is no way out of the loop
at this angle without two solids crossing. No claim for prying, tilting,
deformation, friction or angular drift.
"""
from math import atan2, cos, pi, radians, sin
from pathlib import Path
import json

import cadquery as cq
import numpy as np

from model.squirrel_lookout.haunch import trial_parts
from model.squirrel_lookout.joint import FIT, Joint
from model.squirrel_lookout.operate import objects


def gate(fit, end, extra=.025):
    # Coordinates in the brush as printed, relative to the pivot centre.
    # The long and short lips end at different distances along the slot.
    beta = radians(fit.entry)
    t = np.array([cos(beta), sin(beta)])
    n = np.array([sin(beta), -cos(beta)])
    width = fit.flat+fit.track+extra
    low, high = (5.82, 2.37) if end == 0 else (2.37, 4.48)
    contacts = np.array([-width*n-low*t, width*n-high*t])
    # At Y=1.62 mm inside the shoulder, the pivot is the intersection of
    # a disc, a strip and the half-plane above the print chamfer.
    difference = .5*(contacts[1]-contacts[0])
    a = radians(end-fit.arc)
    x, z = np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]) @ difference
    cut = fit.radius-fit.cheek+1.62
    u = radians(fit.incline)
    margins = [fit.radius-np.hypot(x, z), fit.flat-abs(x*sin(u)-z*cos(u)), cut-abs(z)]
    return contacts, np.array(margins)


def verify(tail, fit):
    results = {}
    for angle in (0., fit.arc):
        (first, last), margins = gate(fit, angle)
        loop = np.array([first, (-4.25, -1.18), (-3.50, .65), (-2.47, 2.20),
                         (-1.76, 3.05), (0., 4.05), (2.3, 3.8), (3.4, 1.4),
                         (3.4, -1.4), (2.1, -3.3), (.55, -3), last])
        def point(pair):
            return pair[0], 1.62, pair[1]+fit.heel
        winding = 0.
        for i, (p, q) in enumerate(zip(loop, np.roll(loop, -1, axis=0), strict=True)):
            winding += atan2(p[0]*q[1]-p[1]*q[0], p @ q)
            if i == len(loop)-1:
                break
            if cq.Edge.makeLine(point(p), point(q)).cut(tail).Edges():
                raise ValueError(f'Outside the solid at {p} to {q}')
        if abs(abs(winding)-2*pi) > 1e-6 or min(margins) <= 0:
            raise ValueError('No closed obstruction')
        results[f'{angle:g}'] = round(float(min(margins)), 4)
    return results


if __name__ == '__main__':
    folder = Path('model/squirrel_lookout')
    _, tail = objects(folder, False)
    _, sample = objects(folder, True)
    chosen = verify(tail, FIT)
    old = Joint(release=14.)
    prior = verify(trial_parts(old)[1], old)
    if verify(sample, FIT) != chosen or min(chosen.values()) <= 2*min(prior.values()):
        raise ValueError('Check that the smaller release angle helps both actual parts')
    print(json.dumps(dict(planar_margin_mm=chosen, earlier_mm=prior), indent=2))
