"""V8 rigid checks on the four STEP layouts, rear view, mm."""
from functools import cache
import cadquery as cq
from model.pixel_11_pro_xl_case import (quarter as q, check_supported as old,
    check_fit as fit, check_key, check_indexed as v7)

clear, catches = fit.clear, fit.catches
pose, spin = v7.test.pose, check_key.move


def slide(item, travel, lift=0):
    return item.translate((0,-travel,lift))


@cache
def parts():
    case, guard = old.solids("quarter_case",1)
    trial, = old.solids("quarter_trial",1)
    joined, frame, lock = old.solids("quarter_ring",1)
    frame0, lock0 = old.solids("quarter_key",1)
    old.same(frame,frame0)
    old.same(lock,lock0)
    hub = q.hub
    released = joined.translate((0,0,q.LOW)).cut(*(
        hub.web(x).val().translate((0,0,hub.LIFT)) for x in hub.WEBS))
    carrier, loop = sorted(released.Solids(),key=lambda p:p.Center().z)
    for name, solid in (("carrier",carrier),("upright",loop)):
        old.same(solid,v7.test.body(name))
    return dict(case=check_key.back(case), trial=check_key.back(trial),
                guard=guard.translate((0,q.shell.BAR_Y-106,-q.shell.GUARD_SEAT-q.shell.FOOT)),
                phone=old.body("phone"), carrier=carrier, upright=loop, hoop=pose(loop,0),
                frame=frame.translate((0,0,q.LOW)), dial=lock.translate((0,0,q.LOW)))


def body(name):
    return parts()[name]


def turn(angle):
    return body("dial").rotate((q.X,q.Y,0),(q.X,q.Y,1),angle-q.PRINT)


def registration():
    fit.seating(body)
    zone = old.box((0,-1,-1.7),(66,76,6))
    old.same(body("case").intersect(zone),body("trial").intersect(zone))
    for name in ("frame","dial","carrier"):
        assert body(name).distance(body("phone")) > .79
    catches(slide(body("frame"),0,-.55),body("case"))


def controls():
    fit.controls(body,q.port_support.SKIN)
    for centre,size in (((-39,15,-7),(5,56,16)),((0,82,-7),(74,7,16)),((0,-82,-7),(74,7,16))):
        zone = old.box(centre,size)
        old.same(body("case").intersect(zone),v7.test.body("case").intersect(zone))


def camera():
    old.same(body("guard"),v7.test.body("guard"))
    fit.optics(body)
    for z0,z1 in ((.6,3.1),(3.1,10.2)):
        cone = q.shell.capsule(2.2*(z1-.6),z0,z1).val()
        for item in (body("frame"),turn(0),turn(90),body("carrier"),spin(body("hoop"),180)):
            clear(cone,item)


def marks():
    case = body("case")
    assert case.BoundingBox().zmax < .001
    clear(q.hub.disc(0,0,28,.001,10).val(),body("guard"))
    for x,y in ((-20,9),(20,9),(-20,-8),(20,-8)):
        assert case.isInside((x,y,-.1))


def rails():
    def faces(name,z):
        return [f for f in body(name).Faces() if f.geomType()=="PLANE" and abs(f.Center().z-z)<.0001]
    feet = faces("frame",-1.35)
    assert len(feet)==2
    for foot in feet:
        area = sum(slide(foot,0,.15).intersect(f).Area() for f in faces("case",-1.2))
        assert area>275,area
    # Each rail alone catches an outward displacement without the rotary lock.
    frame,plate = body("frame"),body("trial")
    for sign in (-1,1):
        half = old.box((sign*23,0,-.6),(15,21,1.2))
        catches(slide(frame,0,.4),plate.intersect(half))
    for az in range(0,360,45):
        x,y = q.polar(1,az)
        catches(frame.rotate((0,0,-1.35),(x,y,-1.35),3),plate)
        catches(frame.translate((.55*x,.55*y,.42)),plate)
    catches(slide(frame,-.65),plate)


def swivel():
    frame, rotor, loop = map(body,("frame","carrier","upright"))
    gauge = cq.Workplane("XZ",origin=(0,10,q.hub.captive.AXIS+q.hub.LIFT+q.hub.grip.ARM)).circle(11.9).extrude(20).val()
    clear(gauge,loop)
    clear(gauge,rotor)
    # Below the deck the turning parts run in separate circles. Above the
    # deck the hinge eyes sweep well inside the dial. Folded arms pass over it.
    assert body("dial").BoundingBox().zmax < 2.001
    # The arm heels can dip below the folded band near the axle. Only
    # points past radius 17.4 can sweep above the separate dial face.
    outer = (cq.Workplane("XY",origin=(0,0,2)).circle(40).circle(17.4)
             .extrude(1.49).val())
    centre = q.hub.disc(0,0,17.4,0,3).val()
    clear(body("dial"),centre)
    for a in range(0,181,5):
        moved = pose(loop,a)
        assert moved.distance(rotor) > .30
        assert moved.BoundingBox().zmin > 3.29, a
        clear(moved,outer)
    for a in range(0,360,30):
        moved = spin(rotor,a)
        assert moved.distance(frame) > .35
        for angle in (0,90):
            assert moved.distance(turn(angle)) > 1.
    for sign in (-1,1):
        catches(slide(rotor,0,sign*.7),frame)


def rotary():
    frame,plate = body("frame"),body("trial")
    for angle in range(0,91,5):
        dial = turn(angle)
        clear(dial,frame)
        clear(dial,plate)
    for angle in (-3,93):
        catches(turn(angle),frame)
    assert turn(45).distance(frame)>.29
    for sign in (-1,1):
        catches(slide(turn(45),0,sign*.65),frame)
    # Check the narrowest escape through the open side of the bearing.
    for a in (0,45,90):
        catches(turn(a).translate((*q.polar(2,19),0)),frame)


def lock():
    plate = body("trial")
    # With the dial absent the carrier slides freely. The lug alone blocks it.
    clear(slide(turn(0),q.TAKEUP),plate)
    catches(slide(turn(0),1),plate)
    # A partial turn can permit considerable travel before interception.
    clear(slide(turn(75),14),plate)
    for angle,travel in ((0,3),(15,3),(45,8),(75,21)):
        catches(slide(turn(angle),travel),plate)
    # Combined frame and dial side play toward the centre, loaded toward USB.
    for dx in (-.77,0,.77):
        for dz in (-.4,0,.4):
            catches(slide(turn(0),3,dz).translate((dx,0,0)),plate)


def release():
    plate = body("trial")
    for part in (body("frame"),turn(90)):
        for i in range(46):
            clear(slide(part,i/2),plate)
        for x in (-.20,.20):
            for d in (0,5,10,15,20,q.TRAVEL):
                clear(slide(part,d).translate((x,0,0)),plate)
    for part in (body("frame"),turn(90),body("carrier"),body("upright")):
        for lift in (0,.2,.8,1.5,2,2.6,4,10):
            moved = slide(part,q.TRAVEL,lift)
            clear(moved,body("case"))
            clear(moved,body("guard"))
            assert moved.distance(body("phone")) > .79
