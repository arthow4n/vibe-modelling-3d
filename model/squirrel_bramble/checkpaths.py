"""Measure the reference key through the new body's sliced socket."""
from collections import defaultdict
import json
from pathlib import Path

import numpy as np

from cad_inspection.sliced import retained_plate
from execution.identity import digest
from model.squirrel_lookout_flex.bands import least
from model.squirrel_lookout_flex.motion import DIR as FLEX, SIDE, UNLOCK
from model.squirrel_lookout_flex.seat import groups, solve
from physical_analysis.manufacturing import orca_linear_paths, section_coverage

DIR = Path('model/squirrel_bramble')


def paths(key, beds):
    report = json.loads(Path(f'.execution/bramble-{key}.json').read_text())
    _, stl, code = retained_plate(Path(report['slice']['kept_run_directory']))
    saved = beds[key]
    if (digest(stl) != saved['stl_sha256']
            or digest(code) != saved['orca']['primary_gcode_sha256']['plate_1.gcode']):
        raise ValueError(f'Check the {key} slice')
    xyz = np.memmap(stl, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1']
    dx, dy = np.array([135, 135])-.5*(xyz.min((0, 1))+xyz.max((0, 1)))[:2]
    for x, y, u, v, z, w, role in orca_linear_paths(code):
        if not role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            yield x-dx, y-dy, u-dx, v-dy, z, w, role


def sections(beds):
    # Same 19 nominal 0.20 mm transverse layers and edge samples as
    # Lookout Flex. Keep the two physical print orientations distinct.
    key, body = defaultdict(list), defaultdict(list)
    for x, y, u, v, z, w, _ in paths('tail', beds):
        if 8.79 < z < 12.41 and min(x, u) < 33. and min(y, v) < 30:
            key[z].append((x, y, u, v, w/2))
    for x, y, u, v, z, w, role in paths('body', beds):
        if 10.1 < z < 30 and max(u, x) > 11 and min(y, v) < 3 and max(y, v) > -3:
            body[z].append((y, x, v, u, z, w, role))
    if len(key) != 19:
        raise ValueError('Check the key thickness')
    for offset in (-.0999, 0., .0999):
        result = []
        for z, rows in key.items():
            y = SIDE-z+.1+offset
            boxes = []
            for h, layer in body.items():
                spans = section_coverage(layer, x_mm=y, z_mm=h, span_mm=(12., 33.))
                boxes.extend((a, h-.2, b, h) for a, b in spans['intervals_mm'])
            result.append((y, np.array(rows), np.array(boxes)))
        yield offset, result


def compare():
    beds = json.loads((DIR/'notes/beds.json').read_text())
    reference = json.loads((FLEX/'notes/beds.json').read_text())['tail']
    if (reference['stl_sha256'] != beds['tail']['stl_sha256']
            or reference['settings'] != beds['tail']['settings']):
        raise ValueError('Check the reference key before reusing its load')
    cases, data = [], []
    for side, sample in sections(beds):
        turns = {str(a): round(least(sample, a), 5) for a in range(22)}
        draw = min(least(sample, UNLOCK, d) for d in np.arange(0., 11.01, .25))
        cases.append(dict(offset_in_band_mm=side, turn_gap_mm=turns,
                          least_draw_gap_mm=round(draw, 5), pull_first_mm=round(least(sample, 0., 1.), 5),
                          rear_1_deg_mm=round(least(sample, -1.), 5)))
        data.extend(sample)
    pairs = list(groups(data))
    seats = [solve(data, pairs, dx, bias) for dx in (0., -.1, .1) for bias in (0., -.04, .04)]
    return dict(cases=cases, seats=seats, section_count=len(data), draw_step_mm=.25, through_mm=11.)


if __name__ == '__main__':
    print(json.dumps(compare(), indent=2))
