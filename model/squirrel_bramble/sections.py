"""Inspect critical sections of the retained Q2C job and matching STEP stock."""
import json
from pathlib import Path

import cadquery as cq

from cad_inspection.sliced import retained_plate, slice_section
from execution.identity import digest
from model.squirrel_lookout.bed import wall_screen
from model.squirrel_lookout.joint import FIT, PIVOT
from physical_analysis.manufacturing import orca_linear_paths

DIR = Path('model/squirrel_bramble')


def stock():
    body, = cq.importers.importStep(str(DIR/'body.step')).solids().vals()
    x, _, z = PIVOT
    # Solid stock beneath both stops and behind each opposed journal.
    # Stay a micron clear of the planar cut on the cheek.
    side = FIT.cheek+.001
    blocks = dict(floor=((x-7.9, -4.12, z-10.45), (11.62, 8.24, 2.4)),
                  left=((x-3.75, side, z-4.5), (7.5, 3., 9.)),
                  right=((x-3.75, -side-3., z-4.5), (7.5, 3., 9.)))
    data = {}
    for key, (point, size) in blocks.items():
        missing = cq.Solid.makeBox(*size, point).cut(body)
        volume = sum(s.Volume() for s in missing.Solids())
        data[key] = dict(start_mm=point, size_mm=size, missing_mm3=round(volume, 7))
    return data


def sections():
    job = json.loads(Path('.execution/bramble-body.json').read_text())
    run = Path(job['slice']['kept_run_directory'])
    _, stl, code = retained_plate(run)
    record = json.loads((DIR/'notes/beds.json').read_text())['body']
    if (digest(code) != record['orca']['primary_gcode_sha256']['plate_1.gcode']
            or digest(stl) != record['stl_sha256'] or digest(DIR/'body.step') != record['step_sha256']):
        raise ValueError('Check the sliced input and retained toolpaths')
    result = dict(stock=stock())
    for name, start, end, levels in [
        ('chin', (-55., -6.55), (-21., -6.55), (0., 22.)),
        ('muzzle', (-57., -8.804), (-43., -8.804), (16., 28.)),
        ('pins', (23.3, -6.), (23.3, 6.), (11., 22.)),
        ('stops', (13., 0.), (31., 0.), (6., 20.))]:
        svg, cut = slice_section(run, start_mm=start, end_mm=end, z_mm=levels)
        (DIR/'notes'/(name+'.svg')).write_bytes(svg)
        result[name] = dict(bands=len(cut['bands']),
                            auxiliary=sum(b['kind'] == 'auxiliary' for b in cut['bands']))
    dx, dy, dz = cut['bed_translation_mm']
    if abs(dz) > 1e-6:
        raise ValueError('Unexpected Z translation')
    # A second XY screen credits the support interface below the single
    # empty layer. This measures plan coverage only, never actual sag.
    paths, trees = [], []
    for x, y, u, v, z, width, role in orca_linear_paths(code):
        if role == 'Support':
            trees.append((x-dx, y-dy, u-dx, v-dy, round(z+.2, 2), width, role))
        if role == 'Support interface':
            z = round(z+.2, 2)
        elif role.startswith(('Support', 'Brim', 'Skirt', 'Wipe', 'Ironing')):
            continue
        paths.append((x-dx, y-dy, u-dx, v-dy, z, width, role))
    result['including_interface'] = wall_screen(paths)
    result['including_tree_base'] = wall_screen(paths+trees)
    return result


if __name__ == '__main__':
    print(json.dumps(sections(), indent=2))
