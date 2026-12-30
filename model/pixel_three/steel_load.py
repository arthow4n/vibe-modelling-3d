"""Glide R2 hand calculations in N, mm and MPa. No safety rating.

Pull along an upright hoop with a free pivot. Then deliberately bias the
load, relocate the supports and test a jam. See notes/glide_r2.md for
material sources, assumptions, directions and cases these beams miss.
"""
from math import hypot, pi, sqrt

import cadquery as cq

from model.pixel_three import assembly, casework as c, hoops, steel as s

D = 1.99                     # minimum measured diameter for this study
E, PROOF = 193000., 205.      # conditional reference steel properties
CHEEK = hoops.OUTER+s.PLAY
ARM = (hoops.INNER+hoops.OUTER)/2
CROWN = s.Y-s.BAND.length+2.4
STATION = 18.5


def cut(body, axis, at):
    normal = cq.Vector(*(int(i == axis) for i in range(3)))
    plane = cq.Face.makePlane(100, 100, normal*at, normal)
    return body.val().intersect(plane).Faces()


def modulus(face, about, extreme):
    # Centroidal second moment and furthest fibre in the loaded direction.
    box = face.BoundingBox()
    axis = "xyz"[extreme]
    a, b = [getattr(box, axis+k) for k in ("min", "max")]
    centre = face.Center().toTuple()[extreme]
    inertia = cq.Shape.matrixOfInertia(face)[about][about]
    return inertia/max(centre-a,b-centre)


def show(label, *values):
    print(label, *(round(x,4) for x in values))


def weight(parts):
    full = {**assembly.case("glide"),**parts}
    volumes = {k:o.val().Volume()/1000 for k,o in full.items()}
    metal = volumes.pop("axle")
    # Conservative mass allowance per cm³ for both plastics, ignoring voids.
    grams = 226+sum(volumes.values())*1.30 + metal*8.
    show("Polymer cm³, pin cm³, estimated total g, dummy N",
         sum(volumes.values()),metal,grams,.300*9.81)
    assert grams<300


def bending(force, span, arm, diameter, young):
    # Symmetric pair F/2 at offset a. a=L/2 reduces to one central F.
    assert 0<arm<=span/2
    moment = force*arm/2
    inertia = pi*diameter**4/64
    stress = moment*diameter/(2*inertia)
    sag = force*arm*(3*span**2-4*arm**2)/(48*young*inertia)
    return stress,sag


def capture():
    # Allow clearance growth independent of the stops. The straight pin
    # spans both x stations until one end could leave a cheek. Bound its
    # tilt prior to such an escape using just those two stations.
    x = 17.50
    for extra in (0., .10):
        r = s.RADIUS if not extra else D/2
        q = s.SLOT-r+extra
        yaw = (s.BAND.slide+2*q)/(2*x)
        pitch = 2*q/(2*x)
        k = hypot(1,yaw,pitch)
        length = s.LENGTH-(.05 if extra else 0)
        end = max(-s.LEFT,s.RIGHT+s.KEY_GAP)+extra
        # The end centre, even tilted, still lands on the flat stop.
        reach = s.BAND.slide/2+q+(end-x)*yaw
        assert reach<3.22 and q+(end-x)*pitch < min(s.Z-s.FOOT,s.SHOULDER-s.Z)
        chamfer = .35 if extra else 0
        edge = (length-chamfer)/k-end-r*hypot(yaw,pitch)/k
        assert edge>x and CHEEK+extra<x
        show("Tilt screen, added wear/error, end-centre reach, full engagement",
             extra,reach,edge-CHEEK-extra)
    show("Float nominal, .10 both stops + loose keeper + .05 length, .15 each",
         s.RIGHT-s.LEFT-s.LENGTH, .50-2*.10-s.KEY_GAP-.05, .50-2*.15-s.KEY_GAP-.05)


def head_seats(hub, key):
    """Measure both pocket floors. Compare taller, less spread heads at fixed volume."""
    floors = [f for f in hub.val().Faces() if f.BoundingBox().zlen<1e-6
              and abs(f.BoundingBox().zmin-s.COUNTER)<1e-6]
    assert len(floors)==2
    seat = sum(f.intersect(key.val()).Area() for f in floors)
    outer = s.HEAD_R+s.KEY_GAP
    # Each post hole has a squared half facing the other post. A small
    # corner of that opening remains visible even under the ideal head.
    corners = 2*pi*(outer**2-s.HEAD_R**2)-sum(f.Area() for f in floors)+seat
    show("Uncovered corner area per head, radial tip gap",corners/2,outer-2.45/2)
    assert 0<corners<.03
    for height in (s.HEAD_H,.65,.75):
        radius = s.HEAD_R*sqrt(s.HEAD_H/height)
        area = 0.
        for face in floors:
            box = face.BoundingBox()
            origin = (s.STUD_X,(box.ymin+box.ymax)/2,s.COUNTER-.5)
            area += face.intersect(cq.Solid.makeCylinder(radius,1,origin)).Area()
        if height==s.HEAD_H:
            assert abs(area-seat)<1e-6
        show("Head height, diameter, total seat mm², 4.5 N average MPa",
             height,2*radius,area,4.5/area)
    return seat


def checks(parts):
    ring, hub, key = [parts[k] for k in ("ring","hub","keeper")]
    crown = min(cut(ring,0,0),key=lambda f:f.Center().y)
    leg = max(cut(ring,1,-19.5),key=lambda f:f.Center().x)
    root = max(cut(ring,1,-8),key=lambda f:f.Center().x)
    throat = min(cut(ring,1,s.Y),key=lambda f:f.Center().z)
    roof = hub.intersect(c.block(17,s.RIGHT-s.KEY_GAP,-4,4,s.Z,7))
    roof, = cut(roof,1,s.MID)
    zroof = modulus(roof,0,2)
    zcrown = modulus(crown,2,1)
    zroot = modulus(root,0,2)
    flat = s.SLOT*2+s.BAND.slide
    # Gate: compare the narrow taper with the section at the centre.
    # Treat a 12.8 mm span as simply supported through the post centres.
    key_z = min(modulus(cut(key,1,at)[0],2,0)
                for at in (-4,-3.9,-3.8,s.Y,s.MID,s.Y+s.BAND.slide,2.6))
    seat = head_seats(hub,key)
    show("Actual areas (leg, root, crown, thin skin), two formed seats",
         leg.Area(),root.Area(),crown.Area(),throat.Area(),seat)
    show("Section moduli (crown, root, roof, keeper)",zcrown,zroot,zroof,key_z)
    assert 2<seat<5 and zroof>1 and throat.BoundingBox().zlen>.50
    skin = throat.BoundingBox().zlen
    blind = sqrt(c.TRACK.land**2-(s.Y-s.SLOT)**2)+s.LEFT
    show("Remaining skin, lower bound on blind wall along X",skin,blind)
    assert blind>1 and skin<.52
    # Local strip, from one reaction to the inside of the frame mouth.
    # The real flange spreads load around a ring. Shell flex is unknown.
    reach = c.TRACK.land+c.MOUTH-STATION
    strip = flat*c.RIM**2/6

    for f in (3,9,12):
        print(f"\n{f} N")
        a = STATION-ARM
        normal = bending(f,2*STATION,a,D,E)
        remote = bending(f,40,20-hoops.INNER,D,E)
        centre = bending(f,40,20,D,E)
        one = f*(20-hoops.INNER)*(20+hoops.INNER)/40
        show("Pin stress, sag. Equal, wider, central",*normal,*remote,*centre)
        show("One-arm stress, average double/single shear, central proof ratio",
             32*one/(pi*D**3),2*f/(pi*D**2),4*f/(pi*D**2),PROOF/centre[0])
        show("Same nominal loads on 1.75 PETG, stress and linear deflection",
             *bending(f,2*STATION,a,1.75,1700))
        show("Crown in plane, leg direct, roof equal/one, narrow 1 mm bearing",
             f*(2*ARM)/4/zcrown,f/(2*leg.Area()),f*flat/8/zroof,f*flat/4/zroof,f/D)
        show("One thin ligament per heel, local flange equal/one",
             f/(2*(hoops.OUTER-hoops.INNER)*skin),f*reach/(2*strip),f*reach/strip)
        # One arm clamped across the fold, rather than a free hinge.
        show("Jam moment at pivot, blocked single root bending, side couple N",
             f*(s.Y-CROWN), f*(-8-CROWN)/zroot, f*(s.Y-CROWN)/(2*CHEEK))
        axial = .5*f
        show("Axial scenario N, keeper bending, one post direct, seat pressure",
             axial,axial*2*s.PITCH/4/key_z,axial/(pi*s.STUD_R**2),axial/seat)
        show("Axial pressure full / half face, blind plug average shear",
             4*axial/(pi*D**2),8*axial/(pi*D**2),axial/(pi*D*blind))
    show("Equal-load stiffness ratio", E*D**4/(1700*1.75**4))


if __name__=="__main__":
    parts = s.swivel()
    weight(parts)
    capture()
    checks(parts)
