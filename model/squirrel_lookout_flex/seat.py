"""Close the two stops on sampled Orca paths. Units are mm, degrees, N."""
from itertools import product
import json

import numpy as np
from scipy.optimize import root

from model.squirrel_lookout_flex.bands import distance, sections
from model.squirrel_lookout_flex.motion import DIR, PIVOT_LINE
from physical_analysis.statics import PointContact, PointLoad, equilibrium


def closest(line, box, angle, offset):
    """Contact on the body and normal towards the centre of a round extrusion."""
    s, c = np.sin(np.radians(angle)), np.cos(np.radians(angle))
    pivot = np.array(PIVOT_LINE)[[0, 2]]
    a, b = (line[:4].reshape(2, 2)-pivot) @ [[c, s], [-s, c]]+pivot+offset
    d = b-a
    near = [(p, np.clip(p, box[:2], box[2:])) for p in (a, b)]
    for p in map(np.array, product(*zip(box[:2], box[2:], strict=True))):
        near.append((a+d*np.clip((p-a)@d/(d@d), 0., 1.), p))
    q, p = min(near, key=lambda pair: np.linalg.norm(pair[0]-pair[1]))
    if abs(np.linalg.norm(q-p)-line[4]) > 1e-6:
        raise ValueError('Unclosed nominal contact')
    return p, (q-p)/line[4]


def groups(data):
    """Collect body strips below the foot and strips through the pin separately."""
    for y, rows, boxes in data:
        for i, mask in enumerate([boxes[:, 3]<13.1, boxes[:, 3]>=13.1]):
            rect = boxes[mask]
            if not len(rect):
                continue
            # Cull during the local solve. Recheck the full data at the result.
            near = np.maximum(np.minimum(rows[:, None, :2], rows[:, None, 2:4])-rect[:, 2:],
                              rect[:, :2]-np.maximum(rows[:, None, :2], rows[:, None, 2:4]))
            close = near.max(axis=2)<1.6
            if close.any():
                yield i, y, rows[close.any(axis=1)], rect[close.any(axis=0)]


def solve(data, pairs, dx, bias, load):
    def contacts(angle, dz):
        found = [[], []]
        for group, y, rows, boxes in pairs:
            gap, i, j = distance(rows, boxes, angle, 0., (dx, dz))
            found[group].append((gap, y, rows[i], boxes[j]))
        return found

    def residual(pose):
        return [min(g for g, *_ in hits)-bias for hits in contacts(*pose)]

    answer = root(residual, [1., 0.])
    angle, dz = answer.x
    if not answer.success or np.max(np.abs(residual(answer.x))) > 1e-6:
        raise ValueError('Unresolved contact pair')
    gap = min(distance(rows, boxes, angle, 0., (dx, dz))[0] for _, rows, boxes in data)
    if abs(gap-bias) > 1e-6:
        raise ValueError('Another surface touches first')
    result = dict(x_shift_mm=dx, key_radius_bias_mm=bias, angle_deg=round(angle, 5),
                  z_shift_mm=round(dz, 6), net_gap_mm=round(gap-bias, 7))
    if dx or bias:
        return result

    # Nominal line widths. Use a symmetric pair of sampled bands for each
    # closed contact. Their normals may differ from the smooth STEP faces.
    sites = []
    for hits in contacts(angle, dz):
        for side in (-1, 1):
            g, y, line, box = min(hits, key=lambda hit: abs(hit[1]-side*1.4999))
            if abs(g) > 1e-6:
                raise ValueError('Check left and right closure')
            (x, z), (u, w) = closest(line, box, angle, (dx, dz))
            sites.append(((x, y, z), (u, 0., w)))
    x, y, z = load['cases']['upright_stress']['cg_mm']
    a = np.radians(angle)
    px, _, pz = PIVOT_LINE
    rotated = (px+(x-px)*np.cos(a)-(z-pz)*np.sin(a), y,
               pz+(x-px)*np.sin(a)+(z-pz)*np.cos(a)+dz)
    weight = PointLoad('brush', rotated, (0., 0., -load['weight_N']))

    def balance(mu):
        return equilibrium([weight], [PointContact('brush', p, n, mu) for p, n in sites])

    example = balance(.03)
    if example.status != 'possible':
        raise ValueError('No support in nominal path comparison')
    result.update(sites_mm_and_normals=np.round(sites, 7).tolist(), zero_friction=balance(0.).status,
                  assumed_friction=.03, friction_case=example.status,
                  reactions_N=np.round(np.linalg.norm(example.forces_N, axis=1), 5).tolist())
    return result


def compare(body_name='body', notes=DIR/'notes'):
    load = json.loads((notes/'load.json').read_text())
    data = [record for offset in (-.0999, 0., .0999) for record in sections(offset, body_name)]
    pairs = list(groups(data))
    return [solve(data, pairs, dx, bias, load) for dx in (0., -.1, .1) for bias in (0., -.04, .04)]


if __name__ == '__main__':
    print(json.dumps(compare(), indent=2))
