"""Check the paired P5 hinge in the retained centred Orca PETG job."""
import json
from collections import defaultdict
from math import ceil, hypot
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree
from physical_analysis.manufacturing import orca_linear_paths
from model.phone_ring import mechanism as m

# Centred 270 mm bed, layout extrema -87.5 .. 83 + HEEL and -39.5 .. 39.5.
CX = 135 + 83 - (83+m.HEEL-87.5)/2
CY = 135 + 28 - m.AXIS
STEP = .04


def on_yoke(x,y,z):
    if y > 6.5:
        return False
    if y < -6.5:
        return True
    # Separator halfway between the two cones, clipped at the ear end.
    limit = min(m.ROOT-m.EAR_GAP/2,
                m.ROOT-m.PIVOT-m.CONE_GAP/2+hypot(y,z))
    return abs(x) > limit


def read(path):
    segments = defaultdict(list)
    roles = set()
    for x,y,x1,y1,z,w,role in orca_linear_paths(path):
        if max(x,x1) < 180:
            continue
        assert min(x,x1)>180 and w>0 and 'Brim' not in role and 'Support' not in role
        roles.add(role)
        x,y,x1,y1 = x-CX,CY-y,x1-CX,CY-y1
        layer = round(z/.2)
        assert abs(layer*.2-z)<1e-5
        mid = z-.1-m.HALF
        fixed = on_yoke(x,y,mid)
        assert fixed == on_yoke(x1,y1,mid) == on_yoke((x+x1)/2,(y+y1)/2,mid), (x,y,x1,y1,z)
        segments[layer,fixed].append((x,y,x1,y1,w))
    assert set(segments) == {(i,f) for i in range(1,55) for f in (True,False)}
    # Side walls alone would give a generous false pass for missing tips.
    for sign in (-1,1):
        reach = min(sign*x for x,y,u,v,w in segments[27,True]
                    if sign*x>0 and abs(y)<1)
        assert reach < m.ROOT-m.PIVOT+1, (sign,reach)
    print('Hinge roles',sorted(roles))
    return segments


def clouds(segments):
    # Endpoints included. Either nearest point moves at most STEP/2.
    by_width = defaultdict(list)
    for x,y,a,b,w in segments:
        n = max(1,ceil(hypot(a-x,b-y)/STEP))
        by_width[w].append(np.linspace((x,y),(a,b),n+1))
    return [(width,cKDTree(np.concatenate(groups))) for width,groups in by_width.items()]


def check(segments):
    minimum = {}
    previous = {}
    for i in range(1,55):
        pair = {f:clouds(segments[i,f]) for f in (True,False)}
        for f in (True,False):
            for j,other in [(i,pair),(i-1,previous)]:
                if not other or (i==j and f):
                    continue
                for w,a in pair[f]:
                    for v,b in other[not f]:
                        d = b.query(a.data)[0].min()-(w+v)/2-STEP
                        key = 'same' if i==j else 'adjacent'
                        if key not in minimum or d<minimum[key][0]:
                            minimum[key] = (float(d),i,j)
                        assert d>0, (key,d,i,j)
        previous = pair
    print('Lower bounds in mm and layer numbers',minimum)


def from_report(path):
    report = json.loads(Path(path).read_text())
    assert report['ok'] and report['slice']['ok']
    run = Path(report['slice']['kept_run_directory'])
    assert (run/'input.stl').read_bytes() == Path(__file__).with_name('phone_ring.stl').read_bytes()
    assert report['slice']['placement'] == 'center'
    return read(run/'plate_1.gcode')


if __name__ == '__main__':
    check(from_report(sys.argv[1]))
