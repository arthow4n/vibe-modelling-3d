"""Sensitivity only. Linearised roll and yaw on the sampled bead sections."""
import json

import numpy as np
from scipy.optimize import root

from model.squirrel_lookout_flex.bands import distance, sections
from model.squirrel_lookout_flex.motion import DIR, PIVOT_LINE
from model.squirrel_lookout_flex.seat import closest, groups
from physical_analysis.statics import PointContact, PointLoad, equilibrium


def split(data):
    for group, y, rows, boxes in groups(data):
        if not group:
            yield 0, y, rows, boxes
        else:
            front = np.maximum(rows[:, 0], rows[:, 2]) < 22.75
            for i, mask in enumerate((~front, front), 1):
                if mask.any():
                    yield i, y, rows[mask], boxes


def solve(data, divide, load):
    # Two foot contacts, one lower ledge and two neighbouring stations
    # at the front of the eye. Vary that last pair across the end layer.
    strips = list(split(data))
    def limits(pose):
        dx, a, dz, k, l = pose
        hits = [[] for _ in range(6)]
        for group, y, rows, boxes in strips:
            gap, i, j = distance(rows, boxes, a, 0., (dx+k*y, dz+l*y))
            side = y > (divide if group == 2 else 0.)
            hits[group*2+int(side)].append((gap, y, rows[i], boxes[j]))
        return [min(hits[i], key=lambda hit: hit[0]) for i in [0, 1, 2, 4, 5]]

    solution = root(lambda v: [g for g, *_ in limits(v)], [1.3732, -4.498, .27956, -.00015, -.00126])
    dx, a, dz, k, l = solution.x
    gap = min(distance(rows, boxes, a, 0., (dx+k*y, dz+l*y))[0] for y, rows, boxes in data)
    if not solution.success or max(abs(solution.fun)) > 1e-7 or gap < -1e-7:
        raise ValueError('Check the candidate bead contacts')
    sites = []
    for _, y, line, box in limits(solution.x):
        (x, z), (u, w) = closest(line, box, a, (dx+k*y, dz+l*y))
        sites.append(PointContact('tail', (x, y, z), (u, 0., w), 0.))

    cases = {}
    px, _, pz = PIVOT_LINE
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    for key in ['upright_stress', 'all_stops', '1076', '1078', 'as_printed']:
        x, y, z = load['cases'][key]['cg_mm']
        xx, zz = (x-px)*c-(z-pz)*s, (x-px)*s+(z-pz)*c
        # First order in k and l. Keep the strips and their normals fixed.
        point = (px+xx+dx+k*y, y-k*xx-l*zz, pz+zz+dz+l*y)
        force = PointLoad('tail', point, (0., 0., -load['weight_N']))
        fit = equilibrium([force], sites)
        cases[key] = dict(status=fit.status)
        if fit.status == 'possible':
            cases[key].update(forces_N=np.round(np.linalg.norm(fit.forces_N, axis=1), 5).tolist(),
                              without_front=equilibrium([force], sites[:3]).status)
    return dict(sections=len(data), front_split_y_mm=divide,
                offset_x_mm=round(float(dx), 6), offset_z_mm=round(float(dz), 6),
                pitch_deg=round(float(a), 6), xz_slopes=np.round([k, l], 9).tolist(),
                least_gap_mm=round(float(gap), 9),
                sites_mm_normals=np.round([(p.point_mm, p.normal) for p in sites], 7).tolist(), cases=cases)


def compare(body_name='body', notes=DIR/'notes'):
    load = json.loads((notes/'load.json').read_text())
    offsets = [-.0999, -.075, -.05, -.025, 0., .025, .05, .075, .0999]
    layers = [sections(offset, body_name) for offset in offsets]
    fine = sum(layers, [])
    coarse = sum(layers[::4], [])
    return [solve(coarse, -1.85, load), *(solve(fine, split_y, load)
            for split_y in [-1.89, -1.86, -1.83, -1.81, -1.79, -1.76])]


if __name__ == '__main__':
    print(json.dumps(compare(), indent=2))
