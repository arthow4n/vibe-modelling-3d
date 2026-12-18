"""V5 released STEP in rear coordinates. Flex is prescribed, never a force test."""
from functools import cache
import cadquery as cq
from model.pixel_11_pro_xl_case import dock as d, check_supported as old, check_fit as fit
from model.pixel_11_pro_xl_case import captive as c, shell, grip

clear, catches = fit.clear, fit.catches


def pose(loop, angle):
    z = c.AXIS+d.LIFT
    return loop.rotate((0,0,z),(1,0,z),angle-90)


@cache
def parts():
    case, guard = old.solids("slide_case",1)
    receiver, frame, pin = old.solids("slide_ring",0)
    after = pin.translate((-40,0,d.Z)).cut(*(c.web(x).val().translate((0,0,d.LIFT)) for x in c.WEBS))
    rotor, loop = sorted(after.Solids(),key=lambda s:s.Center().z)
    assert rotor.isValid() and loop.isValid()
    return dict(case=case.rotate((0,0,0),(0,1,0),180),
                guard=guard.translate((0,shell.BAR_Y-106,-shell.GUARD_SEAT-shell.FOOT)),
                receiver=receiver.translate((34,0,-2.8)), frame=frame.translate((-40,0,d.Z)),
                carrier=rotor, upright=loop, hoop=pose(loop,0), phone=old.body("phone"))


def body(name):
    return parts()[name]


def registration():
    fit.seating(body)


def controls():
    fit.controls(body,old.ports.SKIN)
    for centre,size in (((-39,15,-7),(5,56,16)),((-25,82,-7),(14,7,16))):
        region = old.box(centre,size)
        old.same(body("case").intersect(region),old.body("case").intersect(region))
    for x in (-17.5,0,17.5):
        clear(body("case"),old.box((x,-82,-11),(9,6,7)))


def camera():
    fit.optics(body)
    for start,top in ((.6,5.2),(5.2,13.3)):
        cone = shell.capsule(2.2*(top-.6),start,top).val()
        for name in ("frame","receiver","carrier","hoop"):
            clear(cone,body(name).rotate((0,0,0),(0,0,1),180) if name == "hoop" else body(name))
    # Worst outward radial allowance, including a lateral translation of 0.30.
    for i in range(45):
        z = .6 + i*.02
        clear(shell.capsule(.30+2.2*(z+.02-.6),z,z+.02).val(),body("guard"))


def foundation():
    anchor,case = body("receiver"),body("case")
    clear(anchor,case)
    assert anchor.distance(body("phone")) > .59
    seat = max((f for f in anchor.Faces() if abs(f.Center().z+1.4)<.001),key=lambda f:f.Area())
    skin = max((f for f in case.Faces() if abs(f.Center().z+1.4)<.001),key=lambda f:f.Area())
    area = seat.intersect(skin).Area()
    assert area > 3200,area
    catches(anchor.translate((0,0,.2)),case)
    for sign in (-1,1):
        catches(anchor.rotate((0,0,0),(0,0,1),sign*1.5),case)
        for axis in ((1,0,0),(0,1,0)):
            tilted = anchor.rotate((0,0,-1.4),axis,sign*.5)
            catches(tilted,case)
            assert tilted.distance(body("phone")) > .25
    # Roll both empty slots inward by 0.85 locally during initial installation.
    expanded = case.cut(d.pair(d.slab(25.6,30.8,-20.4,22.7,-1.41,1)).val())
    for i in range(16):
        clear(anchor.translate((0,0,-i*.5)),expanded)
    return area


def rotation():
    rotor,loop,frame = body("carrier"),body("upright"),body("frame")
    # Crop above the new deck to prove the unchanged hinge and axle from STEP.
    from model.pixel_11_pro_xl_case import check_captive
    before,band = check_captive.released("captive_ring")
    region = old.box((0,0,10),(36,14,16))
    for a,b in ((before,rotor),(band,loop)):
        old.same(a.intersect(region), b.translate((0,0,-d.LIFT)).intersect(region))
    gauge = cq.Workplane("XZ",origin=(0,10,c.AXIS+d.LIFT+grip.ARM)).circle(11.9).extrude(20).val()
    for item in (loop,rotor):
        clear(gauge,item)
    for angle in range(0,181,5):
        moved = pose(loop,angle)
        assert moved.distance(rotor) > .30 and moved.BoundingBox().zmin > 5.9,angle
    for turn in range(0,360,30):
        spun = rotor.rotate((0,0,0),(0,0,1),turn)
        assert spun.distance(frame) > .35
        clear(spun,body("receiver"))
    for sign in (-1,1):
        catches(rotor.translate((0,0,.75*sign)),frame)
        # Witness material common to the tilted ridge and fixed throat.
        tilted = rotor.rotate((0,0,2.8),(1,0,2.8),sign*4)
        pad = old.box((.5,16.55,2.8+sign*1.15),(.4,.1,.1))
        for item in (frame,tilted):
            assert pad.cut(item).Volume() < 1e-6


@cache
def split():
    # Extract each flexible beam and pad up to its root.
    frame = body("frame")
    mask = d.slab(20,23.7,-14.8,11.95,0,6).union(d.slab(22,30,-14.8,-6.5,0,6))
    tools = [mask.val(),mask.mirror("YZ").val()]
    return frame.cut(*tools),[frame.intersect(tool) for tool in tools]


def press(sign,piece,angle):
    return piece.rotate((sign*22.6,12,0),(sign*22.6,12,1),-sign*angle)


def locks():
    frame,rail = body("frame"),body("receiver")
    for item in (frame,body("carrier")):
        clear(item,rail)
        clear(item,body("case"))
    # Axial pull, opposite insertion, side load, yaw and peel must meet stops.
    for delta in ((0,0,1.2),(0,1,0),(1,0,0),(-1,0,0)):
        catches(frame.translate(delta),rail)
    for sign in (-1,1):
        for axis,angle in (((0,0,1),4),((1,0,0),7),((0,1,0),4)):
            catches(frame.rotate((0,0,0),axis,sign*angle),rail)
    for latch in split()[1]:
        for x in (-.45,0,.45):
            catches(latch.translate((x,-1.6,0)),rail)


def outside():
    rail = body("receiver")
    rigid,arms = split()
    # Root rotation is a displacement proxy. Exclude the first 2 mm near
    # the bend from the local self-contact check. No material prediction.
    for sign,arm in zip((1,-1),arms):
        for i in range(9):
            moved = press(sign,arm,d.PRESS*i/8)
            clear(moved,rail)
            clear(moved.intersect(old.box((0,-5,3),(65,30,7))),rigid)
        # 4 mm access proxy from outside at initial press and gate entry.
        for y in (-10.5,-12.5):
            tip = cq.Workplane("YZ",origin=(sign*26.5,y,2.7)).circle(2).extrude(sign*10).val()
            clear(tip,rail)
            clear(tip,rigid)
    moving = [rigid]+[press(s,a,d.PRESS) for s,a in zip((1,-1),arms)]
    for part in moving:
        for travel in (0,.5,1,2,4,6,8,10,12,15,19,22,25,31,37,40,d.TRAVEL):
            clear(part.translate((0,-travel,0)),rail)
        # Once past both gates the released latches must also clear.
        assert part.BoundingBox().ymax-d.TRAVEL < -20
    for key in ("frame","carrier","upright"):
        shape = body(key)
        bounds = shape.BoundingBox()
        assert bounds.zmin > .39 and bounds.ymax < 25
        assert bounds.ymin-d.TRAVEL > -75
        if key != "frame":
            assert max(abs(bounds.xmin),abs(bounds.xmax)) < 18
        for z in (0,1,3,6,12):
            item = shape.translate((0,-d.TRAVEL,z))
            for stationary in (rail,body("case"),body("guard"),body("phone")):
                clear(item,stationary)
