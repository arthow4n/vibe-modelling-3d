"""Reopen both test jobs and measure the material under the new body."""
from collections import Counter, defaultdict
import json
from pathlib import Path

import cadquery as cq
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
from model.squirrel_lookout_flex.bed import feeds
from model.squirrel_lookout_flex.motion import DIR as FLEX, chain, motion
from physical_analysis.manufacturing import orca_linear_paths

DIR = Path('model/squirrel_bramble')


def brush(stl, code, previous):
    """Confirm feed centres and bearing gaps on this exact re-slice."""
    if '; support_critical_regions_only = 1' not in code.read_text():
        raise ValueError('Check the support mode on the brush')
    meshes = list(triangles(stl, 'tail'))
    lo = np.min([pts.min(0) for pts, _ in meshes], 0)
    hi = np.max([pts.max(0) for pts, _ in meshes], 0)
    dx, dy = np.array([135, 135])-.5*(lo+hi)[:2]
    paths, feed, rings, supports = [], {}, [], defaultdict(list)
    for move, (coords, label, mass) in zip(orca_linear_paths(code), feeds(code), strict=True):
        if move[:4] != coords or move[-1] != label:
            raise ValueError('Check feed records')
        x, y, u, v, z, width, role = move
        row = x-dx, y-dy, u-dx, v-dy, z, width, role
        if z <= LAND+.001:
            rings.append(row[:6])
        if role.startswith('Support'):
            supports[role].extend(((x-dx, y-dy, z), (u-dx, v-dy, z)))
        if not role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            paths.append(row)
            feed[id(row)] = mass
    grouped, _ = distribute(meshes, paths)
    records = {}
    for key, group in zip(NAMES, grouped, strict=True):
        weights = np.array([feed[id(row)] for row in group])
        centres = [[(x+u)/2, (y+v)/2, z-.1] for x, y, u, v, z, *_ in group]
        centre = np.average(centres, axis=0, weights=weights)
        records[key] = dict(feed_g=round(float(weights.sum()), 6), feed_centre_mm=centre.round(5).tolist())
        if any(previous['build'][key][k] != v for k, v in records[key].items()):
            raise ValueError(f'Check the load for {key}')
    gaps = [check(np.array(rings), p) for p, _ in chain(motion.PRINT)]
    bounds = {k: np.round([np.min(p, 0), np.max(p, 0)], 2).tolist() for k, p in supports.items()}
    if json.loads(json.dumps(gaps)) != previous['radial_gaps_mm'] or bounds != previous['support_bounds_mm']:
        raise ValueError('Check gaps and trees around the joints')
    return dict(feed=records, radial_gaps_mm=gaps, support_bounds_mm=bounds, critical_regions_only=True)


def job(name):
    report = json.loads(Path(f'.execution/bramble-{name}.json').read_text())
    if not report['ok'] or not report['slice']['ok']:
        raise ValueError(f'Check the {name} slice')
    run = Path(report['slice']['kept_run_directory'])
    source, stl, code = retained_plate(run)
    folder = DIR if name == 'body' else Path('.execution/reference')
    step = folder/f'{name}.step'
    result = compare(step, mm=.06, fraction=.0035, slice_run=run, mesh_path=stl)
    if result['enclosed_voids'] or result['solids'] != (1 if name == 'body' else 4):
        raise ValueError('Check the STEP solids against the sliced file')
    result['settings'] = source['effective_settings']
    if name == 'tail':
        # Rebuild in scratch to leave the verified STEP header alone.
        reference = FLEX/'tail.step'
        previous = json.loads((FLEX/'notes/beds.json').read_text())['tail']
        if (reference.read_bytes().split(b'DATA;', 1)[1] != step.read_bytes().split(b'DATA;', 1)[1]
                or digest(reference) != previous['step_sha256']
                or result['stl_sha256'] != previous['stl_sha256']
                or result['orca']['plate_estimates'] != previous['orca']['plate_estimates']):
            raise ValueError('The reference brush has changed')
        result['delivered_step_sha256'] = digest(reference)
        result.update(brush(stl, code, previous))
        return result

    body, = cq.importers.importStep(str(step)).solids().vals()
    mesh, = triangles(stl, 'body')
    result['adaptive'] = adaptive(body, *mesh)
    result['surfaces'] = dict(Counter(f.geomType() for f in body.Faces()))
    dx, dy = np.array([135, 135])-.5*(mesh[0].min(0)+mesh[0].max(0))[:2]
    paths, weights, aux, bridges = [], [], [], []
    support, near = defaultdict(list), []
    for move, (coords, label, mass) in zip(orca_linear_paths(code), feeds(code), strict=True):
        if move[:4] != coords or move[-1] != label:
            raise ValueError('Path and feed records differ')
        x, y, u, v, z, width, role = move
        x, u, y, v = x-dx, u-dx, y-dy, v-dy
        row = x, y, u, v, z, width, role
        if role.startswith(('Support', 'Brim', 'Skirt', 'Wipe', 'Ironing')):
            aux.append(mass)
            if role.startswith('Support'):
                support[role].extend(((x, y, z), (u, v, z)))
                if (max(x, u)+width/2 > 14 and z > 9
                        and min(y, v)-width/2 < 3 and max(y, v)+width/2 > -3):
                    near.append(row)
            continue
        paths.append(row)
        weights.append(mass)
        if role == 'Bridge':
            bridges.append((np.hypot(u-x, v-y), *row[:5]))
    hull, _, _, build = material(paths)
    if abs(sum(weights)+sum(aux)-source['plate_estimates'][0]['filament_g']) > .15:
        raise ValueError('Check extruder feed accounting')
    centres = [[(x+u)/2, (y+v)/2, z-.1] for x, y, u, v, z, *_ in paths]
    build['feed_centre_mm'] = np.average(centres, axis=0, weights=weights).round(5).tolist()
    bounds = {k: np.round([np.min(p, 0), np.max(p, 0)], 2).tolist() for k, p in support.items()}
    result.update(body=build, paw_hull=hull.round(8).tolist(), part_g=round(sum(weights), 6),
                  auxiliary_g=round(sum(aux), 6), wall_screen=wall_screen(paths),
                  longest_bridge_length_xyxy_z_mm=np.round(max(bridges), 3).tolist() if bridges else None,
                  support_bounds_mm=bounds, support_lines_in_socket_box=len(near))
    return result


if __name__ == '__main__':
    print(json.dumps({key: job(key) for key in ('body', 'tail')}, indent=2))
