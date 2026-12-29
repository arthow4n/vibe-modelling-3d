"""Transverse sliding sunglasses case. Millimetres, floor down, front at −Y.

The runners wrap *outside* the well. Two spring tips pass over short cams,
then run without deliberate preload to the square ends of the tracks.
"""
from functools import cache
from math import sqrt

import cadquery as cq

# Keep the entire rectangular portion and R5.2 corners of lined E.
HALF, FRONT, BACK = 82., -52., 48.
FLOOR, CEILING, TOP = 2.6, 64.4, 70.4
GAP, LEAD, TRAIL = .4, -52.1, 48.
RAIL, SLIDE = 2., .32
ROOT = 56.
NOSE, TIP, RIDGE = 82.45, -47., 83.75
WIDTH, THICK, OUT = 12., 2.2, 86.8
TIP_WIDTH = 4.
CLOSED_END, OPEN_END = TIP - TIP_WIDTH/2 - .25, 44.4
TRAVEL = OPEN_END - TIP - TIP_WIDTH/2
TRIAL_HALF, SHORTEN, CROP = 32., 44., 22.2


def box(x0, x1, y0, y1, z0, z1):
    if min(x1-x0, y1-y0, z1-z0) <= 0:
        raise ValueError('Non-positive stock')
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))


def wire(x, front, back, radius, z):
    """Rounded rectangle with x half-width and independent y limits."""
    y, r = back, radius
    return (cq.Workplane("XY", origin=(0, 0, z))
            .moveTo(x-r, y).lineTo(-x+r, y).radiusArc((-x, y-r), -r)
            .lineTo(-x, front+r).radiusArc((-x+r, front), -r)
            .lineTo(x-r, front).radiusArc((x, front+r), -r)
            .lineTo(x, y-r).radiusArc((x-r, y), -r).close().wire().val())


def loft(rows):
    return cq.Workplane(obj=cq.Solid.makeLoft([wire(*row) for row in rows], ruled=True))


def well(offset, z, end):
    """The same offset through the lower seat, thumb flare and upper mouth."""
    k = (sqrt(1+(10/15)**2)-1)*1.5*offset
    def section(front, h):
        return HALF-offset, front+offset, 42-offset, 10-offset, h

    return loft([section(-42, z), section(-42, 15+k),
                 section(FRONT, 30+k), section(FRONT, end)])


def yz(x0, x1, rows):
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(rows).close().extrude(x1-x0)


def xz(y0, y1, rows):
    return cq.Workplane("XZ", origin=(0, y1, 0)).polyline(rows).close().extrude(y1-y0)


def pair(part, shape):
    return part.union(shape).union(shape.mirror("YZ"))


def close_to(a, b):
    return abs(a-b) < 1.e-5


def cam(outline):
    # Each boss grows from the wall at 1:1, then has a straight working face.
    p = cq.Workplane("XY", origin=(0, 0, 27.2)).polyline(outline).close().extrude(9.8)
    p = p.edges('|Z').filter(lambda e: e.Center().x > HALF+.1).fillet(.28)
    return p.intersect(xz(-54, 51, [(79, 27), (81.6, 27), (86, 31.4), (86, 37), (79, 37)]))


@cache
def cheek():
    # Extended heels keep the cover captive with the *full* lens opening clear.
    p = yz(77.8, HALF, [(-35, 12), (31, 12), (BACK, 29), (BACK, CEILING),
                        (FRONT, CEILING), (FRONT, 29)])
    p = p.edges('|X').filter(lambda e: 28 < e.Center().z < 30).fillet(5.)
    p = p.edges('|Z').fillet(1.4)
    front = cam([(81, FRONT+.8), (84.05, FRONT+.8), (84.05, CLOSED_END), (81, CLOSED_END)])
    bump = cam([(81, -46.23), (RIDGE, -43.49), (RIDGE, -43.03), (81, -38.63)])
    hold = cam([(81, 35.6), (83.15, 38.8), (83.15, 39.05), (81, 41.48)])
    stop = cam([(81, OPEN_END), (84.1, OPEN_END), (81.9, BACK-.42), (81, BACK-.42)])
    rail = xz(FRONT+.55, BACK-.55, [(80, 57.8), (81.4, 57.8),
                      (HALF+RAIL, 60.4), (HALF+RAIL, CEILING), (80, CEILING)])
    rail = rail.edges('|Z').filter(lambda e: e.Center().x > HALF).fillet(1.25)
    return p.union(rail).union(front).union(bump).union(hold).union(stop)


@cache
def body():
    p = well(0, 0, CEILING).edges('<Z').chamfer(1.85)
    p = p.edges().filter(lambda e: close_to(e.Center().z, 1.85)).fillet(3.9)
    p = p.edges('<Z').fillet(.42)
    p = pair(p, cheek()).cut(well(2.6, FLOOR, CEILING+2))
    return p.edges('>Z').fillet(.46)


@cache
def runner():
    # Inverted to print. The guide and catch both grow inwards on slopes.
    x, u = HALF+SLIDE, HALF+RAIL+SLIDE
    p = xz(LEAD, TRAIL, [(x, ROOT), (x, 58.16), (u, 60.16), (u, CEILING+GAP+.8),
                           (OUT, CEILING+GAP+.8), (OUT, ROOT)])
    p = p.edges('|X').filter(lambda e: close_to(e.Center().z, ROOT)).fillet(1.75)
    p = p.edges('|Z').filter(lambda e: close_to(e.Center().x, OUT)).fillet(1.6)
    return p


@cache
def spring():
    inner = OUT-THICK
    p = box(inner, OUT, -51., -51.+WIDTH, 29.8, ROOT+1.4)
    p = p.edges('|X and <Z').fillet(3.6)
    p = p.edges('|Z').fillet(.68)
    toe = xz(TIP-TIP_WIDTH/2, TIP+TIP_WIDTH/2, [
        (NOSE, 30.6), (inner+.6, 30.6), (inner+.6, 35.8),
        (NOSE, 35.8-(inner+.6-NOSE))])
    toe = toe.edges('|Z').filter(lambda e: close_to(e.Center().x, NOSE)).fillet(.4)
    return p.union(toe)


def saddle():
    """Two closed thumb seats. Keep the PETG skin between thumb and pad."""
    cutter = (cq.Workplane("XY", origin=(0, 0, TOP-1.8))
              .center(0, -39.4).slot2D(36., 8.0).extrude(4.))
    return cutter.union(cq.Workplane("XY", origin=(0, 0, TOP-1.6))
                        .center(0, -28.4).slot2D(28., 5.2).extrude(4.))


@cache
def cover(*, sample=False):
    z = CEILING+GAP
    lid = box(-OUT, OUT, LEAD, TRAIL, z, TOP)
    recess = box(-78.2, 78.2, -48.1, 38.1, z-.2, z+2.3).edges('|Z').fillet(6.2)
    lid = lid.cut(recess)
    p = pair(lid, runner().union(spring())).cut(saddle())
    # One uninterrupted round around each end. Leave full section at the feet.
    p = p.intersect(box(-OUT, OUT, LEAD, TRAIL, 20, 72).edges('|Z').fillet(4.2))
    if sample:
        p = shorten(p, keep_middle=True)
    # Opposed tangent arcs. The two heels carry the guide beyond the back.
    x = (TRIAL_HALF if sample else HALF) - .6
    m = (TRAIL+42.3)/2
    r = (8**2+(TRAIL-m)**2) / (2*(TRAIL-m))
    trim = (cq.Workplane('XY', origin=(0, 0, 50.))
            .moveTo(-x, TRAIL).radiusArc((-x+8, m), r).radiusArc((-x+16, 42.3), -r)
            .lineTo(x-16, 42.3).radiusArc((x-8, m), -r).radiusArc((x, TRAIL), r)
            .lineTo(x, 51.).lineTo(-x, 51.).close().extrude(24))
    p = p.cut(trim)
    p = p.edges('>Z').chamfer(.85)
    p = p.edges().filter(lambda e: close_to(e.Center().z, TOP-.85)).fillet(1.15)
    return p


def bed(base, top, *, pitch):
    lid = top.rotate((0,0,0), (1,0,0), 180).translate((0, pitch, TOP))
    return cq.Assembly(name='slide').add(base, name='well').add(lid, name='cover')


def layout():
    return bed(body(), cover(), pitch=110.)


def shorten(part, *, keep_middle):
    """Replace straight middle spans, retaining the two full sliding ends."""
    # The lid also needs the original thumb rests for an operating test.
    dx = HALF - TRIAL_HALF
    span = 21. if keep_middle else 0.
    right = part.intersect(box(dx+span, 100, -60, 55, -1, 80)).translate((-dx, 0, 0))
    left = right.mirror("YZ")
    if keep_middle:
        return right.union(part.intersect(box(-span, span, -60, 55, -1, 80))).union(left)
    return right.union(left)


def shorten_stroke(part):
    """Omit 44 mm of uniform rail. Keep both seats and the overlap at full opening."""
    d = SHORTEN / 2
    front = part.intersect(box(-50, 50, -60, -17, -1, 80)).translate((0, d, 0))
    rear = part.intersect(box(-50, 50, -17+SHORTEN, 55, -1, 80)).translate((0, -d, 0))
    return front.union(rear)


@cache
def sample_parts():
    base = shorten(body(), keep_middle=False)
    base = base.intersect(box(-90, 90, -60, 55, CROP, 80))
    return shorten_stroke(base), shorten_stroke(cover(sample=True))


def trial():
    base, lid = sample_parts()
    return bed(base.translate((0, 0, -CROP)), lid, pitch=110.-SHORTEN)
