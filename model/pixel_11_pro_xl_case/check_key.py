"""Functional V6 and V7 checks on reimported plates. Lengths in mm."""
from functools import cache
from math import pi, sin, cos, radians
import cadquery as cq
from types import SimpleNamespace
from model.pixel_11_pro_xl_case import keyway as k, check_slide as v5, check_captive as v4
from model.pixel_11_pro_xl_case import check_fit as fit, check_supported as old

clear, catches = fit.clear, fit.catches
# Shell prints about Y by 180°, so +40° on the bed is clockwise from the rear.
ALIGN = -k.TURN


def move(part, angle=0, travel=0, lift=0):
    return part.rotate(*k.ZAXIS,angle).translate((0,-travel,lift))


def back(shape):
    return shape.rotate((0,0,0),(0,1,0),180)


def checks_for(k, stem, webs_x, web):
    """Share motion tests while keeping separate STEP bodies and caches."""
    assert k.TURN == -ALIGN and k.TRAVEL == 31

    def pose(loop, angle):
        z = k.captive.AXIS+k.LIFT
        return loop.rotate((0,0,z),(1,0,z),angle-90)

    @cache
    def parts():
        case, guard = old.solids(stem+"_case",1)
        trial, = old.solids(stem+"_trial",1)
        frame, joined = old.solids(stem+"_ring",2)
        webs = [web(x).val().translate((0,0,k.LIFT)) for x in webs_x]
        after = joined.translate((0,0,k.LOW)).cut(*webs)
        rotor, loop = sorted(after.Solids(),key=lambda item:item.Center().z)
        assert rotor.isValid() and loop.isValid()
        return dict(case=back(case),trial=back(trial),
                    guard=guard.translate((0,k.shell.BAR_Y-106,-k.shell.GUARD_SEAT-k.shell.FOOT)),
                    frame=frame.translate((0,0,k.LOW)),carrier=rotor,
                    upright=loop,hoop=pose(loop,0),phone=old.body("phone"))

    def body(name):
        return parts()[name]

    def registration():
        fit.seating(body)
        for part in ("frame","carrier"):
            assert body(part).distance(body("phone")) > .79
        # An inward push must meet the mouth before the rigid foot hits the phone.
        catches(move(body("frame"),lift=-.35),body("case"))

    def controls():
        fit.controls(body,k.ports.SKIN)
        for centre,size in (((-39,15,-7),(5,56,16)),((0,82,-7),(74,7,16)),((0,-82,-7),(74,7,16))):
            zone = old.box(centre,size)
            old.same(body("case").intersect(zone),v5.body("case").intersect(zone))

    def camera():
        old.same(body("guard"),v5.body("guard"))
        fit.optics(body)
        for z0,z1 in ((.6,3.3),(3.3,11.3)):
            cone = k.shell.capsule(2.2*(z1-.6),z0,z1).val()
            for name in ("frame","carrier","hoop"):
                clear(cone,move(body(name),180))

    def swivel():
        frame,rotor,loop = map(body,("frame","carrier","upright"))
        zone = old.box((0,0,10),(36,14,16))
        for a,b in zip(v4.released("captive_ring"),(rotor,loop)):
            old.same(a.intersect(zone),b.translate((0,0,-k.LIFT)).intersect(zone))
        gauge = cq.Workplane("XZ",origin=(0,10,k.captive.AXIS+k.LIFT+k.grip.ARM)).circle(11.9).extrude(20).val()
        for part in (loop,rotor):
            clear(gauge,part)
        for angle in range(0,181,5):
            moved = pose(loop,angle)
            assert moved.distance(rotor) > .30 and moved.BoundingBox().zmin > k.DECK+.7,angle
        for angle in range(0,360,30):
            assert move(rotor,angle).distance(frame) > .35,angle
        for sign in (-1,1):
            catches(move(rotor,lift=sign*.7),frame)

    @cache
    def relaxed():
        # Mask only the four intended detent volumes. Preserve all track walls.
        trial = body("trial")
        plain = back(k.cutout(k.dock.slab(-35,35,-56,24,0,3.4).edges("|Z").fillet(3),bumps=False).val())
        old.same(trial.cut(*(back(p.val()) for p in k.detents())),plain.cut(*(back(p.val()) for p in k.detents())))
        return plain

    def bearing():
        def flat(key,z):
            return [f for f in body(key).Faces() if f.geomType()=="PLANE" and abs(f.Center().z-z)<.0001]
        ears = flat("frame",-1.35)
        assert len(ears)==2
        for angle in (0,-10,-20,-30,ALIGN):
            for ear in ears:
                area = sum(move(ear,angle,lift=.15).intersect(face).Area() for face in flat("case",-1.2))
                assert area > (135 if angle==0 else 69),area

    def capture():
        frame,plate = body("frame"),body("trial")
        clear(frame,plate)
        clear(frame,body("case"))
        # Independently catch lifting at each end, with the angular detents absent.
        wall = relaxed()
        for angle in (0,10,20,30,35,40):
            lifted = move(frame,-angle,lift=.4)
            for sign in (-1,1):
                half = old.box((sign*17,0,-.6),(34,60,1.2))
                catches(lifted,wall.intersect(half))
        catches(move(frame,0,1),wall)
        for angle in (0,10,20,30,35,37):
            catches(move(frame,-angle,7),wall)
        for angle in (5,-45):
            catches(move(frame,angle),wall)
        for az in range(0,360,45):
            a = radians(az)
            tilted = frame.rotate((0,0,-1.35),(cos(a),sin(a),-1.35),3)
            catches(tilted,wall)
            catches(frame.translate((.65*cos(a),.65*sin(a),.42)),wall)

    def release():
        plate = body("trial")
        crop = old.box((0,-16,-1.7),(66,78,6))
        old.same(plate.intersect(crop),body("case").intersect(crop))
        wall,frame = relaxed(),body("frame")
        catches(move(frame,-16),plate)
        catches(move(frame,ALIGN,6),plate)
        clear(move(frame,ALIGN),plate)
        for angle in range(0,-41,-2):
            clear(move(frame,angle),wall)
        for travel in range(32):
            clear(move(frame,ALIGN,travel),wall)
        for part in (frame,body("carrier"),body("upright")):
            for lift in (0,.2,.8,1.5,2,2.6,4,10):
                item = move(part,ALIGN,k.TRAVEL,lift)
                clear(item,body("case"))
                clear(item,body("guard"))
                assert item.distance(body("phone")) > .79
        # Rotor below the deck is bounded by the journal, the hoop above it.
        assert body("carrier").intersect(old.box((0,0,-1.5),(42,42,3))).cut(
            k.disc(0,0,14.5,-4,1).val()).Volume() < 1e-6

    def marks():
        case = body("case")
        assert case.BoundingBox().zmax < .001
        face = max((f for f in case.Faces() if f.geomType()=="PLANE" and abs(f.Center().z)<.001),
                   key=lambda f:f.Area())
        areas = {}
        for r in (18,22,28,32):
            disc = cq.Face.makeFromWires(cq.Wire.makeCircle(r,(0,0,0),(0,0,1)))
            areas[r*2] = round(face.intersect(disc).Area()/(pi*r*r)*100,1)
        assert areas[56]>30
        # Three non-collinear support patches around the centre of a Ø56 puck.
        for x,y in ((0,24),(-23,-6),(22,-12)):
            assert case.isInside((x,y,-.1)),(x,y)
        clear(k.disc(0,0,28,.001,10).val(),body("guard"))
        return areas

    return SimpleNamespace(
        body=body, pose=pose, registration=registration, controls=controls,
        camera=camera, swivel=swivel, relaxed=relaxed, bearing=bearing,
        capture=capture, release=release, marks=marks, move=move, ALIGN=ALIGN)


v6 = checks_for(k, "key", k.captive.WEBS, k.captive.web)
body = v6.body
pose = v6.pose
registration = v6.registration
controls = v6.controls
camera = v6.camera
swivel = v6.swivel
relaxed = v6.relaxed
bearing = v6.bearing
capture = v6.capture
release = v6.release
marks = v6.marks
