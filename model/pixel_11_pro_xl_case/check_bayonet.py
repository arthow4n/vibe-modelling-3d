"""V9 screens in rear coordinates on the actual STEP plates."""
from functools import cache
from math import pi
import cadquery as cq
from model.pixel_11_pro_xl_case import (bayonet as b, check_supported as old,
    check_fit as fit, check_key, check_quarter as v8)

clear, catches, spin = fit.clear, fit.catches, check_key.move
AXLE = b.captive.AXIS+b.LIFT


def pose(loop, angle):
    return loop.rotate((0,0,AXLE),(1,0,AXLE),angle-90)


@cache
def parts():
    case, guard = old.solids("bayonet_case",1)
    trial, = old.solids("bayonet_trial",1)
    lock, joined, frame = old.solids("bayonet_ring",1)
    lock0, frame0 = old.solids("bayonet_pair",1)
    old.same(frame,frame0)
    old.same(lock,lock0)
    released = joined.translate((0,0,b.LOW)).cut(*(
        b.captive.web(x).val().translate((0,0,b.LIFT)) for x in b.WEB_X))
    carrier, loop = sorted(released.Solids(),key=lambda p:p.Center().z)
    return dict(case=check_key.back(case), trial=check_key.back(trial),
                guard=guard.translate((0,b.shell.BAR_Y-106,-b.shell.GUARD_SEAT-b.shell.FOOT)),
                phone=old.body("phone"), carrier=carrier, upright=loop, hoop=pose(loop,0),
                frame=frame.translate((0,0,b.LOW)), dial=lock.translate((0,0,b.LOW)))


def body(name):
    return parts()[name]


def turn(angle,z=0):
    return spin(body("dial"),angle-b.TURN/2,lift=z)


def registration():
    fit.seating(body)
    zone = old.box((0,0,-1.7),(54,54,6))
    old.same(body("case").intersect(zone),body("trial").intersect(zone))
    for name in ("frame","dial","carrier"):
        assert body(name).distance(body("phone")) > .59


def controls():
    fit.controls(body,b.port_support.SKIN)
    for centre,size in (((-39,15,-7),(5,56,16)),((0,82,-7),(74,7,16)),((0,-82,-7),(74,7,16))):
        zone = old.box(centre,size)
        old.same(body("case").intersect(zone),v8.body("case").intersect(zone))


def camera():
    old.same(body("guard"),v8.body("guard"))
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
    face = max(planes(case,0),key=lambda f:f.Area())
    disk = cq.Face.makeFromWires(cq.Wire.makeCircle(28,(0,0,0),(0,0,1)))
    assert .501 < face.intersect(disk).Area()/(pi*28**2) < .503
    clear(cq.Workplane("XY").circle(28).extrude(10).val(),body("guard"))


def bearing():
    plate = body("trial")
    feet = planes(turn(0,.50),-b.SEAT)
    assert len(feet)==4
    for foot in feet:
        area = sum(foot.intersect(f).Area() for f in planes(plate,-b.SEAT))
        assert 83.92 < area < 83.94, area
    for a in b.ANGLES:
        ledge = plate.intersect(b.wedge(16,25,a-14,a+14,-1.5,0).val())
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
        assert moved.distance(frame) > .30
        for angle in (0,38):
            assert moved.distance(turn(angle)) > 1.
    for sign in (-1,1):
        catches(spin(rotor,lift=sign*.7),frame)


def rotary():
    frame,plate = body("frame"),body("trial")
    for angle in range(0,39,2):
        clear(turn(angle),frame)
        clear(turn(angle),plate)
    for angle in (-3,41):
        catches(turn(angle),frame)
    for sign in (-1,1):
        catches(spin(frame,sign*3),plate)
        catches(turn(19,sign*.65),frame)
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
    clear(turn(0,.5),plate)
    clear(turn(1,.5),plate)
    for angle in (-2,2,5):
        catches(turn(angle,.45),plate)
    for angle in (*range(0,37,4),34):
        catches(turn(angle,.8),plate)
    clear(turn(37,.8),plate)


def release():
    plate = body("trial")
    for part in (body("frame"),turn(38),body("carrier"),body("upright")):
        for lift in (0,.2,.4,.8,1.2,1.6,2,2.6,3,5):
            clear(spin(part,lift=lift),plate)
        clear(part,body("case"))
        clear(part,body("guard"))
    for az in range(0,360,45):
        clear(turn(38,.9).translate((*b.quarter.polar(.2,az),0)),plate)
