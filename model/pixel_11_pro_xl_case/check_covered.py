"""V10 screens in rear coordinates on the actual STEP plates."""
from functools import cache
from math import pi
import cadquery as cq
from model.pixel_11_pro_xl_case import (covered as c, bayonet as b, check_supported as old,
    check_fit as fit, check_key, check_bayonet as prior)

clear, catches, spin = fit.clear, fit.catches, check_key.move
AXLE = b.captive.AXIS+b.LIFT-.05


def pose(loop, angle):
    return loop.rotate((0,0,AXLE),(1,0,AXLE),angle-90)


@cache
def parts():
    case, guard = old.solids("covered_case",1)
    trial, = old.solids("covered_trial",1)
    lock, supported, joined = old.solids("covered_ring",2)
    lock0, frame0 = old.solids("covered_pair",2)
    old.same(supported,frame0)
    old.same(lock,lock0)
    shoes = [p.val() for p in c.shoes()]
    frame = supported.cut(*shoes)
    old.same(frame,c.frame(supported=False).val())
    released = joined.translate((0,0,c.LOW)).cut(*(
        b.captive.web(x).val().translate((0,0,b.LIFT-.05)) for x in b.WEB_X))
    carrier, loop = sorted(released.Solids(),key=lambda p:p.Center().z)
    old.same(loop.translate((0,0,.05)),prior.body("upright"))
    old.same(carrier.translate((0,0,.05)),prior.body("carrier"))
    return dict(shoes=shoes,case=check_key.back(case), trial=check_key.back(trial),
                guard=guard.translate((0,b.shell.BAR_Y-106,-b.shell.GUARD_SEAT-b.shell.FOOT)),
                phone=old.body("phone"), carrier=carrier, upright=loop, hoop=pose(loop,0),
                frame=frame.translate((0,0,c.LOW+.05)), dial=lock.translate((0,0,c.LOW)))


def body(name):
    return parts()[name]


def turn(angle,z=0):
    return spin(body("dial"),angle-b.TURN/2,lift=z)


def registration():
    fit.seating(body)
    zone = old.box((0,0,-1.7),(65,65,6))
    old.same(body("case").intersect(zone),body("trial").intersect(zone))
    for name in ("frame","dial","carrier"):
        assert body(name).distance(body("phone")) > .54


def controls():
    fit.controls(body,b.port_support.SKIN)
    for centre,size in (((-39,15,-7),(5,56,16)),((0,82,-7),(74,7,16)),((0,-82,-7),(74,7,16))):
        zone = old.box(centre,size)
        old.same(body("case").intersect(zone),prior.body("case").intersect(zone))


def camera():
    old.same(body("guard"),prior.body("guard"))
    fit.optics(body)
    for z0,z1 in ((.6,3.1),(3.1,10.2)):
        cone = b.shell.capsule(2.2*(z1-.6),z0,z1).val()
        for item in (body("frame"),turn(0),turn(38),body("carrier"),spin(body("hoop"),180)):
            clear(cone,item)


def planes(item,z):
    return [f for f in item.Faces() if f.geomType()=="PLANE" and abs(f.Center().z-z)<.0001]


def flat():
    case = body("case")
    assert case.BoundingBox().zmax < .001
    faces = planes(case,0)
    disk = cq.Face.makeFromWires(cq.Wire.makeCircle(28,(0,0,0),(0,0,1)))
    assert .427 < sum(f.intersect(disk).Area() for f in faces)/(pi*28**2) < .429
    clear(cq.Workplane("XY").circle(28).extrude(10).val(),body("guard"))


def bearing():
    plate = body("trial")
    feet = planes(turn(0,c.DRAW),-c.SEAT)
    assert len(feet)==4
    for foot in feet:
        area = sum(foot.intersect(f).Area() for f in planes(plate,-c.SEAT))
        assert 120.82 < area < 120.84, area
    for a in b.ANGLES:
        ledge = plate.intersect(b.wedge(16,27,a-15,a+15,-1.5,0).val())
        catches(turn(0,.8),ledge)
    for az in range(0,360,45):
        x,y = b.quarter.polar(1,az)
        catches(turn(0).rotate((0,0,-1.6),(x,y,-1.6),3),plate)
        catches(turn(0).translate((.2*x,.2*y,.75)),plate)


def swivel():
    frame, rotor, loop = map(body,("frame","carrier","upright"))
    gauge = cq.Workplane("XZ",origin=(0,10,AXLE+b.grip.ARM)).circle(11.9).extrude(20).val()
    clear(gauge,loop)
    clear(gauge,rotor)
    assert max(frame.BoundingBox().zmax,turn(0).BoundingBox().zmax)<2.201
    for a in range(0,181,5):
        moved = pose(loop,a)
        assert moved.distance(rotor) > .30, (a,moved.distance(rotor))
        assert moved.BoundingBox().zmin > 2.21, (a,moved.BoundingBox().zmin)
    for a in range(0,360,30):
        moved = spin(rotor,a)
        # The floating rotor can sit 0.05 below the hub at inward
        # travel. Compare the centred pose on the V9 bearing datum too.
        centred = spin(moved,lift=.05)
        assert centred.distance(frame) > .32
        assert .289 < moved.distance(frame) < .291
        assert centred.distance(turn(0,c.DRAW)) > 1.
        for angle in (0,38):
            assert moved.distance(turn(angle)) > 1.
    for sign in (-1,1):
        catches(spin(rotor,lift=sign*.7),frame)


def rotary():
    frame,plate = body("frame"),body("trial")
    for angle in range(0,39,2):
        clear(turn(angle),frame)
        clear(turn(angle),plate)
        clear(turn(angle,.05),plate)
        clear(turn(angle,.05),frame)
    for angle in (-3,41):
        catches(turn(angle),frame)
    for sign in (-1,1):
        catches(spin(frame,sign*3),plate)
        catches(turn(19,.05+sign*.65),frame)
    clear(turn(19),plate)  # no positive stop at an unloaded mid-turn
    for angle in (0,19,38):
        # Test a finite box deep inside the trailing flank. A whole-solid
        # common can disappear at exact symmetry on the conical surfaces.
        for sign in (-1,1):
            direction = 71+angle+(180 if sign<0 else 0)
            displaced = turn(angle).translate((*b.quarter.polar(2,direction),0))
            # Probe beside the slot when the trailing edge contains the cutout.
            witness = direction+180+(37 if sign<0 else 0)
            block = old.box((*b.quarter.polar(11.3,witness),-1.2),(.24,.24,.24))
            for part in (displaced,frame):
                assert block.cut(part).Volume()<1e-6


def lock():
    plate = body("trial")
    clear(turn(0,c.DRAW),plate)
    clear(turn(1,c.DRAW),plate)
    clear(turn(0,.05),plate)
    clear(turn(0,c.DRAW),body("frame"))
    for angle in (-2,2,5):
        catches(turn(angle,.45),plate)
    for angle in (*range(0,37,4),34):
        catches(turn(angle,.8),plate)
    clear(turn(37,.8),plate)


def release():
    plate = body("trial")
    # Allow only the lip's designed 0.07 inward displacement. All
    # solid backing, shelf and key geometry remains in the sweep.
    allowance = c.annulus(29.15,29.23,-.42,.43).val()
    trimmed = plate.cut(allowance)
    shell = body("case").cut(allowance)
    for part in (body("frame"),turn(38),body("carrier"),body("upright")):
        for lift in (0,.2,.4,.8,1.,1.1,1.2,1.6,2,2.6,3,5):
            clear(spin(part,lift=lift),trimmed)
        clear(part,shell)
        clear(part,body("guard"))
    for az in range(0,360,45):
        clear(turn(38,.9).translate((*b.quarter.polar(.2,az),0)),plate)


def flange():
    plate,frame = body("trial"),body("frame")
    # The entire designed intrusion is a continuous annular band.
    lip = c.lathe([(29.15,0),(29.22,0),(29.22,-.34),(29.15,-.41)]).val()
    old.same(frame.intersect(plate),lip)
    # The outer journal can lift the cover beyond the seated lugs.
    # Even at that limit there is still radial contact at the crest.
    raised = spin(frame,lift=c.DRAW+.42-.05)
    old.same(raised.intersect(plate),c.lathe([(29.15,0),(29.22,0),
                                            (29.22,-.15),(29.15,-.08)]).val())
    for pad in body("shoes"):
        for travel in (0,.25,1,3):
            moved = spin(pad,lift=-travel)
            for part in (frame.translate((0,0,2.8)),body("dial").translate((0,0,-c.LOW))):
                clear(moved,part)
