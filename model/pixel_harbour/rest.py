"""Fresh first touches from tilted rest. No pose carried over from a flat start."""
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from model.pixel_harbour.control import NativeArm, poses, reference


def trial(out):
    out.mkdir(exist_ok=True, parents=True)
    arm = NativeArm()
    for approach, yaw in product((0., 24., -24.), (0., 90., 180., 270.)):
        # Group only for replay. Each pose has a fresh copy of the search seed.
        angles = [0., 5., 10., 15.]
        starts = [poses(arm, reference(), approach, 'touch', 'pocket', yaw, 0., 63., initial=a)
                  for a in angles]
        assert [p['fold'][0] for p in starts] == angles
        group = dict(starts[0], poses=[p['poses'][0] for p in starts], fold=angles)
        path = out/f'rest{int(approach)}-{int(yaw)}.json'
        path.write_text(json.dumps(group))
        subprocess.run(['node', 'model/pixel_harbour/gesture.mjs', path,
                        '--log', path.with_suffix('.result')], check=True)
    collect(out)


def collect(out):
    rows = {p.stem: json.loads(p.read_text()) for p in sorted(out.glob('rest*.result'))}
    assert len(rows) == 12
    for name, row in rows.items():
        assert row['input'] == json.loads((out/(name+'.json')).read_text())
        assert len(row['observations']) == 4
        print(name, [(r['problem'] is None, r['measurements']['loop']['gap'],
                      r['measurements']['loop'].get('openingArm')) for r in row['observations']])
    (out/'starts.json').write_text(json.dumps(rows, allow_nan=False, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    if sys.argv[2:] == ['--collect']:
        collect(Path(sys.argv[1]))
    else:
        trial(Path(sys.argv[1]))
