"""Recheck the first-touch diagnostic. This cannot qualify a pickup or a print."""
import argparse
from base64 import b64encode
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from examples.fit.arm import NativeArm, Setup
from examples.fit.comparison import save_views
from examples.fit.coordination import Coordination


HERE = Path(__file__).parent


def native(work):
    """Check both displayed arms, including the deliberately bad hand/phone fits."""
    setup, arm, prior = Setup((0., 0., 0.), 0.), NativeArm(), Coordination()
    groups = {}
    with (work / 'limbs.jsonl').open() as stream:
        for line in stream:
            row = json.loads(line)
            label = row['id']
            stats = groups.setdefault(label, dict(samples=0, minBodyGap=100., flagged=0))
            if row['i'] != stats['samples']:
                raise ValueError(f'{label} missing pose')
            stats['samples'] += 1
            for key, side in [('left', 'l'), ('right', 'r')]:
                hand = row[key]
                if hand['side'] != side:
                    raise ValueError(f'{label} wrong hand')
                gap, pair = arm.replay(setup, hand)
                if not gap >= 0:
                    raise ValueError(f'{label}, {key} {pair} gap {gap} mm')
                stats['minBodyGap'] = min(stats['minBodyGap'], round(float(gap), 5))
                if prior.score(hand['arm']['q']) > prior.limit:
                    stats['flagged'] += 1
    return groups


def evidence(work):
    report = json.loads((work / 'report.json').read_text())
    report['native'] = native(work)
    if sum(k.startswith('rest') and ' ' not in k for k in report['native']) != 12:
        raise ValueError('Incomplete resting controls')
    (work / 'contact.json').write_text(json.dumps(report, allow_nan=False, indent=2) + '\n')
    shots = {}
    for view in ('far', 'front', 'palm', 'side'):
        pixels = (work / f'{view}1.rgba').read_bytes()
        shots[f'contact-{view}.webp'] = dict(width=520, height=450,
                                             rgba=b64encode(pixels))
    save_views(work, shots)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    args = parser.parse_args()
    with TemporaryDirectory() as name:
        work = Path(name)
        subprocess.run(['node', HERE / 'contact-replay.mjs', work], check=True)
        evidence(work)
        for file in ('contact.json', 'contact.svg', 'contact-far.webp', 'contact-palm.webp',
                     'contact-side.webp', 'contact-front.webp'):
            path = HERE / 'notes' / file
            if args.write:
                path.write_bytes((work / file).read_bytes())
            elif path.read_bytes() != (work / file).read_bytes():
                raise ValueError(f'{file}: first-touch evidence changed')
    print('First-touch study only. No observed whole pickup. No release decision.')


if __name__ == '__main__':
    main()
