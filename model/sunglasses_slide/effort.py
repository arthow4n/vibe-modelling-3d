"""Static scenarios for both cases. N, mm. Run with ./execute.py.

All contacts are samples from sites.mjs. A small gap is assumed closed
locally under load. Case balance includes moments about all three axes.
Ideal load spreading on a prescribed area cannot predict skin pressure.
"""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from examples.fit.comparison import save_views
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


def pushes(s):
    """Keep the same three right-hand forces for both bracing grips."""
    for site, state, y, z in [('start', 'shut', 10, -8), ('edge', 'open', 5, -1.75),
                              ('finish', 'open', -5, -.25)]:
        load, needed, _ = action(s[site], y, z, .9)
        loads = [weight(*item) for item in s[state]] + [weight([0, -8, 32], .4), load]
        yield site, loads, needed


def compare_holds(s, samples):
    friction = [.25, .40, .60]
    print('Supporting normals in N, friction .25, .40, .60. Same acting hand throughout.')
    for site, loads, needed in pushes(s):
        for row in samples:
            for name in ('high', 'low'):
                for gap in (.26, .65, .90):
                    values = ['slips' if mu < needed else support(row[name], loads, mu, gap)
                              for mu in friction]
                    print(site, name, row['spacing'], gap, *values)


def spread(samples, gap, cell):
    """Combine coplanar cells on the same pad by area, keeping the centre.

    As in sunglasses_shell/pressure.py, discretise the part, not the hand.
    Keep separate face normals at edges. In the thumb-only test drop all
    moment constraints by moving both the load and contacts to the origin.
    """
    keep = [row for row in samples if row[2] <= gap]
    if not keep:
        return []
    xyz, normals, _, area, pads = zip(*keep, strict=True)
    p, n, a = map(np.asarray, (xyz, normals, area))
    if cell is None:
        p = np.zeros_like(p)
    _, digits = np.unique(pads, return_inverse=True)
    key = np.column_stack((np.rint(p/(cell or 1)), n.round(6), digits))
    _, i = np.unique(key, axis=0, return_inverse=True)
    total = np.bincount(i, weights=a)
    means = np.array([np.bincount(i, weights=a*x)/total for x in np.column_stack((p, n)).T])
    return [(x[:3], x[3:], w) for x, w in zip(means.T, total, strict=True)]


def peak(sites, loads, mu, sides):
    if not sites:
        return 'no area'
    contacts = [PointContact('body', p, n, mu) for p, n, area in sites]
    areas = [area for p, n, area in sites]
    result = equilibrium(loads, contacts, sides=sides, areas_mm2=areas)
    return result.status if result.peak_MPa is None else round(1000*result.peak_MPa)


def pressure(slide):
    print('Ideal peak normal traction in kPa. Columns for groove, edge and closure.')
    print('Hook: thumb load alone, no moment constraint. Areas in mm².')
    for step, cell, sides in [(1.2, 1.5, 12), (.6, 1.5, 12), (.3, .75, 20)]:
        cmd = ['node', Path(__file__).with_name('sites.mjs'), '--areas', str(step)]
        data = json.loads(subprocess.check_output(cmd))
        for name, rows in data.items():
            hook = name == 'hook'
            for gap in (.26, .65, .90):
                sites = spread(rows, gap, None if hook else cell)
                area = sum(a for _, _, a in sites)
                thumb = sum(a for _, _, d, a, digit in rows if digit == 'thumb' and d <= gap)
                for mu in ([.25, .4, .6] if step == .3 and gap == .90 else [.4]):
                    if hook:
                        # Required force on bar [0, -5, 2.5]. Apply its
                        # opposite as the load the thumb must balance.
                        out = [peak(sites, [PointLoad('body', (0, 0, 0), (0, 5, -2.5))], mu, sides)]
                    else:
                        out = [peak(sites, loads, mu, sides) if mu >= needed else 'slips'
                               for _, loads, needed in pushes(slide)]
                    print(step, name, gap, mu, 'area', round(area, 2), 'thumb', round(thumb, 2), *out)


if __name__=='__main__':
    data = json.loads(subprocess.check_output(['node',Path(__file__).with_name('sites.mjs'),'--compare']))
    for name in ('slide','wrap'):
        check(name,data[name])
    compare_holds(data['slide'], data['bearings'])
    folder = Path(__file__).with_name('notes')
    if '--write' in sys.argv:
        save_views(folder, data['pictures'])
    else:
        with TemporaryDirectory() as d:
            save_views(Path(d), data['pictures'])
            for name in data['pictures']:
                if (Path(d)/name).read_bytes() != (folder/name).read_bytes():
                    raise ValueError(f'Changed grip comparison {name}')
    if '--areas' in sys.argv:
        pressure(data['slide'])
