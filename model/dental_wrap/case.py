"""Broad-face dental case, in millimetres. Upright with the face towards -Y.

The two shell blanks lie on opposite faces. X and Y in the print profiles
become X and Z in use. The full perimeter overlaps, including the shoulder.
"""
from functools import cache

import cadquery as cq

from model.tpu_damping_box.l20_standard import TOTAL, floor_void

W, D, H = 104., 50.4, 264.
SEAM, LAP = 4., 5.4
WALL, FACE = 1.12, 1.0
GAP, TONGUE = .28, 1.16
SHELF = WALL + GAP + TONGUE
BRUSH, PASTE = (27., 2.), (-19.5, 2.)
BASE = SHELF + TOTAL
BAND_AT, BAND_H = 138., 24.
FIT, GAUGE, FLANGE = .22, 1.16, 2.35
BUMP = 1.18
RADIUS = 7.6
X = (1, 0, 0)
O = (0, 0, 0)
STEP = 123.


def outline(s, z):
    """Offset arcs with fixed centres. Leave the entire right edge straight."""
    a, r = W/2, 9.0
    b, top = 4., 22.
    z0, outer, inner = 166., 28., 23.
    t = z0+outer
    return (cq.Workplane("XY", origin=(0, 0, z))
        .moveTo(-a+r, s).lineTo(a-r, s).radiusArc((a-s, r), -(r-s))
        .lineTo(a-s, H-top).radiusArc((a-top, H-s), -(top-s))
        .lineTo(b+top, H-s).radiusArc((b+s, H-top), -(top-s))
        .lineTo(b+s, t+inner).radiusArc((b-inner, t-s), inner+s)
        .lineTo(-a+outer, t-s).radiusArc((-a+s, z0), -(outer-s))
        .lineTo(-a+s, r).radiusArc((-a+r, s), -(r-s))
        .close().val())


def slab(s, lo, hi):
    return cq.Workplane(obj=cq.Solid.extrudeLinear(outline(s, lo), [], (0, 0, hi-lo)))


def rounded_base(s, lo, hi, cut, blend):
    """The chamfer carries the bed edge. Soften the transition onto the sides."""
    part = slab(s, lo, hi).faces("<Z").edges().chamfer(cut)
    edge = lo + cut
    return part.edges().filter(lambda e: abs(e.Center().z-edge) < .001
                               and e.BoundingBox().zlen < .001).fillet(blend)


def bead(z):
    """Soft slope up to each hard band stop, rooted in the face wall."""
    a = W/2
    r = 2.60
    barrel = (cq.Workplane("XY", origin=(a+BUMP-r, z, 0))
              .circle(r).extrude(D/2+SEAM-1.).edges(">Z").fillet(1.0))
    shoulder = (cq.Workplane("XZ", origin=(0, z+4, 0))
                .polyline([(a-5, 5), (a-1, 5), (a+BUMP, 8.),
                           (a+2, 9.), (a+2, 33), (a-5, 33)]).close().extrude(8))
    return barrel.intersect(shoulder)


def rib(x, y0, y1, depth, width):
    start = FACE - .2
    rail = (cq.Workplane("XY", origin=(x, (y0+y1)/2, start))
            .slot2D(y1-y0, width, angle=90).extrude(depth-start))
    return rail.faces(">Z").edges().fillet(min(.8, width*.4))


@cache
def blank(back):
    top = D/2 + (-SEAM if back else SEAM)
    shell = rounded_base(0, 0, top, 4.5, 7.6).faces("<Z").edges().fillet(.48)
    if back:
        # Thicken behind the lip first. The inner shoulder grows over 2.4 mm.
        lip = slab(WALL+GAP, top-.1, top+LAP)
        shell = shell.union(lip)
        lo, hi = top-4.8, top-2.4
        hole = rounded_base(WALL, FACE, lo, 3.9, 6.4)
        transition = cq.Solid.makeLoft([outline(WALL, lo), outline(SHELF, hi)], True)
        hole = hole.union(cq.Workplane(obj=transition)).union(slab(SHELF, hi, top+LAP+1))
        shell = shell.cut(hole).faces(">Z").edges().fillet(.35)
        # Separate the lanes. Back the handle below the tentative switch.
        shell = (shell.union(rib(9.55, 39., 113., top+4., 1.95))
                 .union(rib(BRUSH[0], 47., 101., D/2-17.35, 7.8)))
        return rests(shell, True).val()
    for z in [BAND_AT-2.75, BAND_AT+BAND_H+2.75]:
        bump = bead(z)
        shell = shell.union(bump).union(bump.mirror("YZ"))
    hole = rounded_base(WALL, FACE, top+1, 3.9, 6.4)
    return rests(shell.cut(hole).faces(">Z").edges().fillet(.34), False).val()


def rests(shell, back):
    # Limit travel of the loose cup and upper handle with the face on.
    # Measure from the brush axis, 2 mm behind the midplane.
    span = D/2 + (-BRUSH[1] if back else BRUSH[1])
    return (shell.union(rib(BRUSH[0], 7.6, 16., span-18.42, 7.8))
            .union(rib(BRUSH[0], 140., 158., span-15.67, 7.8)))


def upright(back):
    shape = blank(back).rotate(O, X, 90).translate((0, D/2, 0))
    return shape if back else shape.mirror("XZ")


def band_wire(d, z, expand=0.):
    # Parallel offset of the bed bevel. The setback from the square
    # corner grows by (2 - sqrt(2)) times the normal offset.
    a, b = W/2 + d + expand, D/2 + d
    k = 4.5+(2-2**.5)*d
    ring = (cq.Workplane("XY", origin=(0, 0, z))
            .polyline([(-a+k, -b), (a-k, -b), (a, -b+k), (a, b-k),
                       (a-k, b), (-a+k, b), (-a, b-k), (-a, -b+k)]).close().val())
    ring = ring.fillet2D(.48+d, [v for v in ring.Vertices() if abs(v.Y) > b-.01])
    return ring.fillet2D(RADIUS+d, [v for v in ring.Vertices() if abs(v.X) > a-.01])


def tube(d, z0, z1, expand):
    wire = band_wire(d, z0, expand)
    return cq.Workplane(obj=cq.Solid.extrudeLinear(wire, [], (0, 0, z1-z0)))


@cache
def band(expand=0.):
    """Print flange down. In use the ledge takes an upward push from below."""
    out = FIT+GAUGE
    rim = tube(out+FLANGE, 0, 3.15, expand).faces(">Z").edges().fillet(.96)
    base = tube(out, .1, BAND_H, expand)
    bore = tube(FIT, -1, BAND_H+1, expand)
    shell = (rim.union(base).cut(bore).faces("<Z").edges().chamfer(.33)
             .faces(">Z").edges().fillet(.46))
    return shell.val()


def worn(expand=0.):
    return band(expand).rotate(O, X, 180).translate((0, 0, BAND_AT+BAND_H))


@cache
def shoe():
    """One soft part under both articles. The toothpaste seal goes in the open V."""
    x, y = BRUSH
    # The slot can overhang the end by a few mm. Keep the floor on the rear ledge.
    base = (cq.Workplane("XY").box(70., 18., TOTAL, centered=(False, True, False))
            .translate((-42., y, 0)).edges("|Z").fillet(3.))
    cup = (cq.Workplane("XZ", origin=(x, y, 0))
           .polyline([(0, 0), (15.85, 0), (17.7, 2.), (17.7, 17.),
                      (16.55, 17.), (15.7, 14.5), (15.7, TOTAL), (0, TOTAL)])
           .close().revolve().faces(">Z").edges().fillet(.43))
    foot = base.union(cup)
    core = floor_void(82, 17).translate((0, y, 0))
    foot = foot.cut(core)
    for sign in (-1, 1):
        wing = (cq.Workplane("YZ", origin=(-41., y, 0))
                .polyline([(sign*2.7, 1.8), (sign*4.8, 1.8), (sign*8.6, 14),
                           (sign*6.6, 14)])
                .close().extrude(49.6))
        foot = foot.union(wing.faces(">Z").edges().fillet(.75))
    return foot.val()


def installed():
    return shoe().translate((0, 0, SHELF))


def hard_layout():
    return cq.Compound.makeCompound([blank(True), blank(False).translate((STEP, 0, 0))])


def trial():
    """Both production cross sections, with full stops and lip. Open cut ends."""
    lo, hi = BAND_AT-19, BAND_AT+BAND_H+20
    window = (cq.Workplane("XY").box(144, hi-lo, 50, centered=(True, False, False))
              .translate((0, lo, -1)).val())
    return cq.Compound.makeCompound([
        blank(back).intersect(window).translate((i*STEP, -lo, 0))
        for i, back in enumerate((True, False))])
