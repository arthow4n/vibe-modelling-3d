"""Folding arch. The four knees enter through the underside of the rotor.
No axle across the fingertip lane. Local Y runs along the tunnel, mm.
"""
from math import atan2, cos, degrees, hypot, radians, sin, sqrt

import cadquery as cq

from model.pixel_three import casework as c

SEAT = c.LARGE
TOP = 7.75
EYE = 2.35
TOE = c.FILM+EYE
AXIS = TOP-EYE
DROP = AXIS-TOE
FOOT = 21.3
SHUT = hypot(FOOT, DROP)
STUD, HEAD = 1.64, 2.76
MIN = 5.2
SHIFT = FOOT-MIN
LANE = 11.9
INSIDE = 15.0
OUTSIDE = 18.5
EDGE = 21.6
SHOE = .32
DECK = .9
GRIP = 23.2
# Matching the 45° stud taper leaves 0.21 mm even with the arm
# pressed against this wall. A steeper roof pinched the tip first.
RAIL = 5.98
SIDE_SLOPE = 1.


def position(usb, camera):
    """Inward strokes, apex shift and height, and rotation of the two links."""
    if min(usb, camera) < 0 or max(usb, camera) > SHIFT+.0001:
        raise ValueError('Foot beyond end stop')
    run = FOOT-.5*(usb+camera)
    h = sqrt(SHUT**2-run**2)
    return (usb-camera)/2, TOE+h, degrees(atan2(h,run)-atan2(DROP,FOOT))


def arm(inner):
    # Both eyes lie along the same 1.75 mm filament axle.
    side = 1 if inner else -1
    x, stop = (LANE,INSIDE) if inner else (OUTSIDE,EDGE)
    a = side*FOOT
    arm = (cq.Workplane('YZ',origin=(x,a/2, (TOE+AXIS)/2))
           .slot2D(SHUT+2*EYE, 2*EYE, degrees(atan2(-DROP,a)))
           .extrude(stop-x))
    arm = arm.faces('|X').edges().fillet(.23)
    lug_x = (stop + (HEAD-.25)/2 if inner else x - (HEAD-.25)/2)
    boss = c.xy(c.crossbar(STUD, HEAD+.25, a, TOE), lug_x, 0)
    boss = boss.faces('>X' if inner else '<X').edges().chamfer(1.38)
    return arm.union(boss).cut(c.crossbar(c.BORE,65,0,AXIS))


def barrel():
    # The sleeve has a single shallow flat for printing along the span.
    roller = c.crossbar(EYE, GRIP, 0, AXIS)
    roller = roller.cut(c.block(-20,20,-7,7,TOP-.29,10))
    roller = roller.edges('|X').fillet(.24).faces('|X').edges().fillet(.29)
    return roller.cut(c.bore(0, AXIS, upside_down=True))


def pin(*, headed=True):
    # Inspection envelope for two roughly 3.1 x 0.52 mm upset ends.
    length = EDGE*2+.56
    rod = c.crossbar(c.PIN, length, 0, AXIS)
    if not headed:
        return rod
    cap = c.xy(c.crossbar(1.55, .52, 0, AXIS), length/2+.26, 0)
    return rod.union(cap).union(cap.mirror('YZ'))


def move(obj, name, usb, camera):
    y,z,a = position(usb,camera)
    if name in ('inner','outer'):
        angle = -a if name=='inner' else a
        obj = obj.rotate((0,0,AXIS),(1,0,AXIS),angle)
    return c.xy(c.shift(obj,z-AXIS),0,y)


def base():
    # Reach either side of the folding bar. The smooth sheet on the
    # glass side also backs the full middle-finger lane.
    disk = c.flange(SEAT).union(c.disc(SEAT.land, c.FILM+.6, TOP))
    path = (cq.Workplane("YZ",origin=(-LANE+SHOE,0,0))
            .polyline([(-35,3.55),(-32,3.55),(-24.6,-.1),(24.6,-.1),
                       (32,3.55),(35,3.55),(35,10),(-35,10)])
            .close().extrude(2*(LANE-SHOE)))
    path = path.edges('|X').filter(lambda e: e.Center().z<1).fillet(5)
    floor = c.rounded(19.2,-28,28,-1,DECK+.1,4)
    disk = disk.cut(c.block(-LANE+SHOE,LANE-SHOE,-26,26,DECK,10))
    disk = disk.cut(path.intersect(c.block(-12,12,-40,40,DECK,11)))
    disk = disk.cut(path.intersect(floor))
    # Insert each eye from the back before threading the shared pin.
    # An open floor puts each rounded foot on the stationary cover sheet.
    relief = c.block(LANE-SHOE,EDGE+SHOE,-24.4,24.4,DECK,10)
    relief = relief.intersect(c.disc(SEAT.land+.1,DECK-.1,10))
    disk = disk.cut(relief.union(relief.mirror('YZ')))
    for sign,lo,hi in [(1,LANE-SHOE,INSIDE+SHOE),(-1,OUTSIDE-SHOE,EDGE+SHOE)]:
        def extent(a,b):
            return (a,b) if sign>0 else (-b,-a)
        def pair(obj):
            return obj.union(obj.mirror('YZ'))
        a,b = INSIDE+SHOE, OUTSIDE-SHOE
        wall = c.block(a,b,*extent(1.7,25),DECK-.1,TOP)
        wall = wall.intersect(c.disc(SEAT.land,0,TOP+1))
        disk = disk.union(pair(wall))
        # Support the track from the stationary side, one layer at a time.
        # The matching conical button runs against this sloped roof in pull.
        def height(x):
            return RAIL-SIDE_SLOPE*(x-a if sign>0 else b-x)
        y0,y1 = extent(MIN-STUD,FOOT+STUD+.27)
        slot = (cq.Workplane("XZ",origin=(0,y1,0))
                .polyline([(a,-1),(a,height(a)),(b,height(b)),(b,-1)])
                .close().extrude(y1-y0))
        cut = c.block(lo,hi,*extent(2.95,FOOT+EYE+.38),-1,11)
        # A low retaining wall on the opposite side of the track.
        far = c.block(OUTSIDE-SHOE if sign>0 else LANE-SHOE,
                      EDGE+SHOE if sign>0 else INSIDE+SHOE,
                      *extent(MIN-STUD,24.9),DECK-.1,TOP if sign>0 else 3.55)
        disk = disk.union(pair(far).intersect(c.disc(SEAT.land,0,TOP+1)))
        disk = disk.cut(pair(slot.union(cut)))
    # The other rail face resists splay. The phone never serves as a rail.
    fence = c.block(9.85,LANE-SHOE+.1,3.55,24.9,DECK-.1,3.55)
    fence = fence.edges('|Z').fillet(.77).edges('>Z').fillet(.66)
    disk = disk.union(fence.union(fence.mirror('YZ')))
    stop = c.block(9.65,LANE-SHOE,-2.25,2.25,DECK-.1,AXIS-EYE)
    disk = disk.union(stop.union(stop.mirror('YZ')))
    ledge = c.block(12.05,14.85,-.85,.85,DECK-.1,AXIS-EYE-.13)
    disk = disk.union(ledge.union(ledge.mirror('YZ')))
    for s in (-1, 1):
        slot = c.block(21.3,23.5,-3.6,3.6,3.1,10)
        disk = disk.cut(slot if s>0 else slot.mirror('YZ'))
    return guide(disk)


def guide(disk):
    # The outer foot slots break the leading shoulder at about 43°.
    # Build out from the rail. The underside follows the raised arm
    # when the opposite foot advances and this foot is still parked.
    inside = OUTSIDE-SHOE
    centre,outside = (OUTSIDE+EDGE)/2,EDGE+SHOE
    bottom = 5.57
    roof = (cq.Workplane("XZ", origin=(0,-20,0))
            .polyline([(inside,bottom), (centre,bottom+.8*(centre-inside)),
                       (outside,bottom), (outside,TOP), (inside,TOP)])
            .close().extrude(4.5))
    # Most upright outer arm at this end of the track. Offset its upper
    # tangent by 0.62 mm, measured normal to the arm.
    run = FOOT-SHIFT/2
    rise = sqrt(SHUT**2-run**2)
    def end_y(z):
        return -FOOT + ((z-TOE)*run - (EYE+.62)*SHUT)/rise
    limit = (cq.Workplane("YZ", origin=(18,0,0))
             .polyline([(-25,5),(end_y(5),5),(end_y(8),8),(-25,8)]).close().extrude(4))
    roof = roof.intersect(limit)
    disk = disk.union(roof.union(roof.mirror("YZ")))
    # A circular shoulder about the pivot gives no turning moment. Use
    # two offset cones and steeper end faces approaching the finger lane.
    # Give the first strands of each outer vault an actual wall to
    # grow from. A slimmer 0.56 slope left a tiny detached island.
    offset, radius = 4.65, 27.46
    edge = 3.55
    cone = (cq.Workplane("XZ")
            .polyline([(0,edge-.01), (radius+.78*(TOP-edge),edge-.01),
                       (radius,TOP), (0,TOP)]).close()
            .revolve(360,(0,0),(0,1)).edges(">Z").fillet(.32))
    shoulders = c.xy(cone,offset,0).union(c.xy(cone,-offset,0))
    for side in (-1,1):
        chute = (cq.Workplane("YZ", origin=(-33,0,0))
                 .polyline([(side*25.68,TOP), (side*27.46,edge),
                            (side*36,edge), (side*36,10), (side*25.68,10)])
                 .close().extrude(66))
        disk = disk.cut(chute)
    return disk.intersect(shoulders.union(c.disc(SEAT.flange+1,-.01,edge)))
