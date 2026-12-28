"""Inside-loaded D ring and swivel. All lengths in mm.

Z=0 is the inner bearing face of the rotor, against the soft back sheet.
The hinge runs along X. In the zero azimuth the crown points up the phone.
Only the fold angle is about X. The complete insert turns about local Z.
"""

from math import cos, radians, sin

import cadquery as cq

# TPU case and its rotating insert
Y = -16.0
BACK = 4.0
SHEET = 0.36
LEDGE = 1.80
FLANGE = 1.60
DECK = 3.60
LAND = 25.35
RIM = 34.25
FIT = 0.24
POCKET = RIM + 0.35
FLOAT = BACK - LEDGE - FLANGE - SHEET
# The axle sits below the contact plane, inside the thickness of the case.
HINGE = -12.0
AXLE = 1.20
HEIGHT = 1.30
ROOF = 2.60
CHANNEL = 1.46
INNER = 12.35
OUTER = 17.55
ARC = 17.6
WALL = 2.20
EDGE = 0.86
GAP = 0.50
# The bowed spring crosses both arms. The centre key faces outwards.
SPRING_Y = HINGE + 6.80
SPRING_W = 3.40
SPRING_T = 1.20
KEY = 3.70
ARM = 10.60
RISE = 3.32
RELIEF = 1.15
PARK = 32.0
UP = 74.0
FLAT = 1.6
STOP = 77.0


def shift(part, z):
    return part.translate((0, 0, z))


def turn(part, azimuth):
    return part.rotate((0, 0, 0), (0, 0, 1), azimuth)


def roll(part, angle):
    return part.rotate((0, HINGE, HEIGHT), (1, HINGE, HEIGHT), angle)


def disc(radius, z, t):
    return cq.Workplane("XY", origin=(0, 0, z)).circle(radius).extrude(t - z)


def block(x0, x1, y0, y1, z, t):
    return (cq.Workplane("XY", origin=(x0, y0, z))
            .box(x1 - x0, y1 - y0, t - z, centered=False))


def arch(r, y, z, t):
    """Rounded top of the U, straight legs down to y."""
    mid = HINGE + ARC
    return (cq.Workplane("XY", origin=(0, 0, z)).moveTo(-r, y)
            .lineTo(-r, mid).threePointArc((0, mid + r), (r, mid))
            .lineTo(r, y).close().extrude(t - z))


def ring():
    # The upper face is flat to print. The lower face of each leg rises
    # locally over the spring. There is no cut across the tensile section.
    top = HEIGHT + 1.05
    base = top - WALL
    # One extra 0.60 at the crown spreads the finger load and rounds the
    # entry. The underside follows a slight incline when pressed flat.
    u = arch(OUTER, HINGE - 0.85, base-.7, top).cut(arch(INNER, HINGE - 2, base-1, top+1))
    # Keep these corner radii larger than the edge round. Tighter plan
    # corners collapsed mesh triangles at the tips of the rolling fillet.
    u = u.edges("|Z").fillet(1.05)
    ramp = (cq.Workplane("YZ", origin=(-25,HINGE,0))
            .polyline([(-3,-2),(39,-2),(39,base-.68),(-3,base+.05)])
            .close().extrude(50))
    u = u.cut(ramp).faces(">Z or <Z").edges().fillet(EDGE)
    # Continuous cross shaft. Two flats give a real first layer on the bed
    # and keep the opposite side off the backing at zero fold.
    length = INNER + 1.4
    pin = (cq.Workplane("YZ", origin=(-length, HINGE, HEIGHT))
           .circle(AXLE).extrude(2*length))
    pin = pin.intersect(block(-20,20,HINGE-3,HINGE+3,HEIGHT-1.10,top))
    # The outer rail stays full thickness alongside the blade recess.
    y0 = SPRING_Y - SPRING_W / 2 - 1
    y1 = SPRING_Y + SPRING_W / 2 + 1
    cut = (cq.Workplane("YZ", origin=(-15.9, 0, 0))
           .polyline([(y0-4,-2),(y0-4,base-.35),(y0,RELIEF),
                      (y1,RELIEF),(y1+5,base-.55),(y1+5,-2)])
           .close().extrude(31.8).edges("|X")
           .filter(lambda e: e.Center().z > RELIEF-.01).fillet(1.7)
           .edges("|Y").filter(lambda e: e.Center().z>1).fillet(.48))
    return u.cut(cut).union(pin)


def rotor():
    # Flange on the bed. The closed ring enters from the phone side of this
    # U, before the backing goes in. Only the short shaft and spring slots
    # roof over. The centre of the U also starts on the bed.
    flange = disc(RIM, 0, FLANGE).edges("<Z").chamfer(.26).edges(">Z").fillet(.32)
    face = disc(LAND, FLANGE - .2, DECK).edges(">Z").fillet(.42)
    # Slope the back of each slot. A press on a near-upright loop should
    # drive it toward its recess, without going over centre.
    outer = arch(OUTER + GAP, HINGE - 1.65, -1, DECK + 1)
    outer = outer.edges("|Z").fillet(.62)
    # Match the face of the leg along the last millimetre to spread
    # the stop pressure away from the sharp top corner. A 45°
    # transition below that face can be printed from the bearing side.
    def limit(z):
        return ((z - HEIGHT)*cos(radians(STOP)) - 1.05) / sin(radians(STOP))

    z = ROOF
    u = limit(z)
    stop = (cq.Workplane("YZ", origin=(-20, HINGE, 0))
            .polyline([(-3, z-3-u), (u, z), (limit(5), 5), (-3, 5)])
            .close().extrude(40))
    outer = outer.cut(stop)
    island = arch(INNER - GAP, HINGE - 3.0, -2, DECK + 2)
    rotor = flange.union(face).cut(outer.cut(island))
    # Inside face is open. Print across the 2.92 mm chord last.
    tunnel = block(-INNER-1, INNER+1, HINGE-CHANNEL, HINGE+CHANNEL, -1, ROOF)
    # The TPU spring has a broad foot under the bridge and a central
    # tooth in this seat.
    half = SPRING_W / 2 + .20
    slot = (cq.Workplane("XZ", origin=(0, SPRING_Y + half, 0))
            .polyline([(-15,-1),(-15,DECK+1),(-8.6,DECK+1),(-8.6,2.5),
                       (-4.2,1.4),(-KEY-.22,1.4),(-KEY-.22,2.3),
                       (KEY+.22,2.3),(KEY+.22,1.4),(4.2,1.4),
                       (8.6,2.5),(8.6,DECK+1),(15,DECK+1),(15,-1)])
            .close().extrude(2*half))
    return rotor.cut(tunnel).cut(slot)


def spring(rise=RISE):
    """Two cantilevers, tangent to the sheet at the key.

    Start curved so a tip load can flatten each leaf without an elbow
    trapped under the ring. Cubic z = rise * t²(3-t)/2. For fit studies
    only, add the second order change in projected length on flattening.
    """
    dx = ARM + .6 * (RISE**2 - rise**2) / ARM
    r = KEY + dx
    t = SPRING_T
    bow = (cq.Workplane("XZ", origin=(0, SPRING_Y+SPRING_W/2, 0))
           .moveTo(-r, rise)
           .bezier([(-r+dx/3, rise/2), (-KEY-dx/3, 0), (-KEY, 0)], includeCurrent=True)
           .lineTo(KEY, 0)
           .bezier([(KEY+dx/3, 0), (r-dx/3, rise/2), (r, rise)], includeCurrent=True)
           .lineTo(r, rise+t)
           .bezier([(r-dx/3, rise/2+t), (KEY+dx/3, t), (KEY, t)], includeCurrent=True)
           .lineTo(KEY, 2.08).lineTo(-KEY, 2.08).lineTo(-KEY, t)
           .bezier([(-KEY-dx/3, t), (-r+dx/3, rise/2+t), (-r, rise+t)], includeCurrent=True)
           .close().extrude(SPRING_W))
    return (bow.edges("|Y").filter(lambda e: abs(e.Center().x)>10).fillet(.37)
            .edges("|Y").filter(lambda e: abs(e.Center().z-t)<.01 and abs(e.Center().x)<4).fillet(.30)
            .edges("|Y").filter(lambda e: e.Center().z>2.07 and abs(e.Center().x)<4).fillet(.22))


def ring_on_bed():
    return shift(ring().rotate((0,0,0),(0,1,0),180), HEIGHT + 1.05)


def bow_on_bed():
    return (spring().translate((0,-SPRING_Y+SPRING_W/2,0))
            .rotate((0,0,0),(1,0,0),90))
