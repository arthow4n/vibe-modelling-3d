"""L20 hard case. Positive X locks, +Y faces the thumb, Z along the brush (mm)."""
from functools import cache

import cadquery as cq

from light_slide_design import CASE
from m1_design import box, prism, rounded_wire
from rotary_refinement_design import seating_stops

WALL = 1.02
WIDTH, DEPTH = 71.8 + 2*WALL, 48.8 + 2*WALL
FACE = 36.5
Z = CASE.seam - 10
HEIGHT = 11.2
GAP = .25
BORE = (28.6, 35.1)
BACK, FRONT = BORE[0]+GAP, BORE[1]-GAP
EYE = (10., 18.)
SIDE = .55
NOSE = 23.8
TRAVEL = 16.65
TAIL = -17.5
ROOT = 6.85
LEAF = 1.35
DOG = -14.
DOG_WIDTH = 2.
TIP = 26.75
LAND = 27.8
POCKET = 26.35
PARK = .35
RAMP = 1.55
LEAD = .65
SLOT = (-16.5, 7.5)
WINDOW_HALF = 3.8
BEVEL = .55
WEB_CENTERS = tuple(sum(SLOT)/2+offset for offset in (-3.5, 3.5))


def block(x1, x2, y1, y2, z1, z2):
    return box((x1+x2)/2, (y1+y2)/2, (z1+z2)/2, x2-x1, y2-y1, z2-z1)


def profile(points, bottom, height):
    return cq.Workplane('XY', origin=(0, 0, bottom)).polyline(points).close().extrude(height)


def bore(x1, x2, allowance):
    return block(x1, x2, BORE[0]-allowance, BORE[1]+allowance,
                 Z-HEIGHT/2-GAP-allowance, Z+HEIGHT/2+GAP+allowance)


def track():
    # A one-way entry behind the control. The shoulders at either end are
    # square. Only the two inner pocket transitions can cam the leaf forward.
    a = DOG-TRAVEL-DOG_WIDTH/2-PARK
    b = DOG+DOG_WIDTH/2+PARK
    w = DOG_WIDTH+2*PARK
    outline = [(-40, 26), (-36.8, 26), (-34.45, 28.35),
               (a, 28.35), (a, POCKET), (a+w, POCKET),
               (a+w+RAMP, LAND), (b-w-RAMP, LAND), (b-w, POCKET),
               (b, POCKET), (b, BORE[0]), (NOSE+PARK, BORE[0]),
               (NOSE+PARK, BORE[1]), (-40, BORE[1])]
    return profile(outline, Z-HEIGHT/2-GAP, HEIGHT+2*GAP)


def shell_skin(rows, *, lid):
    # The long faces blend toward a common seam width. Grow a hollow
    # wedge outside the original storage wall, closing it at 45 degrees.
    wires = [rounded_wire(WIDTH, DEPTH+extra, 4+WALL, z).translate((0, extra/2, 0))
             for z, extra in rows]
    outer = cq.Workplane(obj=cq.Solid.makeLoft(wires, ruled=True))
    outer = outer.edges('>Z' if lid else '<Z').fillet(2.6)
    return outer


def relief(start, direction, run):
    # Outside skin tracks the sloping surface. Leave solid side webs.
    y = DEPTH/2
    rise = FACE-y
    rows = [(start+direction*t, depth) for t, depth in
            ((run*2.10/rise, .85), (run, rise-1.25), (run+rise-3.1, 1.85))]
    wires = [rounded_wire(66, h, .4, z).translate((0, y+h/2, 0)) for z, h in rows]
    return cq.Workplane(obj=cq.Solid.makeLoft(wires, ruled=True))


@cache
def shells():
    d = CASE
    rise = FACE-DEPTH/2
    body = shell_skin([(0, 0), (113, 0), (144, rise), (d.seam, rise)], lid=False)
    body = body.cut(relief(113, 1, 31))
    body = body.union(prism(71.2, 48.2, 4., d.seam-.5, d.lap+.5))
    rows = ((2., 71.8, 48.8, 4.), (d.seam-6., 71.8, 48.8, 4.),
            (d.seam, 67.2, 44.2, 2.), (d.seam+d.lap+1., 67.2, 44.2, 2.))
    body = body.cut(cq.Workplane(obj=cq.Solid.makeLoft(
        [rounded_wire(w, h, r, z) for z, w, h, r in rows], ruled=True)))
    for stop in seating_stops(d):
        body = body.union(stop)

    foot = Z-HEIGHT/2-4.5
    notch = block(EYE[0]-SIDE, EYE[1]+SIDE, 25.85, FACE+1, foot-.65, d.seam+1)
    window = (block(*SLOT, FRONT-1, FACE+1, Z-WINDOW_HALF, Z+WINDOW_HALF)
              .edges('|Y').fillet(1.7))
    body = body.cut(notch).cut(track()).cut(window)
    mouth = cq.selectors.BoxSelector((-17, FACE-.01, Z-4), (8, FACE+.01, Z+4))
    body = body.edges(mouth).chamfer(BEVEL)
    cap = shell_skin([(d.rim, rise), (186.5, rise), (216.5, 0), (d.length, 0)], lid=True)
    cap = cap.cut(relief(216.5, -1, 30))
    cap = cap.cut(prism(71.2+2*d.guide_clearance, 48.2+2*d.guide_clearance,
                        4+d.guide_clearance, d.rim-1, d.length-d.rim-1))
    eye = (block(*EYE, 26.4, FACE, foot, d.rim+1)
           .edges('<Z').fillet(1.2).cut(bore(EYE[0]-1, EYE[1]+1, .2)))
    return body.clean(), cap.union(eye).clean()


@cache
def bolt():
    bottom = Z-HEIGHT/2
    blank = block(TAIL, NOSE, BACK, FRONT, bottom, bottom+HEIGHT)
    # Rounded slot termination, printed in the bed plane. Shorten the
    # spine's free neighbour to leave a square stop on the spring tip.
    gap = block(TAIL-1, ROOT, BACK+LEAF, 32.55, bottom-1, bottom+HEIGHT+1)
    gap = gap.edges('|Z and >X').fillet(1.)
    blank = blank.cut(gap).cut(block(TAIL-1, DOG-DOG_WIDTH/2, BACK-1, 31,
                                        bottom-1, bottom+HEIGHT+1))
    tooth = block(DOG-DOG_WIDTH/2, DOG+DOG_WIDTH/2, TIP, BACK+.5, bottom, bottom+HEIGHT)
    part = blank.union(tooth).faces('>X').edges().chamfer(LEAD)
    for x in (-6, -3, 0, 3, 6):
        part = part.cut(cq.Workplane('XY', origin=(x, FRONT+.3, bottom-1))
                        .circle(1.1).extrude(HEIGHT+2))
    return part.clean()


def pose(*, travel, lift):
    body, cap = shells()
    return (cq.Assembly(name='inset')
            .add(body, name='body')
            .add(cap.translate((0, 0, lift)), name='lid')
            .add(bolt().translate((-travel, 0, 0)), name='slide'))


def window_web(x):
    """Print-only tie across the flat land, scored at both ends for flush cutters."""
    h = WINDOW_HALF
    side = [(.5, -h), (.5, -h+.4), (1., -h+1.), (1., h-1.), (.5, h-.4), (.5, h)]
    outline = side + [(-u, v) for u, v in reversed(side)]
    return (cq.Workplane('XZ', origin=(x, FACE-BEVEL, Z))
            .polyline(outline).close().extrude(FACE-BEVEL-BORE[1]))


@cache
def print_body():
    """As printed. All operating poses use the flush-trimmed body from shells()."""
    body, _ = shells()
    for x in WEB_CENTERS:
        body = body.union(window_web(x))
    return body.clean()


def layout():
    _, cap = shells()
    body = print_body()
    return (cq.Assembly(name='inset_print')
            .add(body.translate((55, 60, 0)), name='body')
            .add(cap.rotate((0, 0, 0), (1, 0, 0), 180)
                 .translate((150, 60, CASE.length)), name='lid')
            .add(bolt().translate((100, 95, HEIGHT/2-Z)), name='slide'))
