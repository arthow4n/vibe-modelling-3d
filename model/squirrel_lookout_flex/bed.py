"""Reopen both STEP beds and compare to their actual centred Orca jobs."""
from collections import defaultdict
import json
from math import pi
from pathlib import Path
import sys

import numpy as np

from cad_inspection.exchange import compare
from cad_inspection.sliced import retained_plate
from execution.identity import digest
from model.squirrel_flick.bands import check
from model.squirrel_flick.bed import adaptive, distribute
from model.squirrel_flick.brush import LAND
from model.squirrel_flick.meshes import triangles
from model.squirrel_flick.operate import NAMES
from model.squirrel_lookout.bed import material, wall_screen
from model.squirrel_lookout_flex.motion import DIR, chain, motion
from model.squirrel_lookout_flex.parts import components
from physical_analysis.manufacturing import orca_linear_paths


def retained(name):
    report = json.loads(Path(f'.execution/flex-{name}.json').read_text())
    if not report['ok'] or not report['slice']['ok']:
        raise ValueError(f'Slice failed for {name}')
    return Path(report['slice']['kept_run_directory'])


def feeds(code):
    """Match positive XY extrusion moves to the shared linear path reader.

    The latter verifies modes including relative E. Ignore primes, travel,
    start script and retractions. Units are grams of nominal PETG feed.
    """
    live = False
    x = y = None
    role = ''
    with code.open() as stream:
        for line in stream:
            if line.startswith(';LAYER_CHANGE'):
                live = True
            if line.startswith(';TYPE:'):
                role = line[6:].strip()
            if line.startswith(('G1 ', 'G0 ')):
                words = {s[0]: float(s[1:]) for s in line.split(';')[0].split()[1:]}
                u, v = words.get('X', x), words.get('Y', y)
                if live and role != 'Custom' and words.get('E', 0.) > 0 and (u, v) != (x, y):
                    yield (x, y, u, v), role, words['E']*pi*(1.75/2)**2*1.27/1000
                x, y = u, v


def plate(name):
    run = retained(name)
    source, stl, code = retained_plate(run)
    report = compare(DIR/f'{name}.step', mm=.06, fraction=.0035, slice_run=run, mesh_path=stl)
    meshes = list(triangles(stl, name))
    if report['enclosed_voids'] or report['solids'] != len(meshes):
        raise ValueError('Check shell count')
    report['adaptive'] = [adaptive(s, *m) for s, m in zip(components(name), meshes, strict=True)]
    lo = np.min([pts.min(0) for pts, _ in meshes], 0)
    hi = np.max([pts.max(0) for pts, _ in meshes], 0)
    dx, dy = np.array([135, 135])-.5*(lo+hi)[:2]
    settings = source['effective_settings']
    tail = name == 'tail'
    trees = name in ('tail', 'flick_body')
    if (settings['enable_support'] == '1') != trees or not source['support_probe']['generated']:
        raise ValueError(f'Check support use on {name}')
    paths, bridge, rings, aux, feed = [], [], [], [], {}
    for move, (words, label, grams) in zip(orca_linear_paths(code), feeds(code), strict=True):
        x, y, u, v, z, w, role = move
        if label != role or words != move[:4]:
            raise ValueError('Misaligned path feed')
        row = (x-dx, y-dy, u-dx, v-dy, z, w, role)
        if tail and z <= LAND+.001:
            rings.append(row[:6])  # include auxiliary lines
        if role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            aux.append(grams)
            continue
        paths.append(row)
        feed[id(row)] = grams
        if role == 'Bridge':
            bridge.append((np.hypot(u-x, v-y), *row[:5]))
    total = sum(feed.values())+sum(aux)
    if abs(total-source['plate_estimates'][0]['filament_g']) > .15:
        raise ValueError(f'Check feed mass {total}')
    auto = code if trees else run/'support_probe'/'plate_1.gcode'
    support = defaultdict(list)
    for x, y, u, v, z, w, role in orca_linear_paths(auto):
        if role.startswith('Support'):
            support[role].extend(((x-dx, y-dy, z), (u-dx, v-dy, z)))
    if tail:
        if ('; support_critical_regions_only = 1' not in code.read_text()
                or max(y for _, y, _ in support['Support']) > 29.
                or max(z for _, _, z in support['Support interface']) != 8.4):
            raise ValueError('Check trees under the key and in the grooves')
        lines = np.array(rings)
        report['radial_gaps_mm'] = [check(lines, p) for p, _ in chain(motion.PRINT)]
    else:
        if any(max(x for x, _, _ in points) > 0 for points in support.values()):
            raise ValueError('Check support near the body socket')
    if name == 'flick_body':
        if not support['Support interface'] or max(z for _, _, z in support['Support interface']) < 5.8:
            raise ValueError('Check support under the crouching chest')
    if name == 'body':
        old = DIR.parent/'squirrel_lookout'
        if report['stl_sha256'] != json.loads((old/'beds.json').read_text())['plates']['body']['stl_sha256']:
            raise ValueError('Changed body')
        if (DIR/'body.step').read_bytes().split(b'DATA;', 1)[1] != (old/'body.step').read_bytes().split(b'DATA;', 1)[1]:
            raise ValueError('Changed Lookout STEP geometry')
    subpaths, missed = distribute(meshes, paths)
    records = {}
    for key, group in zip(NAMES if tail else ['body'], subpaths, strict=True):
        hull, centroid, weight, item = material(group)
        mass = np.array([feed[id(row)] for row in group])
        centres = np.array([[(x+u)/2, (y+v)/2, z-.1] for x, y, u, v, z, *_ in group])
        centre = np.average(centres, axis=0, weights=mass)
        records[key] = {**item, 'line_area_mm2': round(float(weight), 4),
                        'feed_g': round(float(mass.sum()), 6),
                        'feed_centre_mm': centre.round(5).tolist()}
    if not tail:
        report['paw_hull'] = hull.round(8).tolist()
    report.update(settings=settings, critical_regions_only=tail, size_mm=np.round((hi-lo).astype(float), 3).tolist(),
                  wall_screen=wall_screen(paths), build=records,
                  part_g=round(sum(feed.values()), 6), auxiliary_g=round(sum(aux), 6),
                  reassigned_line_area_fraction=round(missed, 7),
                  longest_bridge_length_and_xyxy_z=None if not bridge else np.round(max(bridge), 3).tolist(),
                  support_bounds_mm={role: np.round([np.min(p, 0), np.max(p, 0)], 2).tolist()
                                     for role, p in support.items()}, probe_sha256=digest(auto))
    print(name, records, 'missed', missed, file=sys.stderr, flush=True)
    return report


if __name__ == '__main__':
    print(json.dumps({job: plate(job) for job in ['tail', 'body']}, indent=2))
