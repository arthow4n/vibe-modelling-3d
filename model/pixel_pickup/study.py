"""Reproduce the denied fixture study, including every public pose.

Run from the root with ./execute.py --threads 2 --isolated
model/pixel_pickup/study.py --check (or --write to replace the two records).
Nothing here can issue a print or product recommendation.
"""
import argparse
from dataclasses import asdict, replace
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import mujoco as mj
import numpy as np

from execution.batch import ScriptTask, run
from model.pixel_pickup import contact, rig, screens
from model.pixel_pickup.motion import simulate
from model.pixel_pickup.rig import Trial

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPORT = HERE/'notes/results.json'
PUBLIC = ROOT/'docs/objects/pixel-pickup.json'
BATCHES = 4

REPLAYS = {
    'lever': Trial(35,0,control='lever',friction=0.),
    'hang': Trial(0,0,control='hang'),
    'miss': Trial(0,0,control='miss'),
    'flat': Trial(0,0),
    'slight': Trial(5,0),
    'carry': Trial(10,0),
    'slip': Trial(15,0),
    'catch': Trial(15,0,friction=.5),
    'reverse': Trial(15,180),
    'across': Trial(15,90),
    'diagonal': Trial(15,0,diagonal=15),
    'return': Trial(10,0,returning=True),
}
CASES = {**REPLAYS,
         'left': Trial(15,0,diagonal=-15), 'high': Trial(10,0,high=18),
         'aim-left': Trial(10,0,aim=-3.), 'aim-right': Trial(10,0,aim=3.),
         'small': Trial(10,0,radius=6.), 'large': Trial(10,0,radius=7.5),
         'wide': Trial(10,0,radius=9.), 'low-traction': Trial(10,0,friction=.30),
         'low-drag': Trial(10,0,drag=.10), 'high-drag': Trial(10,0,drag=.60),
         'no-guide-friction': Trial(10,0,guide_friction=0.),
         'high-guide-friction': Trial(10,0,guide_friction=.30)}
for key in ('flat','carry','slip','catch','reverse','diagonal'):
    for tag, options in [
        ('time', dict(dt=.0001)), ('mesh', dict(facets=64)), ('hard', dict(contact_time=.0009)),
        ('fine', dict(facets=64,dt=.0001,contact_time=.0009))
    ]:
        CASES[f'{key}-{tag}'] = replace(CASES[key], **options)


def generate_batch(index, output):
    with output.open('x') as out:
        for i, (name, case) in enumerate(CASES.items()):
            if i % BATCHES == index:
                summary, frames = simulate(case, replay=name in REPLAYS)
                print(json.dumps([name, summary, frames], default=float, allow_nan=False),
                      file=out, flush=True)


def collect():
    with TemporaryDirectory(prefix='pixel-pickup-') as tmp:
        tasks = []
        for i in range(BATCHES):
            path = Path(tmp)/f'{i}.jsonl'
            tasks.append(ScriptTask(f'motion{i}', __file__, ('--batch',str(i),str(path)),
                                    outputs=(path,), threads=1))
        status = run(tasks)
        if any(value['exit_code'] != 0 for value in status.values()):
            raise RuntimeError(f'Incomplete motion simulation {status}')
        results, frames = {}, {}
        for task in tasks:
            for line in task.outputs[0].read_text().splitlines():
                name, result, samples = json.loads(line)
                if name in results:
                    raise ValueError(f'Duplicate trace {name}')
                results[name] = result
                if samples:
                    frames[name] = samples
    if results.keys() != CASES.keys() or frames.keys() != REPLAYS.keys():
        raise ValueError('Missing trials')
    return results, frames


def controls(results):
    """Instrument checks. Never turn these into product acceptance."""
    lever = results['lever']['first']
    arm = lever['normal_Nmm']/lever['compression_N']
    predicted = 2*rig.RADIUS*np.cos(np.deg2rad(35))
    miss, hang = results['miss'], results['hang']['hold']
    dt = CASES['miss'].dt
    t = miss['duration_s']
    fall = .5*rig.G*1000*t*(t-dt)
    target = rig.MASS*rig.G
    error = max(r['momentum_error_Ns'] for r in results.values())
    if not (abs(arm-predicted) < .02 and results['lever']['initial_change_deg'] > 1.
            and abs(hang['ring_up_N']-target) < .001 and hang['guide_peak_N'] == 0.
            and hang['backing_up_N'] == 0. and hang['travel_mm'] < .02
            and miss['peak_N'] == 0. and miss['first'] is None
            and abs(miss['com_final_mm']+fall) < .001 and error < .001):
        raise ValueError('Failed a load, sign, balance or separation control')
    return dict(lever_expected_mm=predicted, lever_measured_mm=arm, load_N=target,
                fall_mm=fall, worst_momentum_error_Ns=error)


def inputs():
    files = [*sorted(HERE.glob('*.py')), ROOT/'model/pixel_bridge/seating.py',
             ROOT/'model/pixel_bridge/contract.py', ROOT/'model/pixel_bridge/notes/verification_sources.json',
             ROOT/'uv.lock']
    return {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in files}


def build():
    source = inputs()
    results, frames = collect()
    from model.pixel_pickup import support

    calibration = controls(results)
    landing = support.survey()
    trials = {}
    public = {}
    for name, case in CASES.items():
        trials[name] = dict(trial=asdict(case), result=results[name])
        if name in REPLAYS:
            item = trials[name]
            if case.control == 'draw':
                item['overlay'] = support.overlay(case, frames[name])
            public[name] = dict(**item, stem=case.stem.tolist(), frames=frames[name])
    report = dict(inputs=source, mujoco=mj.__version__, controls=calibration, trials=trials,
                  screens=screens.screen(), smooth=contact.survey(5),
                  half_step=contact.survey(2.5), support=landing)
    fills, hulls = support.display(landing)
    viewer = dict(trials=public, support=landing, fills=fills, hulls=hulls, contacts=contact.map_rows(),
                  screens=report['screens'], controls=calibration,
                  geometry=dict(centre=rig.CENTRE_Y, pivot=rig.PIVOT_Z, radius=rig.RADIUS,
                                tube=rig.TUBE, half=rig.HALF.tolist(), mid=rig.MID.tolist(),
                                guides=rig.CRADLE))
    if inputs() != source:
        raise ValueError('Sources changed during simulation')
    return report, viewer


def rounded(value):
    if isinstance(value, dict):
        return {key:rounded(v) for key,v in value.items()}
    if isinstance(value, (tuple,list)):
        return [rounded(v) for v in value]
    if isinstance(value, (float,np.floating)):
        return float(f'{value:.8g}')
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--batch', nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.batch:
        index, path = args.batch
        if int(index) not in range(BATCHES):
            raise ValueError('Unknown batch')
        generate_batch(int(index), Path(path))
        return
    report, viewer = build()
    output = {
        REPORT:json.dumps(rounded(report), indent=2, allow_nan=False)+'\n',
        PUBLIC:json.dumps(rounded(viewer), separators=(',',':'), allow_nan=False)+'\n'
    }
    for path, content in output.items():
        if args.write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError(f'Outdated evidence at {path}')
    print(f'{len(CASES)} trials, {len(REPLAYS)} replays. Diagnostic only. DENY print and product.')


if __name__ == '__main__':
    main()
