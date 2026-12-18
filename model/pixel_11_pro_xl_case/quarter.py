"""V8. Rear coordinates, with the PETG bed 2.60 below the TPU exterior."""
from math import cos, sin, radians
import cadquery as cq
from model.pixel_11_pro_xl_case import indexed as hub, dock, shell, port_support

X, Y = 8., 23.
LOW, WEB = -2.60, 1.20
DECK = hub.DECK-LOW
HALF, END, WING = 16.25, 10.5, 30.
TRAVEL, SIDE, RUN = 22.5, .35, .40
LUG, START, WIDTH, PRINT = 13., -37., 22., 45.
PLAY, TAKEUP = .42, .70
ZAXIS = ((0,0,0),(0,0,1))
slab = dock.slab


def polar(r, theta):
    return (r*cos(radians(theta)), r*sin(radians(theta)))


def sector(radius, a, b, lo, hi):
    return (cq.Workplane("XY",origin=(0,0,lo)).moveTo(0,0).lineTo(*polar(radius,a))
            .threePointArc(polar(radius,(a+b)/2),polar(radius,b)).close().extrude(hi-lo))


def journal(gap):
    # Same 45 degree slopes as the free swivel, on a second, smaller axis.
    return (cq.Workplane("XZ").polyline([(0,-1),(5.2+gap,-1),(5.2+gap,.2),
            (6.6+gap,1.6),(5.2+gap,3.),(6.8+gap,4.6),(6.8+gap,6),(0,6)])
            .close().revolve(360,(0,0),(0,1)))


def dial(angle):
    boss = journal(0).intersect(slab(-8,8,-8,8,0,DECK))
    lug = sector(LUG,START,START+WIDTH,0,1.25)
    # Fingertip recess below the deck. A projecting handle could be swept
    # by the folded hoop if both conical races take up their axial play.
    groove = (cq.Workplane("XY",origin=(0,0,DECK-1.6))
              .slot2D(10.2,4.4).extrude(2))
    return (boss.union(lug).edges("<Z").chamfer(.16).cut(groove)
            .edges(">Z").fillet(.20)
            .rotate(*ZAXIS,angle).translate((X,Y,0)))


def base():
    # Width across the rails stays constant. The top left shoulder is
    # trimmed to keep more TPU under accessories and below the camera.
    plate = slab(-HALF,HALF,-15.6,15.6,0,DECK).edges("|Z").fillet(2)
    head = slab(-.25,HALF,10,31.25,0,DECK).edges("|Z").fillet(2)
    feet = slab(-WING,WING,-END,END,0,1.25).edges("|Z").fillet(1.2)
    body = plate.union(head).union(feet).edges("<Z").chamfer(.18)
    stop = dock.section([(16,2.25),(HALF,2.5),(17.7,3.95),(17.7,DECK),(16,DECK)],-9,9)
    body = body.union(dock.pair(stop)).edges(">Z").fillet(.32)
    # Open segment ends are the two integral stops, 90 degrees apart.
    port = sector(21,START,START+WIDTH+90,-1,7)
    void = journal(PLAY).union(port).translate((X,Y,0))
    return body.cut(void).cut(hub.journal(hub.RACE))


def cartridge(*, complete):
    result = (cq.Assembly(name="quarter_ring" if complete else "quarter_key")
              .add(base(),name="base").add(dial(PRINT),name="dial"))
    if complete:
        result.add(hub.rotor(),name="rotor")
    return result


def receiver(blank):
    # TPU prints exterior down, mirrored left-right relative to the rear view.
    w = HALF+SIDE
    throat = slab(-w,w,-TRAVEL-15.6-RUN,15.6+RUN,-1,5).edges("|Z").fillet(2)
    neck = slab(-w,.25+SIDE,10,31.25+RUN,-1,5).edges("|Z").fillet(2)
    exit_slot = slab(-WING-RUN,WING+RUN,-TRAVEL-END-RUN,-TRAVEL+END+RUN,-1,5).edges("|Z").fillet(1.2)
    lane = slab(-WING-SIDE,WING+SIDE,-TRAVEL-END-RUN,END+RUN,WEB,5)
    # Single fixed ledge with a circular bearing land centred on the lug
    # after slide take-up. Clearance arcs on either side avoid loading an
    # isolated corner and keep the seated dial free to turn without preload.
    race = (hub.disc(-X,Y,LUG+.30,WEB,5)
            .union(hub.disc(-X,Y-TAKEUP,LUG,WEB,5))
            .union(hub.disc(-X,Y-1.35,LUG-.33,WEB,5)))
    return blank.cut(throat).cut(neck).cut(exit_slot).cut(lane).cut(race)


def coupon():
    return receiver(slab(-35,35,-43,41,0,shell.BACK).edges("|Z").fillet(3))


def body():
    return port_support.pointed(shell.with_keys(skin=port_support.SKIN,air=.22,
                                                split=True,bore=None,dock=receiver))
