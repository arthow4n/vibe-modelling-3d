"""Check play, and which way gravity acts on the independent links."""
import json
from itertools import combinations
from math import cos, radians, sin

import numpy as np

from model.squirrel_flick.animal import CENTRE
from model.squirrel_flick.brush import LAND, SIDE_TAB
from model.squirrel_flick.motion import FOLD, POSES, PRINT, SIDE, chain, from_bed, locations, upright
from model.squirrel_flick.operate import BLOCK, DIR, FREE, NAMES, components, meet


def root_roll(body, brush):
    # Centre the nominal 7.2 x 8.4 toe in the passage and raise it just
    # enough to roll without cutting the sill. Probe both directions.
    axis = (0, CENTRE, 10.6)
    result = []
    for angle in (-5., -3.5, 3.5, 5.):
        rise = SIDE_TAB/2*abs(sin(radians(angle)))
        def rolled(part):
            return upright(part).rotate(axis, (1, *axis[1:]), angle).translate((0, 0, rise))

        allowed = abs(angle) < 4.
        pair = meet(body, rolled(brush[0]), FREE if allowed else BLOCK, f'root roll {angle}')
        if allowed:
            for name, part in zip(NAMES[1:], brush[1:], strict=True):
                meet(body, rolled(part), FREE, f'folded roll {angle}, {name}')
        result.append(dict(degrees=angle, rise_mm=round(rise, 4),
                           overlap_mm3=round(pair.overlap_mm3, 5)))
    return result


def axial(pieces):
    # Same pin profile on each level. No play elsewhere during this test.
    report = {}
    for i, name in enumerate(NAMES[1:]):
        report[name] = {}
        for amount, rule in [(-.60, BLOCK), (-.49, FREE), (.55, FREE), (.65, BLOCK)]:
            link = pieces[i+1].translate((0, 0, amount))
            pair = meet(pieces[i], link, rule, f'{name} axial {amount}')
            report[name][str(amount)] = round(pair.overlap_mm3, 5)
    return report


def side_play(body, pieces):
    """Two deliberately compounded rolls at the tall pose.

    Roll each joint around a fore-aft line through its centre midway up
    the ring. Work from the last pivot back, so earlier tilts carry all
    later axes. Finally lean the whole assembly on the edge of the key.
    """
    bends = dict(POSES)[1076]
    parts = [upright(p) for p in from_bed(pieces, bends)]
    pivots = [(SIDE-LAND/2, z) for _, z in locations(bends)[:-1]]
    results = []

    def rotate(part, centre, angle):
        return part.rotate((0., *centre), (1., *centre), angle)

    for sign in (-1., 1.):
        tilted = parts.copy()
        blocked = {}
        for i in reversed(range(3)):
            label = f'roll at {NAMES[i+1]} sign {sign}'
            wrong = rotate(parts[i+1], pivots[i], sign*4.)
            pair = meet(parts[i], wrong, BLOCK, label+' 4 degrees')
            blocked[NAMES[i+1]] = round(pair.overlap_mm3, 5)
            for j in range(i+1, 4):
                tilted[j] = rotate(tilted[j], pivots[i], sign)
        rise = SIDE_TAB/2*abs(sin(radians(3.5)))
        whole = [rotate(p, (CENTRE, 10.6), sign*3.5).translate((0, 0, rise)) for p in tilted]
        assembly = [body, *whole]
        for i, j in combinations(range(len(assembly)), 2):
            meet(assembly[i], assembly[j], FREE, f'lean {sign}, pair {i}/{j}')
        initial = parts[-1].Center().y
        results.append(dict(degrees_per_pin=sign, key_degrees=sign*3.5,
                            pins_only_y_mm=round(tilted[-1].Center().y-initial, 4),
                            combined_y_mm=round(whole[-1].Center().y-initial, 4),
                            blocked_at_4_deg_mm3=blocked))
    return results


def moments(data):
    """Gravity torque divided by brush weight, in mm.

    A positive X offset from the pivot turns a joint towards its upper
    angle limit in the toy convention. Sum all the pieces it carries.
    """
    brush = data['plates']['tail']['build']
    w = np.array([brush[name]['line_area_mm2'] for name in NAMES])
    w /= w.sum()
    centres = np.array([brush[name]['path_centre_mm'] for name in NAMES])
    result = {}
    for i, (frame, bends) in enumerate(POSES):
        x = centres[:, 0].copy()
        levers = list(chain(bends))
        for j, ((p, a), (q, b)) in enumerate(zip(chain(PRINT), levers, strict=True), 1):
            u = radians(b-a)
            dx, dz = centres[j, :2]-p
            x[j] = q[0]+cos(u)*dx-sin(u)*dz
        distances = [float(w[j:] @ (x[j:]-q[0])) for j, (q, _) in enumerate(levers, 1)]
        if i == 0 and max(distances) >= 0:
            raise ValueError('Folded stops do not all load towards rest')
        cx, cy, _ = data['balance']['brush_centres_mm'][i]
        if abs(cx-w@x) > .001 or abs(cy-(SIDE-w@centres[:, 2])) > .001:
            raise ValueError('Recheck path centres')
        result[frame] = np.round(distances, 4).tolist()
    return result


if __name__ == '__main__':
    body, = components('body')
    tail = components('tail')
    report = dict(moment_per_weight_mm=moments(json.loads((DIR/'beds.json').read_text())),
                  axial_overlap_mm3=axial(tail), roll=root_roll(body, from_bed(tail, FOLD)),
                  side_play_1076=side_play(body, tail))
    print(json.dumps(report, indent=2))
