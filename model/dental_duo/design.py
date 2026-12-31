"""Two independent PETG travel cases. Millimetres, +X towards the bristles.

Geometry is in the packed frame. The printable layouts turn each shell's
broad outside down. Clips and catches are integral. No reference contents
are included in a bed.
"""
from functools import cache
from math import sqrt

import cadquery as cq


L = 264.0
BRUSH_Y, BRUSH_Z = 31.6, 25.2
PASTE_Y, FLOOR = -19.0, 2.2
CLIPS = (-103., -46.)
STOP_Z = 42.8
COVE_W, RAIL_W = 56.2, 57.4  # half-widths
AXIS = (0., 60.9, 25.)
PIVOTS = (-77., 77.)
RAILS = (-86., -6., 102.)
SLIDE = 30.
HOOKS = {'cove': -12., 'rail': 47.}
PARTS = {'cove': ('tray', 'lid', 'pin_left', 'pin_right', 'spacer'),
         'rail': ('tray', 'lid', 'spacer')}
TRAVEL = {'cove': 1.95, 'rail': 1.95}
LOAD = {'cove': 31.95, 'rail': 25.}
ORIGIN = (0., 0., 0.)
X = (1., 0., 0.)


def extent(x0, x1, y0, y1, z0, z1):
    """Solid between corner coordinates."""
    return cq.Workplane('XY', origin=(x0, y0, z0)).box(
        x1-x0, y1-y0, z1-z0, centered=(False, False, False))


def rounded(x0, x1, y0, y1, z0, z1, radii):
    """Counterclockwise, starting with the near left corner."""
    a, b, c, d = radii
    return (cq.Workplane('XY', origin=(0, 0, z0))
            .moveTo(x0+a, y0).lineTo(x1-b, y0).radiusArc((x1, y0+b), -b)
            .lineTo(x1, y1-c).radiusArc((x1-c, y1), -c)
            .lineTo(x0+d, y1).radiusArc((x0, y1-d), -d)
            .lineTo(x0, y0+a).radiusArc((x0+a, y0), -a).close().extrude(z1-z0))


def soft_bottom(blank, lead, radius, z=0.):
    """45 degree first layers, then the generous corner tangent to the wall."""
    first = blank.edges('<Z').chamfer(lead)
    edges = first.edges().filter(lambda e: abs(e.Center().z-z-lead) < 1e-5)
    return edges.fillet(radius)


def section(x, span, yz):
    return (cq.Workplane('YZ', origin=(x, 0, 0)).polyline(yz)
            .close().extrude(span))


def erect(x, span, yz, edge=0.):
    piece = section(x-span/2, span, yz)
    return piece.edges('|X').fillet(edge) if edge else piece


def joined(first, *rest):
    """One exact boolean for a batch of non-overlapping additions."""
    return first.union(cq.Compound.makeCompound([w.val() for w in rest]))


def perforate(part, rail):
    if rail:
        slots = [cq.Workplane('XY', origin=(101, y, 47)).slot2D(d, 3.2, 0).extrude(8)
                 for y, d in ((25.6, 25), (31.6, 32), (37.6, 25))]
    else:
        slots = [cq.Workplane('XY', origin=(101+6*i, BRUSH_Y, 46))
                 .slot2D(25-3*i*i, 3.2, 76).extrude(7) for i in range(-2, 3)]
    return part.cut(cq.Compound.makeCompound([s.val() for s in slots]))


def nest(x):
    """Two independent long jaws, rising straight from the broad floor.

    The V touches a centred 27 mm handle. Two flares guide insertion. The
    narrowest theoretical width before rounding the mouth is 25.4 mm.
    """
    centre = BRUSH_Y
    foot = BRUSH_Z-13.5*sqrt(1.25)
    saddle = erect(x, 11., [(centre-10.5, 2.), (centre+10.5, 2.),
                             (centre+10.5, foot+5.25), (centre, foot),
                             (centre-10.5, foot+5.25)], .65)
    # The first, lower throat needed 1.89 mm of continuing deflection
    # per jaw on a 30 mm handle. Let the mouth close above that chord.
    jaw = [(15.30, 2.), (15.30, 30.3), (12.7, 35.65), (14.7, 38.40),
           (15.9, 37.5), (14.38, 35.45), (16.80, 30.6), (16.80, 2.)]
    return [saddle, *(erect(x, 9., [(centre+sign*y, z) for y, z in jaw], .40)
                      for sign in (-1, 1))]


def partition():
    # Keep a generous thumb scallop between the two seats. Continue the
    # divider to the very end of the tube, even with the insert removed.
    return (cq.Workplane('XZ', origin=(0, 12.95, 0))
            .moveTo(-121., 2).lineTo(122, 2).lineTo(122, 16)
            .radiusArc((116, 22), -6).lineTo(-52., 22.)
            .threePointArc((-63., 19.), (-75., 16.))
            .threePointArc((-87., 19.), (-98., 22.))
            .lineTo(-115., 22.).radiusArc((-121., 16.), -6.)
            .close().extrude(1.6))


def furnishings():
    ends = [extent(x, x+2.0, -42., 6., 2., 25.).edges('|Z').fillet(.82)
            .edges('>Z').fillet(.65) for x in (-116.8, 86.9)]
    # Shoulder posts are distinct from the bristle volume. They face the
    # handle, with a 17.6 mm passage through to the separate head bay.
    posts = [extent(38.45, 42.8, y0, y1, 2., 29.)
             .edges('|Z').fillet(1.55).edges('>Z').fillet(.75)
             for y0, y1 in [(15.5, BRUSH_Y-8.8), (BRUSH_Y+8.8, 47.7)]]
    # The low Rail pan is below the seated handle. It needs the same
    # positive butt stop as the hinged tray, even with its hood removed.
    heel = extent(-129.4, -128.25, 22., 41., 2., 26.).edges('|Z').fillet(.48)
    return [partition(), heel, *ends, *posts,
            *(part for x in CLIPS for part in nest(x))]


@cache
def spacer():
    """Large open loop between the cap and far stop, removable to clean."""
    outside = rounded(47.2, 86.35, -47., 10., FLOOR, 31.4, [10.]*4)
    void = rounded(49., 84.55, -45.2, 8.2, 0., 34., [8.2]*4)
    return outside.cut(void).edges('>Z').fillet(.75)


def spring_shift(travel, load_height, z):
    """Prescribed point-loaded beam shape, not a force prediction."""
    u = max(0., z-FLOOR)/(load_height-FLOOR)
    return travel*(u*u*(3.-u)/2. if u <= 1. else 1.+1.5*(u-1.))


def leaf(variant, *, pressed=False):
    """Release window is in the other piece. The leaf bends inwards."""
    x = HOOKS[variant]
    if variant == 'cove':
        # Grow outwards from a central ramp. The outer shoulders stay
        # square across Y to catch on the two sides of the window.
        stem = [(-53.05, 2.), (-53.85, 3.25), (-53.85, 39.9),
                (-52.25, 39.9), (-52.25, 3.25), (-51.45, 2.)]
        barb = [(-53.60, 28.35), (-55.80, 31.35),
                (-55.80, 36.8), (-53.60, 39.9)]
    elif variant == 'rail':
        # The right edge of this boss blocks translation, not upward peel.
        stem = [(-54.35, 2.), (-54.35, 32.6), (-52.75, 32.6), (-52.75, 2.)]
        barb = [(-54.15, 21.9), (-57.10, 25.), (-57.10, 28.), (-54.15, 32.6)]
    else:
        raise ValueError(variant)
    if pressed:
        # Draw the displaced centreline at 2 mm stations for an independent
        # clearance screen. The pad is integral, with no free sliding pieces.
        def displace(points):
            out = []
            for (y, z), (b, h) in zip(points, points[1:]+points[:1]):
                n = max(1, round(abs(h-z)/2.))
                for i in range(n):
                    at = z+(h-z)*i/n
                    out.append((y+(b-y)*i/n+spring_shift(
                        TRAVEL[variant], LOAD[variant], at), at))
            return out
        stem = displace(stem)
        barb = displace(barb)
    spring = erect(x, 19.8, stem).edges('>Z').fillet(.45)
    pad = erect(x, 16.8, barb)
    if variant == 'cove':
        wings = (cq.Workplane('XZ', origin=(x, -46., 0))
                 .polyline([(-9., 33.90), (-2., 28.65), (2., 28.65),
                            (9., 33.90), (9., 42.), (-9., 42.)]).close().extrude(12.))
        pad = pad.intersect(wings)
    return spring.union(pad)


def cove_blank():
    # Sharper rear corners clear a rotating 15 × 25 head gauge right
    # up to its forward stop. Keep the wide sweep on the tube side.
    corners = [22., 54., 15.5, 15.5]
    a = soft_bottom(rounded(-132, 132, -COVE_W, COVE_W, 0, 24.9, corners), 5., 11.)
    b = soft_bottom(rounded(-130.2, 130.2, -54.4, 54.4, FLOOR, 27,
                             [r-1.8 for r in corners]), 3.8, 8.7, FLOOR)
    return a.cut(b).edges('>Z').fillet(.55)


def eye(x, length):
    """Ramped ear and peaked horizontal bore. This side prints upright."""
    y, z = AXIS[1:]
    r = 4.2
    dy = r/sqrt(2.)
    lug = (cq.Workplane('YZ', origin=(x, 0, 0))
           .moveTo(y-6.1, z-6.1-2*dy).lineTo(y+dy, z-dy)
           .threePointArc((y+r, z), (y, z+r))
           .threePointArc((y-dy, z+dy), (y-r, z))
           .lineTo(y-6.1, z-.85).close().extrude(length))
    bore = (cq.Workplane('YZ', origin=(x-.2, y, z))
            .moveTo(-1.47, 1.47).threePointArc((0, -2.08), (1.47, 1.47))
            .lineTo(0, 2.94).close().extrude(length+.4))
    return lug.cut(bore)


def lip():
    # Curved ledge from which to lift while the opposite thumb releases.
    grip = rounded(35., 79., -60.7, -54.6, 25.35, 31.2, [5., 5., .6, .6])
    taper = section(33., 48., [(-62., 26.), (-55.8, 31.35), (-62., 32.)])
    return grip.cut(taper).edges('<Z').fillet(.55)


def drained(base):
    holes = [cq.Workplane('XY', origin=(x, BRUSH_Y, -1.))
             .slot2D(14., 3., 90.).extrude(5.) for x in (100., 106., 112.)]
    return base.cut(cq.Compound.makeCompound([w.val() for w in holes]))


def cove_tray(*, pressed=False):
    ears = [eye(x+dx, 7.) for x in PIVOTS for dx in (-14., 7.)]
    return joined(drained(cove_blank()), *furnishings(), *ears, leaf('cove', pressed=pressed)).clean()


def release_window(x, half, edge, centre, top):
    """Cover prints upside down. Ramp from each side to the centre."""
    outline = [(x-half, edge), (x-.25, centre), (x+.25, centre),
               (x+half, edge), (x+half, top), (x-half, top)]
    return (cq.Workplane('XZ', origin=(0, -51., 0)).polyline(outline)
            .close().extrude(9.).edges('|Y').fillet(.70))


def keep_handle(lid, inside):
    """Stop the rising handle before its centre crosses the narrow mouth.

    The broad lands grow from the roof in the print direction. Neither
    touches a seated 30 mm gauge. Both are well behind the button band.
    """
    pads = [rounded(x-7., x+7., BRUSH_Y-6., BRUSH_Y+6., STOP_Z, inside+.4, [4.5]*4)
            .edges('<Z').fillet(.8) for x in CLIPS]
    return joined(lid, *pads).clean()


def cove_lid(*, stops=True):
    low = joined(cove_blank(), *(eye(x-6.55, 13.1) for x in PIVOTS))
    lid = low.mirror('XY', (0., 0., 25.))
    opening = release_window(HOOKS['cove'], 9.7, 33.65, 26.15, 42.8)
    cover = perforate(lid.cut(opening).union(lip()), False).clean()
    return keep_handle(cover, 50.-FLOOR) if stops else cover


@cache
def printed_pin():
    """Split barb snaps through two outer ears and the centre knuckle."""
    pin = (cq.Workplane('XZ')
           .polyline([(0, 0), (3.15, 0), (3.15, 1.55), (1.80, 1.55),
                      (1.80, 30.05), (2.40, 30.05), (2.40, 30.55),
                      (1.65, 32.0), (0., 32.)])
           .close().revolve(360., (0., 0.), (0., 1.)))
    slot = extent(-.55, .55, -3., 3., 18., 33.)
    # Split across X. A round barb still spans 4.67 mm across the
    # slit when squeezed. Two flats let each side retreat through a
    # 4.16 mm bore while leaving a positive shoulder after recovery.
    flats = [extent(-3., 3., a, b, 29.8, 33.)
             for a, b in ((-3., -1.10), (1.10, 3.))]
    return pin.cut(slot).cut(cq.Compound.makeCompound([w.val() for w in flats]))


def pin(sign):
    return (printed_pin().rotate(ORIGIN, (0., 1., 0.), -90.*sign)
            .translate((sign*(77.+15.8), AXIS[1], AXIS[2])))


def rail_pan():
    foot = rounded(-132., 132., -RAIL_W, RAIL_W, 0., 11.4, [9.5]*4)
    outer = soft_bottom(foot, 3.2, 4.6)
    # Support the long rails on a solid base. Keep the footing below their
    # engagement face continuous.
    # Give the lower edge of the rolling head room above the pan.
    cavity = rounded(-128.3, 129.2, -51., 51., FLOOR, 13., [3.4]*4)
    pan = drained(outer.cut(cavity.edges('<Z').fillet(1.1)))
    return pan.edges('>Z').fillet(.45)


def rail_wall(side):
    y = side*51.85
    long = extent(-127., 130., y-.85, y+.85, 11., 23.6)
    if side == -1:
        long = long.cut(extent(35.9, 58.1, -54., -50., 9., 25.))
    teeth = [section(x-10.0, 20.0, [(side*a, b) for a, b in
              [(52.1, 16.6), (55.15, 19.65), (55.15, 22.5), (52.1, 22.5)]]) for x in RAILS]
    return joined(long, *teeth)


def rail_tray(*, pressed=False):
    pan = rail_pan()
    # Relieve the full leaf to the floor. Keep the outside apron below it.
    pan = pan.cut(extent(35.9, 58.1, -55., -50., FLOOR, 13.))
    collar = rounded(90.5, 130.3, -42.2, 4.2, 2., 51.4, [17., 2., 2., 17.])
    end = extent(129.6, 132., -57.0, 57.0, 7., 51.4).edges('|X').fillet(7.5)
    end = end.edges('>X').fillet(1.)
    tray = (pan.union(rail_wall(1)).union(rail_wall(-1))
            .union(collar).union(end))
    finger = rounded(94.2, 124.4, -39.5, 1.5, -1., 54., [14.5]*4)
    tray = tray.cut(finger)
    tray = tray.edges('>Z').filter(
        lambda e: e.BoundingBox().xmin >= 94.1 and e.BoundingBox().xmax <= 124.5
        and e.BoundingBox().ymin >= -39.6 and e.BoundingBox().ymax <= 1.6).fillet(.85)
    return joined(tray, *furnishings(), leaf('rail', pressed=pressed)).clean()


def rail_lid(*, stops=True):
    # Make the dome on its outside face, then invert it in the packed view.
    outer = rounded(-132., 142., -57.4, 57.4, 0., 40.2, [9.5]*4)
    outside = soft_bottom(outer, 4.8, 10.2)
    inner = rounded(-130.2, 141., -55.6, 55.6, FLOOR, 43., [7.7]*4)
    hood = outside.cut(soft_bottom(inner, 3.6, 7.8, FLOOR))
    hood = hood.cut(extent(129.15, 145., -60., 60., -1., 43.))
    hood = hood.mirror('XY', (0., 0., 26.))
    # A scallop frees the handle as the cover moves left.
    scoop = rounded(89.45, 148., -43.2, 5.2, 44., 56., [18., 1., 1., 18.])
    hood = hood.cut(scoop)
    port = release_window(46.675, 9.475, 21.35, 13.95, 33.6)
    hood = hood.cut(port)
    grooves = [cq.Workplane('YZ', origin=(-112., side*57.95, z))
               .circle(1.08).extrude(225.) for z in (29., 33., 37., 41.) for side in (-1, 1)]
    # Shorten the lines by the thumb to keep a solid frame around the button.
    grooves[0] = cq.Workplane('YZ', origin=(-112., -57.95, 29.)).circle(1.08).extrude(138.)
    grooves[2] = cq.Workplane('YZ', origin=(-112., -57.95, 33.)).circle(1.08).extrude(138.)
    hood = hood.cut(cq.Compound.makeCompound([g.val() for g in grooves]))
    teeth = [section(x-10., 20., [(side*a, b) for a, b in
             [(56.1, 12.5), (53.15, 12.5), (53.15, 17.2), (56.1, 20.15)]]) for x in RAILS for side in (-1, 1)]
    cover = joined(perforate(hood, True), *teeth).clean()
    return keep_handle(cover, 52.-FLOOR) if stops else cover


@cache
def body(variant, key):
    """One rigid part. A wrong name must never select the other case."""
    if variant not in PARTS or key not in PARTS[variant]:
        raise ValueError((variant, key))
    functions = {('cove', 'lid'): cove_lid, ('cove', 'tray'): cove_tray,
                 ('rail', 'lid'): rail_lid, ('rail', 'tray'): rail_tray}
    if key == 'spacer':
        result = spacer()
    elif key in ('pin_left', 'pin_right'):
        result = pin(-1 if key == 'pin_left' else 1)
    else:
        result = functions[variant, key]()
    if len(result.solids().vals()) != 1 or not result.val().isValid():
        raise ValueError(f'Check {variant} {key} connectivity')
    return result.val()


def swung(lid, degrees):
    return lid.rotate(AXIS, (1., *AXIS[1:]), -degrees)


def lid_pose(variant, slide, rise):
    if variant == 'cove':
        if slide:
            raise ValueError('Hinged cover does not translate')
        return swung(body(variant, 'lid'), rise)
    return body(variant, 'lid').translate((-slide, 0., rise))
