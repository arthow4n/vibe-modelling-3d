"""Orca Q2C G-code inspection. All positions are mm and all masses are grams."""
import json
from pathlib import Path
import re
from hashlib import sha256
import numpy as np
from scipy.spatial import cKDTree, ConvexHull

NUMBER = r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)'
FIELD = re.compile('([XYZEF])('+NUMBER+')')
EXCLUDE = {'Brim', 'Skirt', 'Custom', 'Support', 'Support interface'}
SHELL = {'Outer wall', 'Overhang wall', 'Inner wall', 'Bridge', 'Bottom surface'}


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def read(path):
    raw = path.read_text()
    if 'M83' not in raw or 'G90' not in raw:
        raise ValueError('This reader expects relative E with absolute XYZ')
    density, diameter = [float(re.search(r'; filament_'+k+': ('+NUMBER+')',raw)[1])
                         for k in ('density','diameter')]
    factor = density * np.pi * diameter**2 / 4000
    role, tags, segments = '', [], []
    x = y = z = None
    h = w = at = np.nan
    speed = 0
    for line in raw[raw.index(';LAYER_CHANGE'):].splitlines():
        if line.startswith(';TYPE:'):
            role = line[6:]
            if role == 'Custom':
                break
        elif line.startswith(';WIDTH:'):
            w = float(line[7:])
        elif line.startswith(';HEIGHT:'):
            h = float(line[8:])
        elif line.startswith(';Z:'):
            at = float(line[3:])
        elif line.startswith(('G2 ', 'G3 ', 'M82', 'G91')):
            raise ValueError(line)
        elif line.startswith(('G0 ', 'G1 ')):
            words = {letter:float(v) for letter,v in FIELD.findall(line.split(';',1)[0])}
            a,b = x,y
            x,y,z = words.get('X',x), words.get('Y',y), words.get('Z',z)
            speed = words.get('F',speed)
            e = words.get('E',0.)
            if e <= 0 or (a == x and b == y):
                continue
            if (None in (x,y,z,a,b) or not role or not 0<h<=.5 or not .1<w<2
                or abs(at-z) > .001 or speed<=0):
                raise ValueError([line,role,x,y,z,at,h,w])
            if role not in tags:
                tags.append(role)
            segments.append([a,b,x,y,z,h,w,factor*e,tags.index(role),speed])
    data = np.asarray(segments)
    if not np.isfinite(data).all() or len(data)<500:
        raise ValueError('Insufficient deposition data')
    return data, tags


def resample(layer, step=.13):
    lengths = np.linalg.norm(layer[:,2:4]-layer[:,:2],axis=1)
    count = np.maximum(1, np.ceil(lengths/step).astype(int))
    ix = np.repeat(np.arange(len(count)),count)
    fraction = (np.arange(len(ix)) - (count.cumsum()-count)[ix] + .5)/count[ix]
    p = layer[ix,:2] + fraction[:,None]*(layer[ix,2:4]-layer[ix,:2])
    return p, ix, (lengths/count)[ix]


def surface_screen(rows,tags):
    model = np.array([s not in EXCLUDE for s in tags])
    walls = np.array([s in SHELL for s in tags])
    support = np.array([s.startswith('Support') for s in tags])
    layers, starts = np.unique(rows[:,4], return_index=True)
    by_z = {}
    records = []
    support_ranges = []
    first = None
    for z, row in zip(layers,np.split(rows,starts[1:])):
        if np.ptp(row[:,4])>.0001 or not np.isclose(row[0,4],z):
            raise ValueError('Non-monotone layers')
        role = row[:,8].astype(int)
        use = model[role]
        data = row[use]
        supp = row[support[role]]
        if len(supp):
            support_ranges.append(np.array([*np.min(supp[:,:2],axis=0),*np.max(supp[:,:2],axis=0),z]))
        trees=[]
        for tool in (data,supp):
            if len(tool):
                p, ix, _ = resample(tool)
                trees.append((cKDTree(p),tool[ix,6]))
            else:
                trees.append(None)
        by_z[round(z,3)] = trees
        if not len(data):
            continue
        if first is None:
            first = data[:,:2]
            if z > .215:
                raise ValueError('Part does not start on the bed')
            continue
        scan = row[walls[role]]
        if not len(scan):
            continue
        p,ix,length = resample(scan)
        h = scan[0,5]
        if np.ptp(scan[:,5])>.005:
            raise ValueError('Mixed model heights within a layer')
        # A previous-layer bead counts with >= .05 mm horizontal overlap.
        # Also count a tree/interface with the set .20 mm air gap but keep
        # its contribution separate. Do not treat infill as an outer wall.
        touching, backed = np.zeros(len(ix), bool), np.zeros(len(ix), bool)
        for below, which, target in [(z-h,0,touching),(z-h-.2,1,backed),(z-h,1,backed)]:
            found = by_z.get(round(below,3))
            if found and found[which]:
                tree,width = found[which]
                d,i = tree.query(p)
                target |= d < .5*(scan[ix,6]+width[i])-.05
        discontinuity=np.r_[True, np.linalg.norm(scan[1:,:2]-scan[:-1,2:4],axis=1)>.02]
        broken = np.r_[True, (ix[1:]!=ix[:-1]) & discontinuity[ix[1:]]]
        for kind,gap in [('without_tree',~touching),('open',~(touching|backed))]:
            if not np.any(gap):
                continue
            runs = np.flatnonzero(broken | np.r_[True,gap[1:]!=gap[:-1]])
            size = np.add.reduceat(length,runs)
            ends = np.r_[runs[1:],len(ix)]
            for j in np.flatnonzero(gap[runs] & (size>.3)):
                lo,hi=runs[j],ends[j]
                slug=tags[int(scan[ix[lo],8])]
                point=p[(lo+hi)//2]
                records.append(dict(kind=kind,z=round(float(z),3),mm=round(float(size[j]),3),
                                    role=slug,xy=point.round(2).tolist(),start=bool(broken[lo]),
                                    end=bool(hi==len(ix) or broken[hi])))
        for key in list(by_z):
            if key<z-1:del by_z[key]
    return np.array(support_ranges), first[ConvexHull(first).vertices], records


def model_points(run,probe=False):
    stl = run/'input.stl'
    vertices = np.fromfile(stl,dtype=[('n','<3f4'),('f','<(3,3)f4'),('a','<u2')],offset=84)['f']
    lo, hi = vertices.min((0,1)), vertices.max((0,1))
    path = (run/'support_probe' if probe else run)/'plate_1.gcode'
    rows,tags = read(path)
    offset = 135 - (lo+hi)[:2]*.5
    rows[:,:4] -= np.tile(offset,2)
    include = np.array([t not in EXCLUDE for t in tags])[rows[:,8].astype(int)]
    model = rows[include]
    centres = np.column_stack([.5*(model[:,:2]+model[:,2:4]),model[:,4]-model[:,5]/2])
    mass = model[:,7]
    bounds = np.r_[model[:,:2].min(0)-lo[:2],model[:,:2].max(0)-hi[:2]]
    return rows,tags,centres,mass,bounds


if __name__=='__main__':
    import sys
    for raw in sys.argv[1:]:
        p, sep, option = raw.partition(':')
        rows,tags,centres,mass,bounds=model_points(Path(p),probe=option=='probe')
        print(raw,'edges',np.round(bounds,2),'mass',mass.sum(),'centre',np.average(centres,weights=mass,axis=0),flush=True)
        s,foot,r=surface_screen(rows,tags)
        if len(s):print('support ranges',s.min(axis=0),s.max(axis=0))
        for kind in ['without_tree','open']:
            bad=sorted([row for row in r if row['kind']==kind],key=lambda row:-row['mm'])
            print(kind,len(bad),bad[:4],flush=True)


def socket_paths(rows,tags):
    """Measure tree deposited inside the nominal extrusion through the mouth."""
    from bending import ROOT,N,DIRECTION
    from brush import BED,KEY,ROOM
    selected=np.array([t.startswith('Support') for t in tags])[rows[:,8].astype(int)]
    lines=rows[selected]
    if not len(lines):
        raise ValueError('Expected support in this PETG process')
    p,i,ds=resample(lines)
    xyz=np.column_stack([p,lines[i,4]])
    q=xyz-ROOT
    along=q@DIRECTION
    ab=np.column_stack([q@N,BED-p[:,1]])
    hull=ConvexHull(KEY)
    if len(hull.vertices)!=len(KEY):
        raise ValueError('The socket is no longer convex')
    gap=(ab@hull.equations[:,:2].T+hull.equations[:,2]).max(1)-ROOM
    reach=(along>0)&(along<26.)
    return dict(in_socket_mm=ds[reach & (gap<0)].sum(),
                close_to_socket_mm=ds[reach & (gap<lines[i,6]/2+.1)].sum(),
                sample_pitch_mm=.13)
