"""V7. A compact swivel and two sequential opposing TPU detent pairs."""
from math import radians, cos, sin
import cadquery as cq
from model.pixel_11_pro_xl_case import keyway as v6, shell, port_support as ports, captive, grip, dock

TURN, TRAVEL, WEB, LOW = v6.TURN, v6.TRAVEL, v6.WEB, v6.LOW
disc, paddle = v6.disc, v6.paddle
HALF, DECK, RACE = 14.8, 2., .52
LIFT = DECK - grip.DECK
WEBS = (-12.55, 0., 12.55)
ROTATE_BUMP, SLIDE_BUMP = 1.05, .65
ANGLE = radians(16)
RAD = 30 + 3.2 - ROTATE_BUMP


def detents():
    return [disc(s*(HALF+2.4-SLIDE_BUMP),-6,2.4,-.2,WEB) for s in (-1,1)] + [
        disc(s*RAD*cos(ANGLE),s*RAD*sin(ANGLE),3.2,WEB,4) for s in (-1,1)]


def cutout(blank, *, bumps=True):
    track = v6.cutout(blank, bumps=bumps, half=HALF, lobes=detents)
    # Blind from inside. Leave a 1.6 mm curved TPU wall behind the cam face
    # and a continuous 1.2 mm exterior skin below the relief.
    for s in (-1,1):
        track = track.cut(disc(s*RAD*cos(ANGLE),s*RAD*sin(ANGLE),1.6,WEB,4))
    return track


def body():
    return ports.pointed(shell.with_keys(skin=ports.SKIN,air=.22,split=True,
                                         bore=None,dock=cutout))


def coupon():
    block = dock.slab(-35,35,-56,24,0,shell.BACK).edges("|Z").fillet(3)
    return cutout(block)


def journal(gap):
    # Bed frame. Captive double cone, flared at the top for the hinge feet.
    return (cq.Workplane("XZ").polyline([(0,-1),(11.45+gap,-1),(11.45+gap,.2),
            (12.85+gap,1.6),(11.45+gap,3.0),(13.05+gap,4.6),(13.05+gap,7),(0,7)])
            .close().revolve(360,(0,0),(0,1)))


def selector():
    # The two flats mark the long axis of the hidden foot. Chamfer the bed edge.
    wing = paddle(0,0,1.25).edges("<Z").chamfer(.2)
    cap = (cq.Workplane("XZ").polyline([(0,0),(HALF,0),(HALF,2.4),
           (16.4,4.0),(16.4,4.6),(0,4.6)]).close().revolve(360,(0,0),(0,1))
           .intersect(dock.slab(-21,21,-15.1,15.1,-1,7))
           .edges("|Z").fillet(1.5).edges(">Z").fillet(.4))
    return cap.union(wing).cut(journal(RACE))


def web(x):
    """Start on the smaller rotor, reach the original arm support point."""
    if not x:
        return captive.web(0)
    tip = 14 if x > 0 else -14
    lo, hi = grip.DECK, captive.FOOT
    return (cq.Workplane("XZ", origin=(0,1.5,0))
            .polyline([(x-.26,lo),(x+.26,lo),(tip+.26,hi),(tip-.26,hi)])
            .close().extrude(3))


def rotor():
    base = journal(0).intersect(dock.slab(-20,20,-20,20,0,DECK-LOW))
    base = captive.bearings(base.translate((0,0,LOW-LIFT)))
    for x in WEBS:
        base = base.union(web(x))
    return base.union(captive.loop(rise=dock.RISE)).translate((0,0,LIFT-LOW))
