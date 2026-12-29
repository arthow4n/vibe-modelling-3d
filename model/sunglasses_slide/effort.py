"""Static scenarios for both cases. N, mm. Run with ./execute.py.

All contacts are samples from sites.mjs. A small gap is assumed closed
locally under load. Balance includes moments about all three axes. Neither
skin pressure nor effort to keep the grip is known.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from physical_analysis.statics import PointContact, PointLoad, equilibrium


def support(sites, loads, mu, gap, *, grip=False):
    contacts = [PointContact('body',p,n,mu) for p,n,d in sites if d<=gap]
    if not contacts:
        return 'out of reach'
    result = equilibrium(loads, contacts, sides=12)
    if result.status!='possible':
        return result.status
    normal = sum(np.dot(c.normal, f) for c,f in zip(contacts, result.forces_N, strict=True))
    return round(float(normal)/(2 if grip else 1),2)


def weight(where, magnitude):
    return PointLoad('body',where,(0,0,-magnitude))


def action(samples, y, z, gap):
    """Find the reachable contact that needs the least friction to apply this load."""
    force = np.array([0,y,z])
    possible = []
    for p,n,d in samples:
        normal = np.dot(force,n)
        if normal<=0 or d>gap:
            continue
        required = np.linalg.norm(force-normal*np.array(n))/normal
        possible.append((float(required), p, d))
    if not possible:
        raise ValueError('No purchase')
    required, position, distance = min(possible,key=lambda a:a[0])
    return PointLoad('body',position,force), required, distance


def check(kind, s):
    print(kind,'normal force totals under gravity. Columns for friction .25, .40, .60')
    friction = [.25,.40,.60]
    frame = weight([0,-8,32],.4)
    case = {k:[weight(*item) for item in s[k]] for k in ('shut','open')}
    for gap in (.65,.9,1.25):
        for state,loads in case.items():
            for full in (True,False):
                acting = loads+[frame] if full else loads
                print(gap,state,'full' if full else 'empty',
                      *(support(s['support'],acting,mu,gap) for mu in friction))
        print(gap,'frame squeeze',
              *(support(s['rim'],[frame],mu,gap,grip=True) for mu in friction))

    # Illustrative hand inputs. Isolate the supporting hand at two
    # limiting positions. The case is treated as one body at each instant.
    if kind=='slide':
        cases = [('start','shut',v,-.8*v) for v in (10,15,20)]
        cases += [('edge','open',v,-.35*v) for v in (5,10,15)]
        cases += [('finish','open',-v,-.05*v) for v in (5,10,15)]
    else:
        cases = [('start','shut',-v,v*ratio) for v in (3,5,8) for ratio in (.5,.7,1.0)]
        cases += [('finish','shut',v,0) for v in (3,5,8)]
    for site,state,y,z in cases:
        load, needed, gap = action(s[site],y,z,.9)
        loads = case[state]+[frame,load]
        row = ['slips' if mu<needed else support(s['support'],loads,mu,.9) for mu in friction]
        print(site,y,round(z,2),'at',np.round(load.point_mm,2),'requires',round(needed,3),
              'gap',round(gap,2),*row)


def compare_holds(s, samples):
    """Keep identical right-hand input while varying left pad contact area."""
    friction = [.25, .40, .60]
    print('Supporting normals in N, friction .25, .40, .60. Same acting hand throughout.')
    for site, state, y, z in [('start', 'shut', 10, -8), ('edge', 'open', 5, -1.75),
                              ('finish', 'open', -5, -.25)]:
        load, needed, _ = action(s[site], y, z, .9)
        loads = [weight(*item) for item in s[state]] + [weight([0, -8, 32], .4), load]
        for row in samples:
            for name in ('high', 'low'):
                for gap in (.26, .65, .90):
                    values = ['slips' if mu < needed else support(row[name], loads, mu, gap)
                              for mu in friction]
                    print(site, name, row['spacing'], gap, *values)


if __name__=='__main__':
    data = json.loads(subprocess.check_output(['node',Path(__file__).with_name('sites.mjs'),'--compare']))
    for name in ('slide','wrap'):
        check(name,data[name])
    compare_holds(data['slide'], data['bearings'])
