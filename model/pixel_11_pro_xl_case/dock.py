"""V5. Rear frame, +Z outward. The cartridge slides toward negative Y."""
import cadquery as cq
from model.pixel_11_pro_xl_case import shell, port_support, captive, grip

Z = .4
THICK = 4.8
LIFT = Z + THICK - grip.DECK
RISE = 2.5
RACE = .54
PRESS = 5.2
TRAVEL = 42.


def slab(x0,x1,y0,y1,z0,z1):
    return cq.Workplane("XY", origin=(x0,y0,z0)).box(x1-x0,y1-y0,z1-z0,centered=False)


def section(points,y0,y1):
    return cq.Workplane("XZ",origin=(0,y1,0)).polyline(points).close().extrude(y1-y0)


def pair(piece):
    return piece.union(piece.mirror("YZ"))


def seat(case):
    recess = slab(-35.3,35.3,-29.3,29.3,1.4,4).edges("|Z").fillet(9.3)
    slot = slab(26.45,30.75,-20.35,22.65,-1,2).edges("|Z").fillet(.65)
    return case.cut(recess).cut(pair(slot))


def body():
    return port_support.pointed(shell.with_keys(skin=port_support.SKIN,air=.22,split=True,
                                                bore=None,dock=seat))


def receiver():
    plate = (slab(-35,35,-29,29,-2.8,-1.4).edges("|Z").fillet(9)
             .edges("<Z").chamfer(.35).edges(">Z").fillet(.3))
    foot = slab(26.8,30.4,-20,22.3,-1.6,.05).edges("|Z").fillet(.6)
    # Long inward undercut, square tail gate and a closed forward end.
    rail = section([(27.8,0),(30.4,0),(30.4,5.2),(25.8,5.2),
                    (25.8,3.9),(27.8,1.9)],-5.5,21.5)
    stop = section([(26.8,0),(30.4,0),(30.4,5.2),(25.8,5.2),
                    (25.8,1.4),(26.8,.4)],19.9,22.3)
    gate = slab(27.8,30.4,-20,-15,0,5.2)
    side = foot.union(rail).union(stop).union(gate).edges(">Z").fillet(.38)
    return plate.union(pair(side))


def track(extra):
    # 45° captive race with two short straight lands at bed and deck.
    r = 14.9 + extra
    return (cq.Workplane("XZ").polyline([(0,-1),(r,-1),(r,.4),(r+2,2.4),
                                          (r,4.4),(r,6),(0,6)]).close()
            .revolve(360,(0,0),(0,1)))


def spring():
    # Broad squeeze pad. The part behind its square trailing face is the gate.
    return (cq.Workplane("XY").polyline([(21.8,13),(21.8,-14),(29.15,-14),
            (28.45,-6.8),(23.4,-6.8),(23.4,13)]).close().extrude(THICK)
            .edges("|Z").fillet(.45).edges(">Z").fillet(.32))


def frame(*, springs=True):
    blank = slab(-18.95,18.95,-19.5,19.5,0,THICK)
    side = section([(18,0),(27.35,0),(27.35,1.05),(25.35,3.05),
                    (25.35,THICK),(18,THICK)],-19.5,19.5)
    side = side.cut(slab(18,24,-15.6,12,-1,6).edges("|Z").fillet(.55))
    side = side.cut(slab(22,30,-15.6,-6.2,-1,6))
    if springs:
        side = side.union(spring())
    return blank.union(pair(side)).cut(track(RACE))


def rotor():
    base = track(0).intersect(slab(-20,20,-20,20,0,THICK))
    base = captive.bearings(base.translate((0,0,grip.DECK-THICK)))
    for x in captive.WEBS:
        base = base.union(captive.web(x))
    return base.union(captive.loop(rise=RISE)).translate((0,0,THICK-grip.DECK))
