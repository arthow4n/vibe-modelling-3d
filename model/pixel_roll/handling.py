"""Reproduce the two-arm trials and both independent force balances."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np

from examples.fit.arm import NativeArm
from model.pixel_arc.handling import FRAME, POSTURE, SETUP, replay, solve

SCRIPT = Path(__file__).with_name('arms.mjs')
# Same torso, axes, limits and hand dimensions. Keep wrist deviation
# away from a stop by using the redundant rotation about the shoulder.
WEIGHTS = np.array([1., 1., 1., 1., 1., 4., 2.])


def fit(native, items, seed=POSTURE):
    last = np.asarray(seed)
    chain = []
    for target in items:
        position = FRAME @ target['position'] + [0., 0., target['mm']]
        axes = FRAME @ np.array(target['axes']).T
        q = native.fit_wrist(SETUP,'r',np.r_[last,target['fingers']],position,axes,
                             posture=.85*last+.15*POSTURE,weights=WEIGHTS,clearance=None)
        last = q[:7]
        chain.append(q.tolist())
    return chain


def pressure(study):
    """Two solutions using only the measured sites and their own normals."""
    grips = [r for r in study['rows'] if r['phase'] in ('lift','return')]
    contacts = grips[0]['contacts']
    assert len(contacts) == 5 and all(r['contacts'] == contacts for r in grips)
    assert all(r['p'] == grips[0]['p'] and r['a'] == grips[0]['a'] for r in grips)
    assert [r['mm'] for r in grips] == [*range(0,181,5), *range(175,-1,-5)]
    out = {}
    for surface in ('skin','rigid'):
        sites = [dict(key=c['key'],point=c[surface]['point'],force=c[surface]['force'])
                 for c in contacts]
        # Keep 0.4 N on the inside of the bow without friction credit.
        bar, arch, index, ring, little = sites
        grip = dict(hit=dict(point=arch['point'],force=arch['force']),pads=[bar,index,ring,little])
        loads = {}
        for mu in (.25,.45,.50):
            for drag in (None,.15,-.15):
                loads[f'{mu:.2f}_{drag}'] = solve(study,grip,mu,drag=drag)
        for name, keep in [('no_sides',[bar]), ('no_corner',[bar,index,ring])]:
            loads[name] = solve(study,dict(grip,pads=keep),.5)
        for name, v in [('left',(-.1,1,0)),('right',(.1,1,0)),('out',(0,1,.1)),('in',(0,1,-.1))]:
            loads[name] = solve(study,grip,.5,direction=v)
        out[surface] = dict(sites=sites,solutions=loads)
    return out


def opening(rows):
    moments = [m for r in rows for m in r['moments']]
    return dict(count=len(rows),side=min(r['side'] for r in rows),
                alignment=min(r['alignment'] for r in rows),
                min_drive_mm=min(m['drive'] for m in moments),
                max_steering_mu=max(m['steer'] for m in moments),
                first=rows[0]['contact'],last=rows[-1]['contact'])


def run(images=False):
    native = NativeArm()
    out = {}
    for heading in (0,-15,15,99):
        name = 'offset' if heading == 99 else str(heading)
        study = json.loads(subprocess.check_output(['node',SCRIPT,'input',str(heading),'1']))
        rows, targets = study['rows'], study['targets']
        if heading in (-15,15):
            # Branches share the full first contact including elbow pose.
            assert targets[-1] == hinge
            q = fit(native,targets[:-1][::-1],seed=common[:7])[::-1] + [common]
        else:
            q = fit(native,targets)
        if heading == 0:
            hinge, common = targets[70], q[70]
            assert rows[70]['a'] == 0 and rows[70]['phase'] == 'press'
            other = [.1,.24,0.,.4,.1,.01,0.] + targets[0]['fingers']
        solutions = dict(centre=SETUP.centre,yaw=SETUP.yaw,q=q,other=other)
        print(name,len(rows),'poses',flush=True)
        reach = replay(native,study,solutions,images and heading == 0,SCRIPT)
        print(name,reach,flush=True)
        active = [r for r in rows if r['phase'] in ('press','offset')]
        report = dict(reach=reach,opening=opening(active))
        if heading == 0:
            report.update(loads=pressure(study),controls=study['controls'],
                          stroke_mm=active[0]['p']['z']-rows[191]['p']['z'],
                          sweep_deg=rows[191]['a'])
        if heading == 99:
            report.update(offsets=[r['offset'] for r in rows])
        out[name] = report
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--images',action='store_true')
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(args.images),indent=2,allow_nan=False)+'\n')
