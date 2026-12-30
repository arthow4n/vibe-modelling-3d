"""Glide R3 · checks beyond the sampled first-assembly paths.

Rigid millimetres, not print, preload, thread strength or service life.
The screen rim and the dummy are absent during the back retention tests.
"""
from itertools import combinations
from math import hypot, sqrt
from pathlib import Path

import cadquery as cq
import numpy as np

from cad_inspection.exchange import _match, _step
from model.pixel_grip.openings import openings
from model.pixel_three import assembly, casework as c, hoops, retention as r, steel
from model.pixel_three.fit import separate
from model.pixel_three.steel_fit import EPS, interference


def show(label, *nums):
    print(label, *(round(float(a),5) for a in nums), flush=True)


def blocked(a,b,threshold=EPS):
    v = interference(a,b)
    assert v>threshold,v
    return v


def part(corner,shape):
    return r.at_corner(c.xy(shape,r.CORNER_R,0),corner)


def profile(d0,d2,d1,phase):
    # 60 degree straight flanks and flat truncations. The helical coordinate
    # is axial travel minus pitch times rotation, in turns.
    t = abs((phase+.2)%.4-.2)
    return np.clip(d2/2+sqrt(3)*(.1-t),d0/2,d1/2)


def thread():
    # 6g and 6H comparison profiles. Use a range of helical phases through
    # one pitch and shift their relative phase by axial slip or a matched turn.
    x = np.arange(4000)*.0001
    tight = profile(1.567,1.740,2.0,x)
    loose = profile(1.679,1.830,2.148,x)
    def gap(advance,turn):
        return min(tight-profile(1.548,1.721,1.981,x+advance-.4*turn))
    spare = min(gap(n*.4,n) for n in np.linspace(-3.5,3.5,57))
    blocked_at = []
    for female,male in ((tight,(1.548,1.721,1.981)),(loose,(1.408,1.654,1.886))):
        def clash(slip):
            return max(profile(*male,x+slip)-female)
        assert clash(0)<0 and clash(.2)>.10
        blocked_at.append(next(n*.001 for n in range(201) if clash(n*.001)>0))
    assert spare>.009 and gap(.2,0)<0
    show("Thread screen mm, radial clearance on matched turn, first axial clash samples, loose half-pitch overlap",
         spare,*blocked_at,clash(.2))


def capture(shell, metal, local):
    before = assembly.case("glide")
    fixture = c.on_phone(r.SEAT,c.installed(c.frame(r.SEAT,trial=True)))
    tray,panel,rest = (shell[k] for k in ("tray","shield","rest"))
    swivel = steel.pose(local)
    hub = swivel["hub"]
    # Original back drive. These two stationary pieces leave through
    # the inside in both the intended soft shell and the rigid trial.
    for dz in (.02,.2,.4,1,1.5,2,3.4,6.2):
        for k in ("shield","rest"):
            for surround in (before["shell"],fixture):
                separate(c.shift(before[k],-dz),surround)
        # R3 panels are still serviceable when the short screws are undone.
        separate(c.shift(panel,-dz),tray)
        separate(c.shift(rest,-dz),tray)
    grip = steel.pose(local,fold=90,slide=0)
    for dz in (.25,2,4,8,12,22,32,45):
        for key in ("hub","axle","keeper","ring"):
            for surround in (tray,fixture):
                separate(c.shift(grip[key],-dz),surround)
    show("Original soft pads, nominal interference mm³",blocked(before["shell"],hub))
    print("Both old pieces clear in reverse. Removing the R3 shield also frees the entire upright swivel.")
    # No dummy, no rim and no friction credit. Defeat each stop in turn.
    show("Unbacked, move 0.30 in/out mm³, rest then hub",
         blocked(c.shift(rest,-.30),panel),blocked(c.shift(rest,.30),tray),
         blocked(c.shift(hub,-.30),panel),blocked(c.shift(hub,.30),tray))
    for k,obj in (("hub",hub),("rest",rest),("shield",panel)):
        d = .36
        if k=="hub":
            for dx,dy in ((.24,0),(-.24,0),(0,.24),(0,-.24)):
                separate(c.xy(obj,dx,dy),tray)
        show(k+" lateral +X -X +Y -Y, move 0.36 mm³",
             *(blocked(c.xy(obj,dx,dy),tray) for dx,dy in ((d,0),(-d,0),(0,d),(0,-d))))
    # The shield cannot leave through either direction while tied to its
    # nuts and bolts. Test all six pairs against a 0.20 displacement.
    pull = c.shift(panel,-.20)
    show("Shield moving into six fixed nuts, least obstruction mm³",
         min(blocked(pull,metal["nut_"+k]) for k in r.FASTENERS))
    show("Back screw heads moving into tray, least obstruction mm³",
         min(blocked(c.shift(metal["back_"+k],-.20),tray) for k in r.FASTENERS))
    show("Shield pushed the other way, inverted shield mm³",
         blocked(c.shift(panel,.2),tray),blocked(c.turn(panel,180),tray))
    for key in r.CORNERS:
        nut = metal["trap_"+key]
        # The +Z slot wall and the -Z bridge are both essential. Check the
        # slide path to the open well again with the closing tab removed.
        a,b = r.corner_axis(key)
        for travel in (.28,.4,1.,2.,3.,4.,5.45):
            separate(c.xy(nut,-a*travel,-b*travel),tray)
        entry = c.xy(nut,-a*5.45,-b*5.45)
        for dz in (.1,1.,2.,3.,6.):
            separate(c.shift(entry,-dz),tray)
        for free in (0,.4):
            high = c.shift(nut,free)
            separate(high,tray)
            separate(high,panel)
            blocked(c.xy(high,-a*.5,-b*.5),panel)
            blocked(c.xy(high,a*.5,b*.5),tray)
            blocked(c.xy(high,-b*.5,a*.5),tray)
            blocked(c.xy(high,b*.5,-a*.5),tray)
        blocked(c.shift(nut,.55),tray)
        blocked(c.shift(nut,-.15),tray)
        blocked(part(key,c.turn(r.nut(r.CORNER_SEAT),12)),tray)
    # A nut cannot turn flat in its channel, stand on edge inside it or
    # pass the 0.2 mm slit over the gate. Dimensions at all tolerances below.
    print("Corner nuts trapped at both heights and obstructed at 12 degrees. All four can leave without the gate.")


def eccentric(shell, dummy):
    """Unloaded limits. Try the smallest trial nuts and a displaced panel."""
    tray,panel,rim = [shell[k] for k in ("tray","shield","rim")]
    thin = c.block(-1.975,1.975,-1.975,1.975,.6,1.7).cut(c.disc(1.,.5,1.8))
    stops,lip = [],[]
    for k in r.CORNERS:
        x,y = r.corner_axis(k)
        # Shift the entire shield so this gate retreats 0.20. The
        # camera opening and the centre registers also have to fit.
        moved = c.xy(panel,-.20*x,-.20*y)
        separate(moved,tray)
        for dz in (0.,.50):
            high = c.shift(thin,dz)
            # Compare exactly the same slide with the gate present and absent.
            entry = part(k,c.xy(high,-.55,0))
            separate(entry,tray)
            stops.append(blocked(entry,moved))
            separate(part(k,c.turn(high,7)),tray)
            blocked(part(k,c.turn(high,10)),tray)
        # Push the dummy out to its available side room. Check the
        # screen lip still obstructs a straight exit at the far corner.
        offset = c.xy(dummy,.25*x,.25*y)
        for body in (tray,moved,rim):
            separate(offset,body)
        lip.append(blocked(c.shift(offset,-.6),rim))
    show("Retreated gate with 3.95 x 1.10 nut, least obstruction mm³",min(stops))
    show("Dummy shifted diagonally, least screen obstruction mm³",min(lip))


def rotation(shell, metal, local):
    # Entire running envelope, including simultaneous +0.16 lift and up
    # to 0.24 decentring. A generous full collar bounds the cutaway hub.
    seat = r.SEAT
    flange = c.disc(seat.flange+c.MOUTH,c.FILM,c.SHOULDER).edges(">Z").fillet(.23)
    bore = c.disc(seat.land+c.MOUTH,c.FILM,3.4)
    headroom = c.disc(35.,c.BACK,40.)
    surround = c.on_phone(seat,flange.union(bore).union(headroom))
    for k,obj in {**shell,**metal}.items():
        separate(surround,obj)
    # No coaxial threaded base, ratchet or turn-to-release path. Bound
    # every screw and nut against the generous outer running cylinder,
    # including the recessed hardware below the floor of that cylinder.
    run = c.on_phone(seat,c.disc(35,-12,40))
    for prefix in ("back", "nut", "front", "trap"):
        closest = min(run.val().distance(obj.val()) for k,obj in metal.items()
                      if k.startswith(prefix+"_"))
        show("Minimum running cylinder gap to "+prefix,closest)
        assert closest>2.
    # An otherwise identical screw inside the sweep must fail the test.
    blocked(c.xy(c.shift(r.screw(3),c.BACK),0,seat.y-30),surround)
    permitted = c.disc(seat.land,c.FILM,6.2)
    all_hub = permitted.union(c.flange(seat))
    for key in ("hub","keeper","axle"):
        assert local[key].val().cut(all_hub.val()).Volume()<EPS,key
    # Allow for simultaneous adverse float. The annular rim contact is
    # intentional. See the angle bounds and inequalities in glide_r3.md.
    flat = local["ring"]
    assert flat.val().cut(c.disc(33.6,0,8).val()).Volume()<EPS
    assert hypot(hoops.OUTER+steel.PLAY,2.4+hypot(8,3.06))<seat.land
    assert 33.6+hypot(8,3.06)-8+steel.PLAY+c.MOUTH < 35
    for side in (-steel.PLAY,steel.PLAY):
        outside = c.disc(34.6,c.BACK,40)
        envelope = permitted.union(outside)
        for fold in (0,5,10,hoops.limit(),18,30,50,70,90,110):
            for slide in ([hoops.travel(fold)] if fold<=hoops.limit() else [0,3.6]):
                loop = c.xy(hoops.fold(steel.BAND,flat,fold,slide),side,0)
                violation = loop.val().cut(envelope.val()).Volume()
                assert violation<EPS,(side,fold,slide,violation)
    print("Swivel surface envelope clears case. Checked both 0.25 mm hinge offsets.")


def service(shell,metal,dummy,local):
    tray,panel,rest,rim = [shell[k] for k in ("tray","shield","rest","rim")]
    moving = steel.pose(local,fold=90,slide=0)
    # Witness both lip action and available movement before skin contact.
    separate(c.shift(dummy,-.3),rim)
    show("Dummy translated towards rim .6 mm, obstruction mm³",blocked(c.shift(dummy,-.60),rim))
    for step in (.10,.30,.6,1.,2.,4.,8.,12.,16.,24.):
        # Rim first while dummy is in. Then reverse the dummy's insertion.
        separate(c.shift(rim,-step),dummy)
        for fixed in (tray,panel,rest):
            separate(c.shift(dummy,-step),fixed)
    for dx,dy in ((-.25,0),(.25,0),(0,-.25),(0,.25)):
        for p in (tray,panel,rim):
            separate(c.xy(dummy,dx,dy),p)
    openings(cq.Compound.makeCompound([c.shift(c.invert(x),c.reference.old.g.REAR).val()
                                       for x in shell.values()]))
    whole = cq.Compound.makeCompound([x.val() for x in shell.values()])
    # A rigid pad with the indicated radius seeking each side button.
    for radius in (5.,7.,8.):
        for push in (0.,.20):
            gaps = []
            for y in (28.95, .4,10.4):
                tool = cq.Solid.makeSphere(radius,(-38.75-radius+push,y,-3.8),angleDegrees1=-90)
                gaps.append(whole.distance(tool))
            show("Key approach, rigid radius, extra travel, least gap",radius,push,min(gaps))
            if radius<=7.:
                assert min(gaps)>0
            elif push:
                assert min(gaps)<EPS
    # Axial access for a PH1 precision tip and a broader shank. The bit
    # profile is a gauge. It does not infer recess depth or transmitted torque.
    rear = c.disc(2.2,5.12,12).union(c.disc(4,11.9,45))
    front = c.disc(2.1,-16,-9.72).union(c.disc(4,-35,-15.9))
    all_fixed = cq.Compound.makeCompound([v.val() for v in [*shell.values(),dummy,*moving.values()]])
    back_space = min(all_fixed.distance(c.xy(rear,x,y).val()) for x,y in r.FASTENERS.values())
    front_space = min(all_fixed.distance(part(k,front).val()) for k in r.CORNERS)
    show("Driver envelope gaps rear and front",back_space,front_space)
    assert min(back_space,front_space)>.14
    show("Wrong 4 rear into glass and 12 front into roof, mm³",
         blocked(c.xy(c.shift(r.screw(4),c.BACK),*r.FASTENERS["tr"]),dummy),
         blocked(part("tr",c.shift(c.invert(r.screw(12)),r.RIM_SEAT)),tray))
    # With all tips disengaged, every illustrated sideways sweep and
    # the empty tray's half turn fit inside mutually disjoint bounds.
    xhalf = r.X + r.CORNER_R/sqrt(2)
    yhalf = r.Y + r.CORNER_R/sqrt(2)
    assert 2-18 < r.FRONT and yhalf+17-r.HEAD > r.END
    assert r.SPLIT-17 < r.FRONT and 4-24 < r.FRONT
    assert hypot(r.SIDE,6.1)<91-r.SIDE and yhalf+17-r.HEAD>r.END
    assert xhalf+r.HEAD<r.SIDE
    for k in r.CORNERS:
        blocked(c.shift(metal["trap_"+k],-.20),tray)
        blocked(c.shift(metal["front_"+k],.2),rim)
    print("Rim, dummy and parked screw sweeps clear. Nut and head seats obstruct direct separation.")


def assembled(parts):
    # The print beds are compared with the sliced meshes in retention_paths.
    # Here match the fitted STEP assembly, with hardware and no dummy.
    path = Path(__file__).with_name("glide_r3_assembled.step")
    count,step = _step(path)
    assert count==len(parts)==28
    rows = []
    for part in parts.values():
        obj = part.val()
        b = obj.BoundingBox()
        rows.append([b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax,
                     *obj.Center().toTuple(),obj.Volume()])
    error,change = _match(path,step,np.array(rows),count,.001,.00001)
    print("Assembly STEP max bounds or centre error mm and volume fraction",error,change,flush=True)


def main():
    shell,metal,local = r.case(),r.hardware(),steel.swivel()
    dummy = assembly.phone()
    parts = {**shell,**metal,**steel.pose(local),"dummy":dummy}
    for obj in parts.values():
        assert obj.val().isValid() and len(obj.val().Solids())==1
    for first,second in combinations(parts.values(),2):
        separate(first,second)
    print("Closed, 29 fitted solids, 406 pairs clear.")
    assembled({k:v for k,v in parts.items() if k!="dummy"})
    thread()
    rotation(shell,metal,local)
    service(shell,metal,dummy,local)
    capture(shell,metal,local)
    eccentric(shell,dummy)


if __name__=="__main__":
    main()
