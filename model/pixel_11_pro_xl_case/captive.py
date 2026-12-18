"""V4C • Print upright on three accessible cut-away webs. Case coordinates."""
import cadquery as cq
from model.pixel_11_pro_xl_case import grip, port_support

AXIS = 5.65
SHAFT = 2.4
GAP = .33
END = .32
INNER = port_support.INNER
OUTER = INNER + grip.BAND
FOOT = 3.8
BEARINGS = (-8.8, 8.8)
WIDTH = 2*(INNER-END-BEARINGS[1])
WEBS = (-14., 0., 14.)


def shaft(radius):
    return cq.Workplane("YZ", origin=(-15, 0, AXIS)).circle(radius).extrude(30)


def carrier():
    base = grip.swivel(port_support.BORE)
    return bearings(base)


def bearings(base):
    for x in BEARINGS:
        block = (cq.Workplane("XY", origin=(x,0,grip.DECK-.1))
                 .box(WIDTH,8.6,AXIS+4.2-grip.DECK+.1, centered=(True,True,False))
                 .edges("|X and >Z").fillet(4.1).edges("|Z").fillet(.4))
        base = base.union(block.cut(shaft(SHAFT+GAP)))
    return base


def loop(*, rise=0.):
    # Short flat bridge tangent to 45 degree shoulders above a Ø24 gauge.
    centre = AXIS + grip.ARM
    a = INNER / 2**.5
    b = 2*a - (13.1+rise)
    band = (cq.Workplane("XZ", origin=(0,2.3,0))
            .moveTo(OUTER, FOOT).lineTo(OUTER,centre+rise)
            .threePointArc((0,centre+rise+OUTER),(-OUTER,centre+rise))
            .lineTo(-OUTER, FOOT).lineTo(-INNER,FOOT).lineTo(-INNER,centre)
            .radiusArc((-a,centre+a),INNER)
            .lineTo(-b,centre+13.1+rise).lineTo(b,centre+13.1+rise).lineTo(a,centre+a)
            .radiusArc((INNER,centre),INNER).lineTo(INNER,FOOT).close().extrude(4.6)
            .edges("|X and <Z").chamfer(.75)
            .edges("|Z and >X").fillet(.7))
    pin = shaft(SHAFT).intersect(cq.Workplane("XY", origin=(0,0,FOOT+5)).box(40,10,10))
    return band.union(pin)


def web(x):
    return cq.Workplane("XY", origin=(x,0,(FOOT+grip.DECK)/2)).box(.52,3,FOOT-grip.DECK)


def plate(*, coupon):
    base = carrier()
    if coupon:
        base = base.intersect(cq.Workplane("XY").box(33,11,30))
    for x in WEBS:
        base = base.union(web(x))
    return base.union(loop()).translate((0,0,-grip.Z0))
