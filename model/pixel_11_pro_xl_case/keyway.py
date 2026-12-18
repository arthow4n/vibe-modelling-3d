"""V6 one-piece selector and recessed keyway. +Z out, +Y toward camera."""
from math import cos, sin, radians
import cadquery as cq
from model.pixel_11_pro_xl_case import shell, port_support as ports, captive, grip, dock

TURN, TRAVEL = 40., 31.
X, Y = 24*cos(radians(TURN)), 24*sin(radians(TURN))
HALF, END, RUN = 17.2, 6., .40
WEB, LOW, DECK = 1.20, -2.60, 3.20
LIFT = DECK - grip.DECK
ROTATE_BUMP, SLIDE_BUMP = .24, .20
RACE = .52
ZAXIS = ((0,0,0),(0,0,1))


def disc(x,y,r,lo,hi):
    return cq.Workplane("XY",origin=(x,y,lo)).circle(r).extrude(hi-lo)


def paddle(extra,lo,hi):
    return cq.Workplane("XY",origin=(0,0,lo)).slot2D(48+2*(END+extra),2*(END+extra)).extrude(hi-lo)


def detents(*,slide=SLIDE_BUMP,turn=ROTATE_BUMP):
    # Small inward bulges in paired TPU walls. Both start on existing material.
    x = HALF+2.4-slide
    r = 30+2.4-turn
    a = radians(16)
    return [disc(s*x,-6,2.4,-.2,WEB) for s in (-1,1)] + [
        disc(s*r*cos(a),s*r*sin(a),2.4,WEB,4) for s in (-1,1)]


def cutout(blank, *, bumps=True, half=HALF, lobes=detents):
    # Exterior prints face down. The inside relief widens above the web.
    mouth = (cq.Workplane("XY",origin=(0,-TRAVEL/2,-1))
             .slot2D(TRAVEL+2*(half+RUN),2*(half+RUN),90).extrude(6))
    exit_slot = paddle(RUN,-1,5).rotate(*ZAXIS,TURN).translate((0,-TRAVEL,0))
    # Offset the swept diagonal segment by the ear radius.
    swept = (cq.Workplane("XY",origin=(0,0,WEB))
             .polyline([(-X,-Y),(X,Y),(X,Y-TRAVEL),(-X,-Y-TRAVEL)]).close()
             .offset2D(END+RUN).extrude(4))
    r = 30+RUN
    arc = (cq.Workplane("XY",origin=(0,0,WEB)).moveTo(0,0).lineTo(r,0)
           .radiusArc((r*cos(radians(TURN)),r*sin(radians(TURN))),-r)
           .close().extrude(4))
    pocket = (swept.union(arc).union(arc.rotate(*ZAXIS,180))
              .union(paddle(RUN,WEB,5)))
    if bumps:
        a,b,c,e = lobes()
        mouth = mouth.cut(a).cut(b)
        pocket = pocket.cut(c).cut(e)
    return blank.cut(mouth).cut(exit_slot).cut(pocket)


def body():
    return ports.pointed(shell.with_keys(skin=ports.SKIN,air=.22,split=True,
                                         bore=None,dock=cutout))


def coupon():
    block = dock.slab(-35,35,-56,24,0,shell.BACK).edges("|Z").fillet(3)
    return cutout(block)


def journal(gap):
    # Bed frame. Captive double cone, flared at the top for the hinge feet.
    return (cq.Workplane("XZ").polyline([(0,-1),(12.9+gap,-1),(12.9+gap,.3),
            (14.4+gap,1.8),(12.9+gap,3.3),(14.9+gap,5.3),(14.9+gap,7),(0,7)])
            .close().revolve(360,(0,0),(0,1)))


def selector():
    # The two flats mark the long axis of the hidden foot. Chamfer the bed edge.
    wing = paddle(0,0,1.25).edges("<Z").chamfer(.2)
    cap = (cq.Workplane("XZ").polyline([(0,0),(HALF,0),(HALF,2.4),
           (19.9,5.1),(19.9,5.8),(0,5.8)]).close().revolve(360,(0,0),(0,1))
           .intersect(dock.slab(-21,21,-17.65,17.65,-1,7))
           .edges("|Z").fillet(1.5).edges(">Z").fillet(.4))
    return cap.union(wing).cut(journal(RACE))


def rotor():
    base = journal(0).intersect(dock.slab(-20,20,-20,20,0,DECK-LOW))
    base = captive.bearings(base.translate((0,0,LOW-LIFT)))
    for x in captive.WEBS:
        base = base.union(captive.web(x))
    return base.union(captive.loop(rise=dock.RISE)).translate((0,0,LIFT-LOW))
