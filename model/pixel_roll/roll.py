"""Roll. Push the eccentric heel to open the loop towards the hand.
Glass Z=0, camera +Y. The continuous case bearings open from the phone side.
"""
from math import asin, atan2, cos, degrees, exp, hypot, radians, sin

import cadquery as cq

from model.pixel_bridge import bridge as b
from model.pixel_bridge.bridge import (BACK, COVER, THRUST, FOOT, FREE, TOP, SQUEEZE,
    EDGE_PRESS, phone, cylinder, dummy, invert, move, rounded, sleeve, block, disc, wheel,
    Y, RACE, BEAD, BODY, RUNNING, REGISTER, RADIUS, CAP, END, DEPTH, PARK,
    SIDE, SLOT, TIP, LAND, OUTER, BAND, LENGTH, BEND, revolve, outlines, lands)

OFFSET, HEIGHT, REST, CROWN = -6.45, 2.60, 2.70, 6.50
AXIS = Y + OFFSET
PITCH = degrees(asin((DEPTH-CAP)/hypot(PARK, REST-HEIGHT))+atan2(REST-HEIGHT, PARK))
INSERT = 90.-PITCH
COLORS = dict(b.COLORS, rotor='#356979', plate='#b3cacf', ring='#d98e4c')


def lift(shape, degrees):
    return shape.rotate((0, AXIS, HEIGHT), (1, AXIS, HEIGHT), degrees)


def loop():
    hoop = revolve(b.lift(b.loop(), -b.PITCH), 180)
    # One flat print. The cam joins both heels, behind the pivot axis.
    # Lead from the bed at 45 degrees. On the curved face let
    # h be the distance to the support line and d = -dh/dt be
    # the opening lever. A constant d stalled under sliding drag.
    # Keep d/h above 0.5 even as the distance falls towards the top.
    section = [(-.70, 1.60), (-.12, 1.60)]
    for a in range(45, 166, 3):
        t = radians(a)
        h = 1.48/2**.5 * exp(-.60*(t-radians(45)))
        d = .60*h
        section.append((h*sin(t)-d*cos(t), h*cos(t)+d*sin(t)))
    section += [(-1.08,-.55), (-1.42,.05), (-1.31,.60)]
    bar = (cq.Workplane("YZ", origin=(-13.6, AXIS, HEIGHT))
           .polyline(section).close().extrude(27.2))
    return lift(hoop.union(bar), PITCH)


def rotor():
    bottom = COVER+FREE/2
    flange = (wheel(BEAD, bottom, bottom+FOOT)
              .edges('<Z').chamfer(.18).edges('>Z').fillet(.22))
    base = flange.union(wheel(RACE, bottom+FOOT-.20, BODY).edges('>Z').fillet(.22))
    cheeks = rounded(48., AXIS-4.25, AXIS+4.25, BODY-.55, CROWN, 1.50)
    cheeks = cheeks.edges('>Z').fillet(.80).intersect(wheel(RACE-.05, 1., 8.))
    dy = RADIUS+SLOT
    knee = dy*(2**.5-1)+.12
    saddle = (cq.Workplane('YZ', origin=(-END-TIP, AXIS, HEIGHT))
              .polyline([(-dy, -4), (dy, -4), (dy, knee), (knee, dy),
                         (-knee, dy), (-dy, knee)]).close().extrude(2*(END+TIP)))
    wall = OUTER+SIDE
    opening = block(-wall, wall, AXIS-5., AXIS+17.4, -1, 9)
    slot = rounded(23.8, AXIS-13., AXIS+25., -1., 9., 3.)
    relief = block(-wall, wall, AXIS-6., AXIS-3., 1.4, 9)
    cut = base.union(cheeks).cut(saddle.union(opening).union(relief).union(slot))
    inside = cut.edges().filter(lambda e: abs(e.Center().z-CROWN)<.001 and
                                abs(abs(e.Center().x)-wall)<.001)
    hub = inside.fillet(.35)
    ledge = (block(12.0,15.2, AXIS+PARK, AXIS+PARK+2.3, BODY-.3, REST)
             .edges('|Z').fillet(.48))
    mark = rounded(1.2, Y+RACE-5., Y+RACE-1.10, BODY-.40, 4., .45)
    return hub.union(ledge).union(ledge.mirror('YZ')).cut(mark)


def shield():
    sheet = outlines().intersect(block(-45, 45, -88, 88, 0, THRUST))
    return sheet.cut(wheel(BEAD+REGISTER, COVER, 5))


def plate():
    sheet = outlines().intersect(block(-45, 45, -88, 88, THRUST, BACK))
    sheet = sheet.cut(wheel(RACE+RUNNING, 0, 6))
    mark = rounded(1.2, Y+RACE+1.50, Y+RACE+5.40, BACK-.40, 5, .45)
    sheet = sheet.cut(mark)
    for pad in lands():
        sheet = sheet.union(pad)
    return sheet


def installed():
    return dict(plate=plate(), rotor=rotor(), ring=loop(), shield=shield(),
                sleeve=sleeve(fitted=True), dummy=dummy())
