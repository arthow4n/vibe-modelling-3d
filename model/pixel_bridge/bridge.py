"""Bridge · Pixel 11 Pro XL. Coordinates in mm from back glass, camera +Y.

Two flat rigid plates. The inner one closes the joint and seats the flange.
The outer one carries both the swivel lip and the flat accessory lands.
The same TPU perimeter as Arc grips both plates and the phone.
"""
from math import asin, atan2, degrees, hypot, sqrt

import cadquery as cq

from model.pixel_arc.arc import (BACK, COVER, THRUST, FOOT, FREE, TOP, WINDOW, SQUEEZE,
                                  EDGE_PRESS, phone, shell, camera, cylinder, dummy, invert,
                                  move, rounded, sleeve)
from model.pixel_pocket.pivot import block, disc, turn

Y, OFFSET = -36., 6.45
AXIS, HEIGHT = Y+OFFSET, 2.60
RACE, BEAD, BODY = 25.30, 29.30, 2.50
RUNNING, REGISTER = .18, .24
RADIUS, CAP, END = 1.80, 1.60, 21.60
DEPTH = 2.40
# The two rest edges are in the plane of the underside when folded.
PARK, REST = 19.90, 3.10
PITCH = degrees(asin((DEPTH-CAP)/hypot(PARK, REST-HEIGHT))+atan2(REST-HEIGHT, PARK))
SIDE, SLOT, TIP = .20, .22, .32
CROWN, LAND = 6.50, 7.60
OUTER, BAND, LENGTH, BEND = 17., 4.40, 28.80, 12.40
INSERT = 60.5
COLORS = dict(ring='#e7a14d', rotor='#206366', plate='#8dbdb4',
              shield='#efeee4', sleeve='#384956', dummy='#858786')


def lift(shape, degrees):
    return shape.rotate((0, AXIS, HEIGHT), (1, AXIS, HEIGHT), -degrees)


def revolve(shape, degrees):
    return shape.rotate((0, Y, 0), (0, Y, 1), degrees)


def wheel(radius, z, t):
    return move(disc(radius, z, t), y=Y)


def loop():
    """Flat bed through arms and integral ends. The outer round leads a pad in."""
    def end(width, length, radius, lo, hi):
        return (block(-width, width, -length, 0, lo, hi)
                .edges('|Z and <Y').fillet(radius))

    arc = end(OUTER, LENGTH, BEND, CAP-DEPTH, CAP)
    arc = arc.edges('<Z and not >Y').fillet(1.82)
    arc = arc.cut(end(OUTER-BAND, LENGTH-BAND, BEND-BAND, -3, 3))
    radius = cq.selectors.NearestToPointSelector((0, BAND-LENGTH, CAP-DEPTH))
    arc = arc.edges(radius).fillet(.95)
    arc = arc.edges('>Z and not >Y').fillet(.52)
    # A shallow bevel under the second outer wall buys first-course overlap.
    heel = cylinder(RADIUS, END, 0, 0).edges('%CIRCLE').chamfer(.15)
    d, slope = 1.775, .55
    shoe = (cq.Workplane('YZ', origin=(-24, 0, 0))
            .polyline([(-4*slope-d, -4), (4*slope+d, -4), (d-slope*CAP, CAP),
                       (slope*CAP-d, CAP)]).close().extrude(48))
    heel = heel.intersect(shoe).cut(block(BAND-OUTER, OUTER-BAND, -4, 4, -4, 4))
    root = (cq.Workplane('YZ', origin=(OUTER-BAND, 0, 0))
            .polyline([(-10., -.4), (-10., CAP), (0, CAP), (0, -RADIUS),
                       (-2, -RADIUS), (-7., -.55)]).close().extrude(BAND)
            .edges('|Y and >Z').fillet(.52))
    loop = arc.union(root).union(root.mirror('YZ')).union(heel)
    return lift(move(loop, y=AXIS, z=HEIGHT), PITCH)


def lane(width, end, z, top):
    return rounded(width, -79.65, end, z, top, 4.0)


def rotor():
    """Open-sided finger approach opposite an offset pair of blind bearings."""
    bottom = COVER+FREE/2
    flange = (wheel(BEAD, bottom, bottom+FOOT)
              .edges('<Z').chamfer(.18).edges('>Z').fillet(.22))
    base = flange.union(wheel(RACE, bottom+FOOT-.20, BODY).edges('>Z').fillet(.22))
    cheeks = rounded(48., AXIS-4.25, AXIS+4.25, BODY-.55, CROWN, 1.50)
    cheeks = cheeks.edges('>Z').fillet(.95).intersect(wheel(RACE-.05, 1., 8.))
    dy = RADIUS+SLOT
    knee = dy*(2**.5-1)+.12
    saddle = (cq.Workplane('YZ', origin=(-END-TIP, AXIS, HEIGHT))
              .polyline([(-dy, -4), (dy, -4), (dy, knee), (knee, dy),
                         (-knee, dy), (-dy, knee)]).close().extrude(2*(END+TIP)))
    wall = OUTER+SIDE
    opening = block(-wall, wall, AXIS-15., AXIS+3., -1, 9)
    relief = block(-wall, wall, AXIS, AXIS+6, 1.40, 9)
    tooth = OUTER-BAND-SIDE
    spine = block(-tooth, tooth, AXIS-4.1, AXIS+8, -2, BODY)
    cut = base.union(cheeks).cut(saddle.union(opening).union(relief).cut(spine))
    inside = cut.edges().filter(lambda e: abs(e.Center().z-CROWN)<.001 and
                                abs(abs(e.Center().x)-wall)<.001)
    hub = inside.fillet(.38).cut(lane(26., Y-16, -1, 8))
    # A long lever sets the actual folded height. Put the stops outside
    # the finger path. Keep a flat edge facing the pivot on each side.
    ledge = (block(12.0, 15.2, AXIS-PARK-2.3, AXIS-PARK, BODY-.3, REST)
             .edges('|Z').fillet(.48))
    mark = rounded(1.2, Y+RACE-5., Y+RACE-1.10, BODY-.40, 4, .45)
    return hub.union(ledge).union(ledge.mirror('YZ')).cut(mark)


def outlines():
    sheet = shell.rounded(0, 0, BACK).edges('<Z').chamfer(.32).edges('>Z').chamfer(.25)
    return sheet.cut(camera(1.70, -1, 7)).cut(rounded(22., -88., -80.55, -1, 5, 2.))


def shield():
    """The three-layer bearing floor and approach are part of the back sheet."""
    plate = outlines().intersect(block(-45, 45, -88, 88, 0, THRUST))
    pocket = wheel(BEAD+REGISTER, COVER, 5)
    return plate.cut(pocket.union(lane(30., Y-16, COVER, 5)))


def lands():
    """Two continuous supports. Their contact faces run around the aperture."""
    # Keep the middle clear for a loaded finger. Curl the feet round the
    # bearing to support a bank shifted towards USB.
    r, a = 28.60, 2.26
    x, arm, foot = 13., 24., 20.
    top, corner = 29., 4.5
    k, m = foot/r, sqrt(1-(foot/r)**2)
    ri, ro = r-a, r+a
    low = Y+sqrt(ri*ri-(x-a)**2)
    high = Y+sqrt(ro*ro-(x+a)**2)
    start = (x-a, low)
    l, h = x+corner, top-corner
    c = 1/sqrt(2)
    rail = (cq.Workplane('XY', origin=(0, 0, BACK-.2))
            .moveTo(*start).threePointArc((ri,Y), (ri*k,Y-ri*m))
            .threePointArc((foot-a*m,Y-r*m-a*k), (ro*k,Y-ro*m))
            .threePointArc((ro,Y), (x+a,high))
            .lineTo(x+a,h)
            .threePointArc((l-(corner-a)*c,h+(corner-a)*c), (l,top-a))
            .lineTo(arm,top-a)
            .threePointArc((arm+a,top), (arm,top+a))
            .lineTo(l,top+a)
            .threePointArc((l-(corner+a)*c,h+(corner+a)*c), (x-a,h))
            .close().extrude(LAND-BACK+.2))
    for p in (start, (x+a,high)):
        selector = cq.selectors.NearestToPointSelector((*p,(LAND+BACK)/2))
        rail = rail.edges(selector).fillet(1.40)
    rail = rail.edges('>Z').fillet(.50)
    return rail, rail.mirror('YZ')


def plate():
    """Flat underside up to the shoulder. The TPU perimeter traps both plates."""
    plate = outlines().intersect(block(-45, 45, -88, 88, THRUST, BACK))
    bore = wheel(RACE+RUNNING, 0, 6)
    plate = plate.cut(bore.union(lane(29., Y-16, 0, 6)))
    mark = rounded(1.2, Y+RACE+1.50, Y+RACE+5.40, BACK-.40, 5, .45)
    plate = plate.cut(mark)
    for pad in lands():
        plate = plate.union(pad)
    return plate


def installed():
    return dict(plate=plate(), rotor=rotor(), ring=loop(), shield=shield(),
                sleeve=sleeve(fitted=True), dummy=dummy())
