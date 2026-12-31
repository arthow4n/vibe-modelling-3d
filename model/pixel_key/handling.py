"""Reconstruct both native arms. A geometric grip need not support any load."""
import argparse
import json
from pathlib import Path
import subprocess

from examples.fit.arm import NativeArm
from model.pixel_arc.handling import SETUP, replay, solve
from model.pixel_roll.handling import fit

SCRIPT = Path(__file__).with_name('arms.mjs')


def pressure(study):
    """Two independent balances. Use only contacts present at every height."""
    grips = [r for r in study['rows'] if r['phase'] in ('lift','return')]
    contacts = grips[0]['contacts']
    assert len(contacts) == 4 and all(r['contacts'] == contacts for r in grips)
    assert all(r['p'] == grips[0]['p'] and r['a'] == grips[0]['a'] for r in grips)
    assert [r['mm'] for r in grips] == [*range(0,181,5), *range(175,-1,-5)]
    out = {}
    for surface in ('skin','rigid'):
        sites = [dict(key=c['key'],point=c[surface]['point'],force=c[surface]['force'])
                 for c in contacts]
        for c in contacts:
            gap = c[surface]['travel' if surface == 'skin' else 'gap']
            assert 0 <= gap < .001
        arch, index, ring, little = sites
        grip = dict(hit=dict(point=arch['point'],force=arch['force']),pads=[index,ring,little])
        loads = {}
        for mu in (.25,.45,.50,.80):
            for drag in (None,.15,-.15):
                loads[f'{mu:.2f}_{drag}'] = solve(study,grip,mu,drag=drag)
        for name, keep in [('no_sides',[]), ('no_corner',[index,ring])]:
            loads[name] = solve(study,dict(grip,pads=keep),.5)
        for name, v in [('left',(-.1,1,0)),('right',(.1,1,0)),('out',(0,1,.1)),('in',(0,1,-.1))]:
            loads[name] = solve(study,grip,.5,direction=v)
        out[surface] = dict(sites=sites,solutions=loads)
    return out


def run(images=False):
    native = NativeArm()
    out = {}
    for heading in (0,-15,15,180,114,99):
        name = {99:'offset',114:'pinch',180:'reverse'}.get(heading,str(heading))
        study = json.loads(subprocess.check_output(['node',SCRIPT,'input',str(heading)]))
        rows, targets = study['rows'], study['targets']
        if heading in (-15,15):
            assert targets[-1] == hinge
            q = fit(native,targets[:-1][::-1],seed=common[:7])[::-1] + [common]
        elif heading == 180:
            # Same body and press path, including the approach, despite
            # the 180 degree change of the grip on the stationary case.
            assert len(targets) == 165
            assert all(abs(a-b)<1e-6 for v,w in zip(targets,main_targets)
                       for a,b in zip(v['position'],w['position']))
            q = main_chain[:len(targets)]
        else:
            q = fit(native,targets)
        if heading == 0:
            hinge, common = targets[70], q[70]
            main_targets, main_chain = targets, q
            assert rows[70]['a'] == 0 and rows[70]['phase'] == 'press'
            other = [.1,.24,0.,.4,.1,.01,0.] + targets[0]['fingers']
        solutions = dict(centre=SETUP.centre,yaw=SETUP.yaw,q=q,other=other)
        print(name,len(rows),'poses',flush=True)
        reach = replay(native,study,solutions,images and heading in (0,180),SCRIPT)
        print(name,reach['rejected'],reach['first'][:1],flush=True)
        active = [r for r in rows if r['phase'] in ('press','offset')]
        report = dict(reach=reach,first=active[0]['contacts'],last=active[-1]['contacts'])
        if heading == 0:
            report['loads'] = pressure(study)
        if heading == 99:
            report['offsets'] = [dict(dx=r['dx'],skin=r['contacts'][0]['skin']['travel'],
                                      rigid=r['contacts'][0]['rigid']['gap']) for r in rows]
        out[name] = report
    out['controls'] = json.loads(subprocess.check_output(['node',SCRIPT.with_name('pickup.mjs')]))
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    parser.add_argument('--images',action='store_true')
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(args.images),indent=2,allow_nan=False)+'\n')
