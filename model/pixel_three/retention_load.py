"""Glide R3. Separating loads, tolerances and support sensitivity.

Centred, flat parts unless stated. Explicitly excludes screw preload, sustained
loading, impact, thermal changes, joint slip, root strain and thread failure.
The friction checks reuse the two R2 statics models at the R3 gross weight.
"""
import json
from math import acos, degrees, hypot, sqrt
from pathlib import Path
import subprocess

import cadquery as cq
import numpy as np

from model.pixel_three import retention as r, steel, support, withdraw
from physical_analysis import PETG_SCREEN

HERE = Path(__file__).resolve().parent
A, B = r.X + r.CORNER_R/sqrt(2), r.Y + r.CORNER_R/sqrt(2)


def weight(shell, hardware):
    grip = steel.swivel()
    pin = grip.pop("axle")
    plastic = sum(x.val().Volume() for x in [*shell.values(),*grip.values()])
    metal = sum(x.val().Volume() for x in [pin,*hardware.values()])
    gross = 226 + (1.3*plastic + 8*metal)/1000
    print("Polymer and hardware gauges mm³, estimated total g",plastic,metal,gross)
    assert gross*9.81/1000 < 3


def seats(shell, hardware):
    # Contact area at the nominal bearing plane, excluding the screw pilot
    # and interrupted surfaces. Repeat with smaller, centred hardware.
    bearing = {}
    for short in (False,True):
        for smaller in (False,True):
            name,side = (("tray","shield") if short else ("rim","tray"))
            z,thread = (r.c.BACK,r.BACK_SEAT) if short else (r.RIM_SEAT,r.CORNER_SEAT)
            top,nut = ("back","nut") if short else ("front","trap")
            head_r,half = (1.85,1.975) if smaller else (r.HEAD,r.NUT/2)

            def tool(shape):
                if short:
                    return r.c.xy(shape,*r.FASTENERS["tr"]).val()
                return r.at_corner(r.c.xy(shape,r.CORNER_R,0),"tr").val()

            cap = tool(r.c.disc(head_r,z-.1,z+.1))
            square = tool(r.c.block(-half,half,-half,half,thread-.1,thread+.1))
            for key,body,at,item in ((top,name,z,cap),(nut,side,thread,square)):
                patches = [f for f in shell[body].val().Faces() if f.BoundingBox().zlen<1e-6
                           and abs(f.BoundingBox().zmin-at)<1e-6]
                area = sum(f.intersect(item).Area() for f in patches)
                if not smaller:
                    actual = sum(f.intersect(hardware[key+"_tr"].val()).Area() for f in patches)
                    assert abs(area-actual)<1e-5
                print(key,"centred area mm²","small" if smaller else "nominal",area)
                assert area>0
                bearing[key]=area

    # One admissible normal force distribution. Balance force and both
    # moments. Four screws need not share load this way in a real assembly.
    for load in (3.,9.):
        for x in (0.,17.):
            y = r.SEAT.y
            pos = np.array([(a,b) for a in (-A,A) for b in (-B,B)])
            f = load*np.prod(1+pos*[x/A**2,y/B**2],axis=1)/4
            assert np.all(f>0) and abs(sum(f)-load)<1e-8
            assert np.allclose(f@pos,load*np.array([x,y]))
            area = min(bearing["front"],bearing["trap"])
            print("Normal N, X offset mm, peak N, nominal MPa, single-seat MPa",
                  load,x,max(f),max(f)/area,load/area)


def beam(rim):
    # Flexibility of the screen rails between corner fasteners. The longer
    # notch width extends the weak section across both end fillets.
    def section(x):
        plane = cq.Face.makePlane(14,24,(x,r.S.KEYS[0][0],-4),(0,1,0))
        face, = plane.intersect(rim.val()).Faces()
        return cq.Shape.matrixOfInertia(face)[0][0]

    whole,key = section(39),section(-39)
    print("Centroidal Ixx mm^4, whole rail and key window",whole,key)
    y = np.linspace(-B,B,8001)
    notch = np.logical_or.reduce([abs(y-mid)<length/2+2.65 for mid,length in r.S.KEYS])
    # Simply supported beam with total distributed rail load 1.5 N.
    # Solve both end moments for zero rotation for the fixed-end comparison.
    m = 1.5*(B**2-y**2)/(4*B)
    virtual = (B-np.abs(y))/2
    basis = np.array([np.ones_like(y),y])
    for name,I in (("plain",np.full_like(y,whole)),("keys",np.where(notch,key,whole)),
                   ("early split",np.where(notch,1.66,20.02))):
        for E in (PETG_SCREEN.youngs_modulus_MPa,1700.):
            k = 1/(E*I)
            end = np.linalg.solve((basis*k)@basis.T,(basis*k)@m)
            fixed = m-end@basis
            print(name,E,"centre lift mm pinned and fixed",
                  *(float(np.trapezoid(case*virtual*k,y)) for case in (m,fixed)))


def sensitivity():
    # Independent shifts at two mating faces. Axial and radial limits
    # are separate, not a statistical process model.
    for e in (0.,.05,.10):
        shift = 2*e
        text = dict(rest=r.REST_GAP-shift, swivel=r.c.MOUTH-shift, flange=r.c.RADIAL-shift,
                    axial=r.c.FLOAT-shift,
                    chamber_stack=(r.c.SHOULDER-r.SHEET)+(r.SHEET-r.c.FILM)-r.c.RIM-3*e,
                    rest_axial=-shift, register_standoff=shift,
                    front_gap=r.GLASS_ROOM-shift, side=r.SIDE_ROOM-shift,
                    slide=(r.SLOT-r.NUT)/2-e, trap_exit=1.10-(2.2-2.+shift),
                    tip_rear=r.c.BACK-3.05-shift, tip_front=2.6-(r.RIM_SEAT+10.05)-shift,
                    rear_reach=2.95-(r.c.BACK-r.BACK_SEAT)-shift,
                    front_reach=9.95-(r.CORNER_SEAT-r.RIM_SEAT)-shift)
        # Loose corner nut against the closed gate can be off centre.
        angle = 45-degrees(acos((r.SLOT+shift)/(3.95*sqrt(2))))
        worst = hypot(r.CORNER_R-r.STOP_END-3.95/2+shift,(r.SLOT+shift-3.95)/2)
        print("Surface scenario mm",e,{k:round(v,3) for k,v in text.items()})
        print("Flat square rotation limit degrees, worst corner offset mm",angle,worst)
        assert angle<12 and text["trap_exit"]>.65 and text["tip_rear"]>.14
        # A protruding register is a separate fault. Do not rely on the
        # increase in bearing clearance if a screw has lost engagement.
        open_seam = text["register_standoff"]
        print("High register, gross rear reach and barrier mm",
              round(text["rear_reach"]-open_seam,3),round(text["trap_exit"]-open_seam,3))
        assert (text["chamber_stack"]>0)==(e<.1)
        assert text["trap_exit"]-open_seam>.49
    # Two radial fits on a long spacing, one slotted. Other pilot holes
    # remain a tighter constraint than those recesses if shrink differs.
    for length in (63.6,69.57,2*B):
        print("Span mm and differential for 0.1%, 0.2%",length,length*.001,length*.002)


def holding():
    poses = json.loads((HERE.parents[1]/"docs/objects/glide-r3-pull.json").read_text())["poses"]
    static = json.loads(subprocess.check_output(["node",HERE/"support.mjs","--r3"]))
    directions = [(0,-1,0),(0,-.8,.6),(1,0,0),(-1,0,0),(0,0,-1),(0,0,1)]
    for mu in (.25,.5,.75):
        for n in (1,3,5):
            pose = next(p for p in poses if len(p.get("pads",[]))==n)
            print("First",n+1,"contacts, skin",mu,"drag .2 and no leg",
                  [withdraw.solve("glide",pose,mu,d,preload=.4,weight_N=3) for d in (.2,None)])
        for k in ("glide edge","glide brace"):
            print(k,mu,[support.solve("glide",static[k],v,mu,weight_N=3) for v in directions])


if __name__=="__main__":
    shell,metal = r.case(),r.hardware()
    weight(shell,metal)
    seats(shell,metal)
    beam(shell["rim"])
    sensitivity()
    holding()
