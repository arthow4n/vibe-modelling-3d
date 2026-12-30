"""Cross-section and support checks on the delivered Q2C layouts. Millimetres.

Give the evaluator --report files for retained, centred, unrotated plates.
"""
import json
import sys
from collections import defaultdict
from hashlib import sha256
from math import hypot
from pathlib import Path
from execution.print_mesh import artifact_bytes

from cad_inspection.sliced import retained_plate, slice_section
from model.pixel_grip.paths import clear_span, origin
from physical_analysis.manufacturing import orca_linear_paths

HERE = Path(__file__).resolve().parent


def read_run(path, folder):
    report = json.loads(Path(path).read_text())
    root = Path(report['slice']['kept_run_directory'])
    saved, mesh, code = retained_plate(root)
    name = Path(saved['model']).stem
    assert artifact_bytes(folder / (name+'.stl')) == mesh.read_bytes()
    assert report['slice']['input_sha256'] == saved['input_sha256']
    assert sha256(code.read_bytes()).hexdigest() == report['slice']['primary_gcode_sha256'][code.name]
    return root, name


def artwork(root, folder, views):
    for title, a, b, z in views:
        svg, data = slice_section(root, start_mm=a, end_mm=b, z_mm=z)
        if not any(row['kind'] != 'auxiliary' for row in data['bands']):
            raise ValueError(f'No paths at {title}')
        (folder / 'notes' / (title+'.svg')).write_bytes(svg)


def supports(root):
    x, y = origin(root)
    rows = [(a-x, b-y, c-x, d-y, z) for a,b,c,d,z,_,role in
            orca_linear_paths(root/'support_probe'/'plate_1.gcode') if role=='Support interface']
    print('Automatic interface count and XYZ extents in STL frame', len(rows))
    if rows:
        a,b,c,d,z = zip(*rows, strict=True)
        for group in (a+c,b+d,z):
            print(round(min(group), 2), round(max(group), 2))


def handle(root, *, trial):
    # Both thumb grooves print face down. Some long bridge-labelled moves
    # are over the panel core. Isolate the two actual groove closures.
    x, y = origin(root)
    left = 72.4 if trial else 138.4
    layers = defaultdict(list)
    for a,b,c,d,z,w,t in orca_linear_paths(root/'plate_1.gcode'):
        if z>2.21:
            break
        if not t.startswith(('Support','Brim')):
            layers[round(5*z)].append((a-x,b-y,c-x,d-y,z,w,t))
    for n, centre in ((9, left), (10, left+11)):
        moves = [p for p in layers[n] if 'Bridge' in p[-1] and
                 min(p[1],p[3])<=centre<=max(p[1],p[3])]
        if not moves:
            raise ValueError(f'No crossing bridge at {centre}')
        longest = max(clear_span(p, layers[n-1]) for p in moves)
        print('Z, bridge strokes crossing the groove, longest gap to prior layer',
              n/5, len(moves), round(longest, 3))


def profile(path):
    root, name = read_run(path, HERE)
    if name == 'slide_lining':
        settings = json.loads((root/'effective-settings.json').read_text())
        assert settings['wall_generator']=='classic' and settings['ironing_flow']=='50%'
        assert settings['filament_max_volumetric_speed']==['9']
        artwork(root, HERE, [('wall', (0, 36.), (0, 40.), (12, 21)),
                             ('floor', (0, -7.), (0, 7.), (0, 2.4)),
                             ('pad', (0, 94.), (0, 106.), (0, 2.4))])
    elif name in ('runner_trial','sunglasses_slide'):
        sample = name == 'runner_trial'
        supports(root)
        handle(root, trial=sample)
        if not sample:
            artwork(root, HERE, [('grip', (0, 131), (0, 157), (0, 4)),
                                 ('root', (81, 155), (88, 155), (9, 20)),
                                 ('tooth', (81, 157), (88, 157), (33, 41)),
                                 ('rail', (80, 0), (86, 0), (56, 65))])
    else:
        raise ValueError(name)


if __name__ == '__main__':
    for file in sys.argv[1:]:
        profile(file)
