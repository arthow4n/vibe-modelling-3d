"""Check a public interaction. Write snapshots and an index receipt with --write."""
import argparse
import json
from itertools import groupby
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from examples.fit.arm import NativeArm, Setup
from examples.fit.comparison import save_views
from examples.fit.coordination import Coordination
from examples.fit.trajectory import nearest_limits, task, under_load


def replay(limbs, results, step):
    """Match every displayed limb to the locked native chain and common setup.

    Increments limit sampling gaps in the study, not speed or human comfort.
    Keep the measured coordination flag separate from infeasibility.
    """
    if not all(np.isfinite(step[k]) and step[k] > 0 for k in ('degrees', 'mm')):
        raise ValueError('Specify positive angle and position sampling limits')
    arm, prior = NativeArm(), Coordination()
    for label, result in results.items():
        rows = [r for r in limbs if r['label'] == label]
        frames = [list(g) for _, g in groupby(rows, key=lambda r: r['at'])]
        if len(frames) != result['poses']:
            raise ValueError(f'{label} incomplete native replay')
        sides = {r['hand']['side'] for r in frames[0]}
        initial = rows[0]['hand']['arm']
        setup = Setup(tuple(initial['centre']), initial['yaw'])
        gap, angle, distance = np.inf, 0., 0.
        last, scores = {}, {}
        for frame in frames:
            if len(frame) != len(sides) or {r['hand']['side'] for r in frame} != sides:
                raise ValueError(f"{label} disappearing or duplicated hand at {frame[0]['at']}")
            for item in frame:
                h, at = item['hand'], item['at']
                side, a = h['side'], h['arm']
                clearance, pair = arm.replay(setup, h)
                if not clearance >= 0:
                    raise ValueError(f'{label} at {at}, {side} {pair} gap {clearance} mm')
                gap = min(gap, clearance)
                q = np.asarray(a['q'])
                xyz = np.asarray([a['elbow'], *h['P']])
                scores.setdefault(side, []).append((at, prior.score(q)))
                if side in last:
                    q0, x0, prev = last[side]
                    delta = np.rad2deg(np.max(abs(q-q0)))
                    travel = np.max(np.linalg.norm(xyz-x0, axis=1))
                    if (not prev < at <= np.floor(prev)+1 or delta > step['degrees']
                            or travel > step['mm']):
                        raise ValueError(f'{label} at {at}, {side} sampling jump '
                                         f'{delta:.3f} degrees or {travel:.3f} mm')
                    angle, distance = max(angle, delta), max(distance, travel)
                last[side] = q, xyz, at
        coordination = {}
        for side, values in scores.items():
            at, peak = max(values, key=lambda pair: pair[1])
            coordination[side] = dict(peak=float(peak), at=at,
                                      flagged=sum(int(v > prior.limit) for _, v in values))
        result['native'] = dict(poses=len(rows), bodyGap=gap, degrees=float(angle),
                                mm=float(distance), coordination=coordination)
        if 'side' in result:
            active = [r for r in rows if r['hand']['side'] == result['side']]
            result['native']['loadedWrist'] = under_load(arm, active, result.get('holds', [result]))
            # A supporting hand must sustain the case even during an
            # unloaded reach, release or repositioning of the other hand.
            support = result['support']
            if 'actor' in support:
                if support['side'] == result['side'] or support['side'] not in sides:
                    raise ValueError(f'{label} needs a distinct supporting hand')
                bracing = [r for r in rows if r['hand']['side'] == support['side']]
                result['native']['supportLimits'] = nearest_limits(arm, bracing, support['digits'])


def review_tasks(limbs, report):
    """Atypical combinations require an explicit review, never a silent pass.

    Keep the whole-action comparison with the checked recordings. A
    measured exception cannot waive a collision, a jump or a lost contact.
    """
    for group in report['tasks']:
        group['posture'] = task(limbs, group['actions'])
        record = Path(group['record']).read_text()
        for label in group['actions']:
            scores = report['results'][label]['native']['coordination']
            for side, score in scores.items():
                if not score['flagged']:
                    continue
                key = f"{label} {side} at {score['at']} ({score['flagged']} flagged)"
                if key not in record:
                    raise ValueError(f'Review free fingers for {key} in {group["record"]}')
                score['review'] = key


def blobs(files):
    """Use Git's own blob identity, including attributes, as in the staging area."""
    ids = subprocess.check_output(['git', 'hash-object', '--stdin-paths'], text=True,
                                  input=''.join(f+'\n' for f in files)).splitlines()
    return dict(zip(files, ids, strict=True))


def check(adapter, *, write):
    data = json.loads(subprocess.check_output(['node', 'examples/fit/review.mjs', adapter]))
    report = data['report']
    replay(data['limbs'], report['results'], report['step'])
    review_tasks(data['limbs'], report)
    for group in report['tasks']:
        print(group['chosen'], group['posture'])
    output = Path('docs/checks') / (Path(report['page']).stem + '.json')
    for label, result in report['results'].items():
        print(label, {k: v for k, v in result.items() if k != 'views'})
    with TemporaryDirectory() as d:
        scratch = Path(d)
        renders = {}
        for i, (file, picture) in enumerate(data['pictures'].items()):
            name = f'{i}.webp'
            save_views(scratch, {name: picture})
            renders[Path(file)] = (scratch / name).read_bytes()
        for file, pixels in renders.items():
            if write:
                file.parent.mkdir(exist_ok=True, parents=True)
                file.write_bytes(pixels)
            elif file.read_bytes() != pixels:
                raise ValueError(f'Changed view {file}')
    report['blobs'] = blobs(data['files'])
    rendered = json.dumps(report, indent=2, allow_nan=False, ensure_ascii=False)+'\n'
    if write:
        output.parent.mkdir(exist_ok=True)
        output.write_text(rendered)
    elif output.read_text() != rendered:
        raise ValueError(f'Changed review results {output}')
    print('Wrote' if write else 'Verified', output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('adapter', help='model/name/action.mjs')
    parser.add_argument('--write', action='store_true', help='Update the checked views and report')
    args = parser.parse_args()
    check(args.adapter, write=args.write)
