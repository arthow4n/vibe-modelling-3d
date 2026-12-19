"""V10 stationary skirt. Bed Z is zero, angles in rear view."""
import cadquery as cq
from model.pixel_11_pro_xl_case import bayonet as v9, quarter, shell, port_support

AXIS, TURN, ANGLES = v9.AXIS, v9.TURN, v9.ANGLES
LOW, SEAT, PASS = -2.85, 1.20, 1.50
DRAW = -LOW-SEAT-v9.FOOT
WING, WIDTH, PLAY = 26.8, 30., .40
COVER, LIP = 30.6, 28.9
wedge, slab = v9.wedge, quarter.slab


def lathe(points):
    return cq.Workplane("XZ").polyline(points).close().revolve(360,(0,0),(0,1))


def annulus(r,R,z,h):
    return cq.Workplane("XY",origin=(0,0,z)).circle(R).circle(r).extrude(h)


def frame(*, supported=True):
    # The short D key is also the limit inside the hood.
    stop = wedge(10,16.45,83,97,0,5)
    key = slab(-1.90,1.90,15.8,18.25,0,4.6).edges("|Z").fillet(.38)
    # Rigid skirt surrounds the compliant lip. The 45 degree lead
    # guides the lip inwards over the last 0.07 of radial travel.
    skirt = lathe([(16.25,3),(29.15,3),(29.15,1.9),(29.45,1.6),
                   (30.28,1.6),(30.28,2.68),(COVER,3),(COVER,4.6),(17.85,4.6)])
    roof = wedge(11,19,42,138,4,5)
    body = (v9.profile(v9.OUTER).union(stop).union(key).union(skirt.edges(">Z").fillet(.46))
            .union(roof).cut(v9.profile(v9.INNER+.46))
            .edges(">Z").fillet(.25))
    if supported:
        for shoe in shoes():
            body = body.union(shoe)
    return body


def collar():
    base = (lathe([(0,0),(15.6,0),(15.6,2.8),(17.4,4.6),(0,4.6)])
            .cut(v9.profile(v9.OUTER+.42)).edges("<Z").chamfer(.13)
            .cut(quarter.sector(28,83-TURN,97,-1,6))
            .cut(quarter.sector(28,2,140,3.4,6)))
    for a in ANGLES:
        ear = wedge(14,WING,a-WIDTH/2,a+WIDTH/2,0,v9.FOOT)
        base = base.union(ear.edges("|Z").fillet(.65).edges("<Z").chamfer(.13))
    for a in (-52,-143):
        pocket = (cq.Workplane("XY",origin=(14.78,0,3.55))
                  .slot2D(6.4,2.55,90).extrude(2).rotate(*AXIS,a))
        base = base.cut(pocket)
    return base.edges(">Z").fillet(.32)


def shoes():
    # Peel towards the bed after cooling. Each pad touches only at its nib.
    for a in range(0,360,90):
        rim = wedge(27.55,32,a-44,a+44,0,1.4)
        inner = wedge(16.6,28.5,a-28,a+28,0,2.8)
        if a==90:
            inner = inner.cut(slab(-2.8,2.8,14,19.1,-1,4))
        grip = slab(31,35,-4,4,0,2.4).edges("|Z").fillet(1).rotate(*AXIS,a)
        nib = slab(29.55,30.15,-.4,.4,1.3,1.6).rotate(*AXIS,a)
        yield rim.union(inner).union(grip).union(nib)


def module(*, complete):
    assembly = (cq.Assembly(name="covered_ring" if complete else "covered_pair")
                .add(frame(),name="frame")
                .add(collar().rotate(*AXIS,TURN/2),name="collar"))
    if complete:
        assembly.add(v9.rotor(),name="swivel")
    return assembly


def receiver(blank):
    void = cq.Workplane("XY",origin=(0,0,-1)).circle(16).extrude(6)
    void = void.union(slab(-2.38,2.38,14,18.65,-1,5).edges("|Z").fillet(.46))
    half = WIDTH/2+1.5
    for a in ANGLES:
        for begin,end,z in ((a-half,a+half,SEAT),(a-half,a+TURN+half,PASS),
                            (a+TURN-half,a+TURN+half,-1)):
            void = void.union(wedge(14,WING+PLAY,begin,end,z,5))
    void = void.union(annulus(27.8,LIP-.32,-1,2.52))
    void = void.union(lathe([(LIP+.32,-1),(30.78,-1),(30.78,1.68),
                             (29.08,1.68),(29.08,.48),(LIP+.32,.34)]))
    return blank.cut(void.mirror("YZ"))


def trial():
    return receiver(slab(-34,34,-34,34,0,shell.BACK).edges("|Z").fillet(4))


def case():
    return port_support.pointed(shell.with_keys(skin=port_support.SKIN,air=.22,
                                                split=True,bore=None,dock=receiver))
