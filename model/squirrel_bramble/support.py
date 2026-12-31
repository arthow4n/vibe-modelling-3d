"""Look for unsupported exterior paths under the nose, chest and elsewhere."""
import json
from math import hypot
from pathlib import Path

from cad_inspection.sliced import retained_plate, slice_section
from execution.identity import digest
from model.squirrel_lookout.bed import wall_screen
from physical_analysis.manufacturing import orca_linear_paths

DIR = Path('model/squirrel_bramble/notes')


def witness(paths, screen):
    """Project the flagged point onto every preceding nominal bead segment."""
    if screen['xyz_mm'] is None:
        return None
    x, y, z = screen['xyz_mm']

    def nearest(level, wall):
        for a, b, u, v, h, width, role in paths:
            if abs(h-level) > .0001 or (wall and role not in ('Outer wall', 'Overhang wall')):
                continue
            dx, dy = u-a, v-b
            t = ((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy or 1.)
            t = min(1., max(0., t))
            cx, cy = a+t*dx, b+t*dy
            d = hypot(x-cx, y-cy)
            yield (d if wall else d-width/2), width, role, cx, cy

    error, width, wall, *_ = min(nearest(z, True))
    if error > .001:
        raise ValueError('Check that the flagged point lies on an exterior line')
    edge, w, role, u, v = min(nearest(z-.2, False))
    return dict(wall=wall, width_mm=width, prior_role=role, prior_width_mm=w,
                closest_axis_xy_mm=[round(u, 4), round(v, 4)],
                edge_gap_mm=round(edge-width/2, 4))


def inspect(file, angle, spacing):
    job = json.loads(Path('.execution/'+file+'.json').read_text())
    run = Path(job['slice']['kept_run_directory'])
    report, stl, code = retained_plate(run)
    record = json.loads((DIR/'beds.json').read_text())['body']
    if (digest(stl) != record['stl_sha256'] or report['effective_settings']['support_type'] != 'tree(auto)'
            or not job['slice']['ok'] or not job['ok'] or not report['support_probe']['generated']
            or report['slicer_version'] != record['orca']['slicer_version']):
        raise ValueError('Check that the job used the same body mesh, tree mode and slicer')
    lines = set(line for line in code.read_text().splitlines() if line.startswith('; support_'))
    for key, value in [('threshold_angle', angle), ('interface_spacing', spacing), ('top_z_distance', .2)]:
        if f'; support_{key} = {value}' not in lines:
            raise ValueError('Check the G-code setting '+key)
    for name, start, end, levels in [
        ('chest', (-28., .123), (-6., .123), (8., 21.)),
        ('nose', (-57., -8.804), (-43., -8.804), (16., 28.))]:
        svg, cut = slice_section(run, start_mm=start, end_mm=end, z_mm=levels)
        if name != 'nose' or angle != 30:
            (DIR/f'{name}-{angle}.svg').write_bytes(svg)
    dx, dy, dz = cut['bed_translation_mm']
    if abs(dz) > 1e-6:
        raise ValueError('Unexpected Z translation')
    normal, trees = [], []
    through = 0
    for x, y, u, v, z, width, role in orca_linear_paths(code):
        x, y, u, v = x-dx, y-dy, u-dx, v-dy
        if role.startswith('Support'):
            if (max(x, u)+width/2 > 14 and z > 9
                    and min(y, v)-width/2 < 3 and max(y, v)+width/2 > -3):
                through += 1
            z = round(z+.2, 2)
        elif role.startswith(('Brim', 'Skirt', 'Wipe', 'Ironing')):
            continue
        (trees if role == 'Support' else normal).append((x, y, u, v, z, width, role))

    # Preserve all earlier paths when restricting the search to the nose.
    paths = normal+trees
    near = [(x, y, u, v, z, w, role if max(x, u) < -50 else 'Other')
            for x, y, u, v, z, w, role in paths]
    interface, full, nose = wall_screen(normal), wall_screen(paths), wall_screen(near)
    return dict(angle_deg=angle, spacing_mm=spacing, gcode_sha256=digest(code),
                estimates=report['plate_estimates'], support_lines_in_socket_box=through,
                including_interface=interface, including_tree_base=full, nose_with_base=nose,
                interface_point=witness(normal, interface), full_point=witness(paths, full),
                nose_point=witness(near, nose))


if __name__ == '__main__':
    print(json.dumps(dict(original=inspect('bramble-body', 30, .5),
                          closer=inspect('body-close', 45, .25)), indent=2))
