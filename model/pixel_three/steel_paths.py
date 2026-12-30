"""Glide R2 · audit three retained Q2C slices and their matching STEP beds.

Use the commands under notes/glide_r2.md. Widths are commands. Model each
extrusion as a capsule extruded through one layer. No flow or sag model.
"""
from hashlib import sha256
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import numpy as np

from cad_inspection.exchange import compare
from cad_inspection.sliced import slice_section
from model.pixel_grip.paths import collect
from model.pixel_three import casework as c, hoops, ramps, steel as s
from model.pixel_three.paths import window
from physical_analysis.manufacturing import orca_linear_paths, section_coverage

HERE = Path("model/pixel_three")
R = 1.005  # high side of the measured dowel range
LOOP_Y, HUB_Y = 50.23, -18+s.Y
STEP = .20


def joint(layers, x):
    """Reuse the original opposing staircase test in the R2 bed frame."""
    def rows(dx, y, a, b):
        return ramps.section(layers,x+dx,y,a,b)

    arms = [(rows(-k,LOOP_Y,-16,-2),rows(k,HUB_Y,-16,-2))
            for d in (13.1,13.7,14.4,16) for k in (-d,d)]
    slot = sum([rows(k,HUB_Y,-3,6.6) for k in (-19.5,-18,18,19.5)],[])
    bore = sum([rows(k,LOOP_Y,-3,3) for k in (-16,-14,-8,0,8,14,16)],[])

    def air(strip, y, z):
        return ramps.space(strip,y,z)+c.PIN-R

    result = []
    for i in range(101):
        angle = hoops.limit()*i/100
        ca,si = cos(radians(angle)),sin(radians(angle))
        d = hoops.travel(angle)
        up = max(ramps.lift(a,b,angle) for a,b in arms)
        a = ramps.free(.7,lambda u: air(slot,d,ramps.HUB+u)>=0)
        b = ramps.free(.7,lambda u: air(bore,si*u,ramps.LOOP+ca*u)>=0)
        result.append((a+b-up,angle))
    worst,angle = min(result)
    radial = air(bore,0,ramps.LOOP)
    straight = min(air(slot,i/20,ramps.HUB) for i in range(73))
    assert min(worst,radial,straight)>0
    return dict(bore_mm=radial,slot_mm=straight,ramp_spare_mm=worst,ramp_degrees=angle)


def distances(a,b):
    """Array of signed XY gaps between every pair of stroked segments."""
    def endpoint(p,q):
        dx,dy = p[...,2]-p[...,0],p[...,3]-p[...,1]
        fx,fy = q[...,0]-p[...,0],q[...,1]-p[...,1]
        u = np.clip((dx*fx+dy*fy)/np.maximum(dx*dx+dy*dy,1e-12),0,1)
        return np.hypot(fx-u*dx,fy-u*dy), dx*fy-dy*fx

    i,c1 = endpoint(a,b)
    j,c2 = endpoint(a,b[...,[2,3,0,1]])
    k,c3 = endpoint(b,a)
    m,c4 = endpoint(b,a[...,[2,3,0,1]])
    cross = (c1*c2<0)&(c3*c4<0)
    d = np.where(cross,0,np.minimum(np.minimum(i,j),np.minimum(k,m)))
    return d-a[...,4]-b[...,4]


def post_sections(key):
    """Approximate adjoining footprints inside each 1.4 mm post.

    Check from the base through the slender neck, including gaps visible
    in the lower layers. Even solid fill is not a bond area measurement.
    """
    widths, overlaps, gaps = [], [], []
    pitch = .02
    for sign in (-1,1):
        y = s.MID+sign*s.PITCH
        previous = None
        for n in range(1,33):
            lines = [(a,b,u,v,n*STEP,2*r,'Part') for a,b,u,v,r,k in key if k==n]
            def at(x,r):
                return section_coverage(lines,x_mm=x,z_mm=n*STEP,span_mm=(y-r,y+r))

            if n>=22:
                widths.append(at(s.STUD_X,.95)['filled_width_mm'])
            gaps.append(at(s.STUD_X,s.STUD_R)['internal_gap_mm'])
            sections = []
            for dx in np.arange(-s.STUD_R+pitch/2,s.STUD_R,pitch):
                chord = (s.STUD_R**2-dx**2)**.5
                sections.append(at(s.STUD_X+dx,chord)['intervals_mm'])
            if previous:
                overlap = sum(max(0,min(b,d)-max(a,c))
                              for lower,upper in zip(previous,sections)
                              for a,b in lower for c,d in upper)
                overlaps.append(overlap*pitch)
            previous = sections
    assert min(widths)>1 and min(overlaps)>0
    return dict(post_filled_width_mm=min(widths),post_pair_overlap_mm2=min(overlaps),
                post_centre_gap_mm=max(gaps))


def keeper(layers, x):
    """All layers of the straight key and the socket they pass on entry."""
    b = s.gate(tool=False,formed=False).val().BoundingBox()
    dx,dy = (b.xmin+b.xmax)/2-x-25,(b.ymin+b.ymax)/2-36
    bars, key = [], []
    for n,lines in layers.items():
        for a,b,u,v,z,w,t in lines:
            if x+21<a<x+29 and 27<b<45:
                key.append((a+dx,b+dy,u+dx,v+dy,w/2,n))
            if max(a,u)>x+16 and min(a,u)<x+24 and max(b,v)>-28 and min(b,v)<-9:
                bars.append((a-x,b+18,u-x,v+18,w/2,n))
    bars,key = np.array(bars),np.array(key)
    assert 0<s.FOOT-c.FILM<STEP
    closest = []
    for n in np.unique(key[:,5]):
        # A key course overlaps the one above at seating (+.15 mm),
        # and passes all the courses below on the way in.
        p,q = key[key[:,5]==n],bars[bars[:,5]<=n+1]
        closest.append(np.min(distances(p[:,None,:],q[None,:,:])))
    assert min(closest)>0
    return dict(keeper_entry_mm=min(closest),**post_sections(key))


def probe(root,x,y):
    # Report and verify locations, including a failure for unexpected support.
    sides = [[],[]]
    path = root/'support_probe'/'plate_1.gcode'
    for a,b,u,v,z,_,t in orca_linear_paths(path):
        if t=='Support interface':
            for i,j in ((a,b),(u,v)):
                assert 16<abs(i-x)<21 and -4<j-y<3, (i-x,j-y)
            sides[int(a>x)].append(z)
    return dict(left=len(sides[0]),right=len(sides[1]),z_mm=sorted(set(sum(sides,[]))),
                sha256=sha256(path.read_bytes()).hexdigest())


def check(job, reports):
    name = "glide_r2_"+job
    data = json.loads((reports/(name+".json")).read_text())
    run = data['slice']
    assert data['ok'] and run['ok'] and run['support_probe']['ok']
    root = Path(run['kept_run_directory'])
    out = compare(HERE/(name+".step"),mm=.005,fraction=.001,
                  sliced_sha256=run['input_sha256'],slice_run=root)
    assert out["solids"]==dict(hinge=3,grip=5,trial=6)[job]
    assert out["orca"]["cad"]["source_sha256"]==sha256((HERE/(name+".py")).read_bytes()).hexdigest()
    layers,x0,y0 = collect(root)
    x = 0 if job=="hinge" else 91
    print(job,out["max_coordinate_error_mm"],out["max_relative_volume_error"],flush=True)
    by_z = {round(n*STEP,2):ls for n,ls in layers.items()}
    measurements = {**keeper(layers,x),**joint(by_z,x)}
    out["command_screen"] = {k:round(float(v),5) for k,v in measurements.items()}
    out["interface_commands"] = probe(root,x0+x,y0-18)
    print(out["command_screen"],out["interface_commands"],flush=True)
    window(by_z,"Left slot",x-19,-18.6,11,14,2.4,4.6)
    window(by_z,"Right slot",x+19,-18.6,11,21,2.4,5.6)
    window(by_z,"Bore",x,LOOP_Y,38,10,3.8,5.2)
    if job=="hinge":
        for tag,xy1,xy2 in (("slot",(-18.5,-24),(-18.5,-13)),
                            ("key",(24.13,27),(24.13,45))):
            svg,info = slice_section(root,start_mm=xy1,end_mm=xy2,z_mm=(0,7))
            assert abs(info["bed_translation_mm"][0]-x0)<.002
            (reports/("r2_"+tag+".svg")).write_bytes(svg)
    return out,run["effective_settings"]


if __name__=="__main__":
    reports = Path(sys.argv[1])
    rows = [check(job,reports) for job in ("hinge","grip","trial")]
    settings = rows[0][1]
    assert all(v==settings for _,v in rows)
    sources = {f:sha256((HERE/f).read_bytes()).hexdigest()
               for f in ("steel.py","hoops.py","beds.py","casework.py")}
    record = dict(source_sha256=sources,settings=settings,beds=[r for r,_ in rows])
    (reports/"glide_r2_beds.json").write_text(json.dumps(record,indent=2)+"\n")
