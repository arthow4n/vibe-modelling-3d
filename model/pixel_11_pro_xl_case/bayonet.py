"""V9 axial mount. PETG prints in rear view, measured from its bed."""
from math import sqrt
import cadquery as cq
from model.pixel_11_pro_xl_case import shell, port_support, captive, grip, quarter

AXIS = ((0,0,0),(0,0,1))
TURN, WIDTH, KEY = 38., 28., 6.
ANGLES = tuple(45-TURN/2+90*i for i in range(4))
RIM, WING, PLAY = 15.60, 24.5, .40
SEAT, PASS, LOW, FOOT = 1.10, 1.45, -2.80, 1.20
DECK, RISE = 5., 3.1
LIFT = DECK+LOW-grip.DECK
INNER, OUTER, ROOT = 8.2, 10.65, 7.82
WEB_X = (-9.45,0.,9.45)


def wedge(inner,outer,start,end,z0,z1):
    p = quarter.polar
    mid = (start+end)/2
    return (cq.Workplane("XY",origin=(0,0,z0)).moveTo(*p(inner,start))
            .lineTo(*p(outer,start)).threePointArc(p(outer,mid),p(outer,end))
            .lineTo(*p(inner,end)).threePointArc(p(inner,mid),p(inner,start))
            .close().extrude(z1-z0))


def profile(r):
    return (cq.Workplane("XZ").polyline([(0,0),(r,0),(r,.2),(r+1.4,1.6),
            (r,3.),(r+2,5.),(0,5.)]).close().revolve(360,(0,0),(0,1)))


def stator():
    # One solid radial key also defines both stops of the interrupted collar.
    post = wedge(10,21.5,90-KEY,90+KEY,0,DECK)
    cap = (cq.Workplane("XZ").polyline([(20,2.5),(21.5,2.5),(22.8,3.8),
            (22.8,5),(20,5)]).close().revolve(360,(0,0),(0,1))
            .intersect(quarter.sector(24,90-KEY,90+KEY,2,6)))
    return (profile(OUTER).union(post).union(cap).cut(profile(INNER+.46))
            .edges(">Z").fillet(.30).edges("<Z").chamfer(.12))


def collar():
    body = (cq.Workplane("XZ").polyline([(0,0),(RIM,0),(RIM,2.5),
            (17.,3.9),(17.,4.6),(0,4.6)]).close().revolve(360,(0,0),(0,1))
            .cut(profile(OUTER+.42)).edges("<Z").chamfer(.13)
            .cut(quarter.sector(26,90-KEY-TURN,90+KEY,-1,6)))
    for angle in ANGLES:
        ear = wedge(14,WING,angle-WIDTH/2,angle+WIDTH/2,0,FOOT)
        body = body.union(ear.edges("|Z").fillet(.65).edges("<Z").chamfer(.13))
    for angle in (-51,129):
        groove = (cq.Workplane("XY",origin=(14.62,0,3.55))
                  .slot2D(6.4,2.55,90).extrude(2).rotate(*AXIS,angle))
        body = body.cut(groove)
    return body.edges(">Z").fillet(.32)


def hoop():
    # Narrow heels flare to the V4C finger opening above the shorter axle.
    centre = captive.AXIS + grip.ARM
    a = captive.INNER/sqrt(2)
    b = 2*a - (13.1+RISE)
    r, o, h = captive.INNER, captive.OUTER, ROOT+grip.BAND
    y = centre-10.4
    top = centre+RISE
    band = (cq.Workplane("XZ",origin=(0,2.3,0))
            .moveTo(h,captive.FOOT).lineTo(h,y).lineTo(o,y+o-h).lineTo(o,top)
            .threePointArc((0,top+o),(-o,top)).lineTo(-o,y+o-h).lineTo(-h,y)
            .lineTo(-h,captive.FOOT).lineTo(-ROOT,captive.FOOT).lineTo(-ROOT,y)
            .lineTo(-r,y+r-ROOT).lineTo(-r,centre).radiusArc((-a,centre+a),r)
            .lineTo(-b,centre+13.1+RISE).lineTo(b,centre+13.1+RISE)
            .lineTo(a,centre+a).radiusArc((r,centre),r)
            .lineTo(r,y+r-ROOT).lineTo(ROOT,y).lineTo(ROOT,captive.FOOT)
            .close().extrude(4.6).edges("|X and <Z").chamfer(.75)
            .edges("|Z and >X").fillet(.7))
    return band.union(captive.shaft(captive.SHAFT).intersect(
        quarter.slab(-10,10,-4,4,captive.FOOT,12)))


def rotor():
    base = profile(INNER).translate((0,0,grip.DECK-DECK))
    for x in (-4.9,4.9):
        eye = (cq.Workplane("XY",origin=(x,0,grip.DECK-.1))
               .box(5.2,8.6,captive.AXIS+4.2-grip.DECK+.1,centered=(True,True,False))
               .edges("|X and >Z").fillet(4.1).edges("|Z").fillet(.4))
        base = base.union(eye.cut(captive.shaft(captive.SHAFT+captive.GAP)))
    for x in WEB_X:
        base = base.union(captive.web(x))
    return base.union(hoop()).translate((0,0,DECK-grip.DECK))


def module(*, complete):
    assembly = (cq.Assembly(name="bayonet_ring" if complete else "bayonet_pair")
                .add(stator(),name="stator")
                .add(collar().rotate(*AXIS,TURN/2),name="collar"))
    if complete:
        assembly.add(rotor(),name="swivel")
    return assembly


def receiver(blank):
    # Form all cutters in rear view, then mirror to the TPU print bed.
    void = cq.Workplane("XY",origin=(0,0,-1)).circle(RIM+PLAY).extrude(6)
    void = void.union(wedge(14,21.9,90-KEY-1.3,90+KEY+1.3,-1,5))
    half = WIDTH/2+1.5
    for a in ANGLES:
        for begin,end,z in ((a-half,a+half,SEAT),(a-half,a+TURN+half,PASS),
                            (a+TURN-half,a+TURN+half,-1)):
            void = void.union(wedge(14,WING+PLAY,begin,end,z,5))
    return blank.cut(void.mirror("YZ"))


def trial():
    return receiver(quarter.slab(-30,30,-30,30,0,shell.BACK).edges("|Z").fillet(4))


def case():
    return port_support.pointed(shell.with_keys(skin=port_support.SKIN,air=.22,
                                                split=True,bore=None,dock=receiver))
