"""Recheck the rejected process and waist options from retained Orca runs."""
import argparse
import json
from pathlib import Path


from bending import PRESS, flex, section_data
from paths import digest, model_points, socket_paths, surface_screen
from proof import plain

HERE = Path(__file__).resolve().parent


def read(report):
    folder = Path(json.loads(report.read_text())['slice']['kept_run_directory'])
    settings = json.loads((folder/'effective-settings.json').read_text())
    rows, tags, _, grams, _ = model_points(folder)
    data = dict(stl=digest(folder/'input.stl'), gcode=digest(folder/'plate_1.gcode'),
                settings=digest(folder/'effective-settings.json'), model_grams=grams.sum())
    return rows, tags, settings, data


def supports(report):
    rows, tags, process, data = read(report)
    _, _, spans = surface_screen(rows, tags)
    relevant = [x for x in spans if x['kind'] == 'open']
    data['support'] = {k: process[k] for k in ('support_type', 'support_threshold_angle',
                       'support_on_build_plate_only', 'max_bridge_length', 'support_interface_spacing')}
    data['channel'] = socket_paths(rows, tags)
    data['longest_mm'] = [max((s['mm'] for s in relevant if a <= s['z'] < b), default=0.)
                          for a, b in ((0, 2), (2, 30), (30, 52), (52, 120))]
    return data


def fuller(report):
    rows, tags, _, data = read(report)
    section = section_data(rows, tags, 1.21)
    data['stations'] = [[34.5, 25.2, 27, 5.68, 13.], [40., 27.6, 28, 5.4, 13.4],
                        [46., 32., 48, 8.15, 16.], [50., 40., 76, 10.4, 19.8]]
    data['section'] = section
    data['bend'] = {k: flex(section, k) for k in PRESS}
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('body', nargs=3, type=Path, help='38° tree, 29° tree and plate-only normal')
    parser.add_argument('tail', type=Path, help='Wider waist')
    args = parser.parse_args()
    prior = dict(supports=[supports(p) for p in args.body], fuller=fuller(args.tail))
    source = json.loads((HERE/'notes/evidence.json').read_text())
    if not all(row['stl'] == source['plates']['body']['exchange']['stl_sha256']
               for row in prior['supports']):
        raise ValueError('Compare the same body mesh across support strategies')
    print(json.dumps(prior, default=plain, allow_nan=False, indent=2))
