"""Rigid pickup stop. Y points to the camera. Z=0 at the bearing underside."""
from math import cos, radians, sin, tan
import cadquery as cq

Y = -19.0
BACK = 3.40
SHEET = .36
LEDGE = 1.48
FLANGE = 1.40
DECK = 3.0
LAND = 24.50
RIM = 32.60
FIT = .24
POCKET = RIM + .35
FLOAT = BACK - LEDGE - FLANGE - SHEET
HINGE = -12.0
AXLE = 1.45
HEIGHT = 8.80
TOP = 1.25
ROOF = 10.40
CHANNEL = 1.71
INNER = 12.35
OUTER = 17.45
ARC = 17.6
WALL = 2.60
GAP = .50
PARK = 5.85
STOP = 76.0
UP = 73.0
FOOT = 12.0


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
    mid = HINGE + ARC
    return (cq.Workplane("XY", origin=(0, 0, z)).moveTo(-r, y)
            .lineTo(-r, mid).threePointArc((0, mid + r), (r, mid))
            .lineTo(r, y).close().extrude(t - z))


def ring():
    top = HEIGHT + TOP
    u = arch(OUTER, HINGE-1.10, top-WALL, top).cut(arch(INNER, HINGE-2, -1, top+1))
    u = u.edges("|Z").fillet(1.95)
    u = u.faces("<Z").edges().fillet(1.75).faces(">Z").edges().fillet(.48)
    # The upper flat and the two legs share the print bed.
    length = INNER + 1.95
    pin = (cq.Workplane("YZ", origin=(-length, HINGE, HEIGHT))
           .circle(AXLE).extrude(2*length))
    pin = pin.intersect(block(-20,20,HINGE-3,HINGE+3,HEIGHT-1.35,top))
    return u.union(pin)


def rotor():
    # A closed bearing. Feed the entire U from the phone side first.
    flange = disc(RIM, 0, FLANGE).edges("<Z").chamfer(.26).edges(">Z").fillet(.28)
    face = disc(LAND, FLANGE-.20, DECK).edges(">Z").fillet(.42)
    # Leave the middle of the pin exposed between its two supports.
    # This lowers the step a finger meets from the hinge side.
    tower = (block(6.6,12.0,HINGE-4.4,HINGE+3.8,DECK-.5,ROOF+1.6)
             .edges("|Z").fillet(1.5).edges(">Z").fillet(.95))
    outer = arch(OUTER+GAP, HINGE-2.0, -1, DECK+1).edges("|Z").fillet(1.3)
    island = arch(INNER-GAP, HINGE-3.0, -2, DECK+2)
    tunnel = block(-INNER-1, INNER+1, HINGE-CHANNEL,HINGE+CHANNEL,-1,ROOF)
    # Broad stops beside the bearing take the raised hoop at both heels.
    a = radians(STOP)
    def limit(z):
        return HINGE + ((z-HEIGHT)*cos(a)-TOP)/sin(a)
    h = HEIGHT+2.6
    rib = (cq.Workplane("YZ", origin=(9,0,0))
           .polyline([(HINGE-4.4,2),(HINGE-2,2),(HINGE-2,HEIGHT+.44),
                      (limit(HEIGHT+1.6),HEIGHT+1.6),(limit(h),h),(HINGE-4.4,h)])
           .close().extrude(8.15))
    rib = (rib.edges("|Z and <Y and >X").fillet(1.2)
           .edges("|X and >Z and <Y").fillet(.85)
           .edges("|X and >Z and >Y").fillet(.32))
    cheek = tower.union(rib)
    body = flange.union(face).union(cheek).union(cheek.mirror("YZ"))
    return body.cut(outer.cut(island)).cut(tunnel)


def shoe():
    # A single printed key closes the journal from the phone side.
    # Hard shoulders run underneath the legs, leaving a gap for the pad.
    plug = block(-16.40,16.40,HINGE-CHANNEL+.22,HINGE+CHANNEL-.22,0,HEIGHT-AXLE-.18)
    plug = plug.edges("|X and >Z").chamfer(.45)
    a = radians(PARK)
    def bed(y):
        return HEIGHT + y*tan(a) + (TOP-WALL)/cos(a)
    pad = (cq.Workplane("YZ", origin=(12.30,HINGE,0))
           .polyline([(-1.48,0),(FOOT,0),(FOOT,bed(FOOT)),
                      (2.4,bed(2.4)),(1.48,bed(2.4)-1.2),(-1.48,HEIGHT-AXLE-.18)])
           .close().extrude(5.10))
    pad = (pad.edges("|Z and >Y").fillet(1.65)
           .edges("|X and >Y and >Z").fillet(1.3))
    # Close the U-shaped assembly opening to shield the liner from grit
    # and keep the two feet together. Leave a shallow dip under the crown.
    toe = arch(OUTER+.18, HINGE+5, 0, 2.0).cut(
        arch(INNER-.18, HINGE+3, -1, 3))
    toe = toe.edges("|Z").fillet(.6).edges(">Z").fillet(.48)
    plug = plug.union(pad).union(pad.mirror("YZ")).union(toe)
    return plug.edges("<Z").chamfer(.16)


def ring_on_bed():
    return shift(ring().rotate((0,0,0),(0,1,0),180), HEIGHT+TOP)
