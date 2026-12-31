"""Sections of both actual jobs at right angles. All values in mm."""
from collections import defaultdict
import json

import numpy as np

from cad_inspection.sliced import retained_plate
from model.squirrel_lookout_flex.bed import retained
from model.squirrel_lookout_flex.motion import FIT, PIVOT_LINE, SIDE, UNLOCK
from physical_analysis.manufacturing import orca_linear_paths, section_coverage


def paths(name):
    _, stl, code = retained_plate(retained(name))
    xyz = np.memmap(stl, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1']
    lo, hi = xyz.min((0, 1)), xyz.max((0, 1))
    dx, dy = np.array([135, 135])-.5*(lo+hi)[:2]
    for x, y, u, v, z, w, role in orca_linear_paths(code):
        if not role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            yield x-dx, y-dy, u-dx, v-dy, z, w, role


def sections(side_shift=0., body_name='body'):
    key, body = defaultdict(list), defaultdict(list)
    for x, y, u, v, z, w, role in paths('tail'):
        if 8.79 < z < 12.41 and min(x, u) < 33. and min(y, v) < 30:
            key[z].append((x, y, u, v, w/2))
    for x, y, u, v, z, w, role in paths(body_name):
        if 10.1 < z < 30 and max(u, x) > 11 and min(y, v) < 3 and max(y, v) > -3:
            body[z].append((y, x, v, u, z, w, role))
    if len(key) != 19:
        raise ValueError('Check the thickness')
    result = []
    for z, rows in key.items():
        y = SIDE-z+.1+side_shift
        boxes = []
        for h, layer in body.items():
            spans = section_coverage(layer, x_mm=y, z_mm=h, span_mm=(12., 33.))
            for a, b in spans['intervals_mm']:
                boxes.append((a, h-.2, b, h))
        result.append((y, np.array(rows), np.array(boxes)))
    return result


def distance(rows, boxes, angle, draw, offset=(0., 0.)):
    # Minimum centreline to rectangle gap minus bead radius.
    c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    pivot = np.array(PIVOT_LINE)[[0, 2]]
    ends = ((rows[:, :4].reshape(-1, 2)-pivot) @ [[c, s], [-s, c]]+pivot+
            np.array(FIT.pull(draw))[[0, 2]]+offset).reshape(-1, 4)
    a, b = ends[:, :2], ends[:, 2:]
    lo, hi = boxes[:, :2], boxes[:, 2:]
    # Include every pair within 1.5 mm. Check the two axes and the
    # centreline normal, then the four corners and both endpoints.
    u = np.maximum(np.minimum(a,b)[:,None,:]-hi, lo-np.maximum(a,b)[:,None,:])
    i, j = np.nonzero(u.max(axis=2)<1.5)
    if not len(i):
        return 1., -1, -1
    across = u[i,j].max(axis=1)
    a, b, lo, hi = a[i], b[i], lo[j], hi[j]
    d = b-a
    n = d[:, ::-1]*[-1, 1]
    normal = np.abs(((a-(hi+lo)/2)*n).sum(1)) - ((hi-lo)*np.abs(n)).sum(1)/2
    hit = (across <= 0) & (normal <= 0)
    def end(p):
        return (np.maximum(np.maximum(lo-p, p-hi), 0.)**2).sum(1)
    gap = np.minimum(end(a), end(b))
    for corner in [lo, hi, np.column_stack((lo[:,0], hi[:,1])), np.column_stack((hi[:,0], lo[:,1]))]:
        t = np.clip(((corner-a)*d).sum(1)/(d*d).sum(1), 0., 1.)
        gap = np.minimum(gap, ((corner-a-t[:,None]*d)**2).sum(1))
    gap = np.where(hit, 0., np.sqrt(gap))-rows[i, 4]
    k = gap.argmin()
    return float(gap[k]), i[k], j[k]


def least(data, angle, draw=0., shift=(0., 0.)):
    return min(distance(rows, boxes, angle, draw, shift)[0] for _, rows, boxes in data)


def key(body_name='body'):
    results = []
    for side in (-.0999, 0., .0999):
        # Centre and near each edge of the 19 transverse tail layers.
        data = sections(side, body_name)
        turns = {str(a): round(least(data, a), 5) for a in range(22)}
        draw = min(least(data, UNLOCK, d) for d in np.arange(0., 11.01, .25))
        stop = least(data, 0., 1.)
        reverse = least(data, -1.)
        if min(value for a, value in turns.items() if int(a) >= 3) < 0:
            raise ValueError(f'Check release at {side}')
        if turns['0'] < -.03 or draw < .14 or max(stop, reverse) >= -.05:
            raise ValueError((side, turns, draw, stop, reverse))
        results.append(dict(offset_in_band_mm=side, turn_gap_mm=turns,
                       least_draw_gap_mm=round(draw, 5), pull_first_mm=round(stop, 5),
                       rear_1_deg_mm=round(reverse, 5)))
    return dict(section_count=len(results)*19, draw_step_mm=.25, through_mm=11., cases=results)


if __name__ == '__main__':
    print(json.dumps(key(), indent=2))
