"""Travel stand. Millimetres, assembly vertical, front at negative Y."""

from functools import cache

import cadquery as cq
from model.dental_travel_case.m1_design import rounded_wire

W, D, R, H = 86.0, 60.0, 19.0, 265.0
WALL, FLOOR = 1.28, 1.6
SEAM, RIM, SEAT = 89.0, 119.0, 0.2
PLAY = 0.22
LAP = WALL + PLAY
KEY = 15.75
ROOT, PRESS, FORK, TIP = 29.0, 69.0, 96.0, 112.6
STEM, EAR, JAW, OUTER = 3.8, 8.8, 4.6, 11.05
SLOPE, LASH, RAKE = 1.35, 0.76, 0.11
# Distances in from the front plane of the case.
FACE, RAIL, BACK = 1.95, 4.16, 5.15
SPRING, SPINE = 3.2, 1.75
FILLET = 9.0


def prism(z, height, inset=0):
    return cq.Workplane(
        obj=cq.Solid.extrudeLinear(
            rounded_wire(W - 2 * inset, D - 2 * inset, R - inset, z), [], (0, 0, height)
        )
    )


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def side(points, half):
    return (
        cq.Workplane("YZ", origin=(KEY - half, -D / 2, 0))
        .polyline(points)
        .close()
        .extrude(2 * half)
    )


def end(z, length):
    """Large end round with a 45 degree printable foot, in print coordinates."""
    ring = prism(z, length).edges("<Z").chamfer(4.5)
    ring = ring.edges(cq.selectors.BoxSelector((-80, -80, z + 4.49), (80, 80, z + 4.51))).fillet(
        FILLET
    )
    return ring.edges("<Z").fillet(0.48)


def rounded_void(z, height):
    # Follow the outer end, leaving a broad seating face for the insert.
    hole = prism(z, height, WALL).edges("<Z").chamfer(3.62)
    return hole.edges(cq.selectors.BoxSelector((-80, -80, z + 3.61), (80, 80, z + 3.63))).fillet(
        7.6
    )


def keepers_for_lining(length, lid=False):
    """Short cams at the heel retain the wide pliable foot. Bed coordinates."""
    parts = []

    def lip(radius, width):
        return (
            cq.Workplane("YZ", origin=(-width / 2, 0, 0))
            .polyline(
                [
                    (radius - 1, 2.1),
                    (radius - 2.5, 2.1),
                    (radius - 3.2, 3.8),
                    (radius - 4.45, 5.25),
                    (radius - 4.45, 5.65),
                    (radius - 1, 9.65),
                ]
            )
            .close()
            .extrude(width)
        )

    if lid:
        for i in [0, 180]:
            parts.append(lip(W / 2, 14).rotate((0, 0, 0), (0, 0, 1), i + 90))
    else:
        parts.append(lip(W / 2, 13).rotate((0, 0, 0), (0, 0, 1), 90))
        parts.append(lip(D / 2, 11).translate((8.5, 0, 0)))
        parts.append(lip(D / 2, 11).rotate((0, 0, 0), (0, 0, 1), 180).translate((-12, 0, 0)))
    build = end(0, length)
    return cq.Workplane(obj=cq.Compound.makeCompound([p.val() for p in parts])).intersect(build)


def pitched(points, a, b):
    # Small draw-in on the bearing faces. Under a pull the head is
    # supported by the inside of the hood instead of bending inwards.
    path = [(KEY + x, -D / 2 + a, z + RAKE * (a - FACE)) for x, z in points]
    wire = cq.Wire.makePolygon(path, close=True)
    return cq.Workplane(obj=cq.Solid.extrudeLinear(wire, [], (0, b - a, RAKE * (b - a))))


def latch():
    """Both shoulders grow from the stem. One rounded pad on the front."""
    half = 10.4
    section = [
        (-half, ROOT - 3),
        (half, ROOT - 3),
        (half, 86.9),
        (STEM, 88.45),
        (STEM, FORK),
        (EAR, FORK + SLOPE * (EAR - STEM)),
        (EAR, TIP + 2),
        (-EAR, TIP + 2),
        (-EAR, FORK + SLOPE * (EAR - STEM)),
        (-STEM, FORK),
        (-STEM, 88.45),
        (-half, 86.9),
    ]
    side_view = [
        (SPINE - SPRING / 2, ROOT - 3),
        (SPINE + SPRING / 2, ROOT - 3),
        (SPINE + SPRING / 2, 73),
        (BACK, 84),
        (BACK, 105.6),
        (6.45, 111.25),
        (6.45, TIP),
        (4.91, TIP),
        (FACE, 105.4),
        (FACE, 88.25),
        (0.05, 86.35),
        (0.05, 54),
        (SPINE - SPRING / 2, 51),
    ]
    leaf = pitched(section, -1, 7).intersect(side(side_view, 12))
    leaf = leaf.edges(">Z").fillet(0.67)
    leaf = leaf.edges("|Z and <Y").fillet(1.05)
    # The tactile lines rise 0.49 mm above the front plane.
    for i, half in [(-1, 5), (0, 7), (1, 5)]:
        z = PRESS + 3.1 * i
        bead = side([(0.32, z - 1.1), (-0.49, z - 0.36), (-0.49, z + 0.36), (0.32, z + 1.1)], half)
        leaf = leaf.union(bead.edges("<Y").fillet(0.32))
    return leaf


def keeper():
    """The two sides are identical, so there is no wrong way round."""
    inner = FORK + SLOPE * (JAW - STEM) - LASH
    high = FORK + SLOPE * (9.6 - STEM) - LASH
    bottom = SEAM + SEAT
    parts = []
    for sign in (-1, 1):
        outline = [
            (JAW, bottom - 1),
            (OUTER, bottom - 1),
            (OUTER, high + 5.5),
            (9.6, high + 5.5),
            (9.6, high),
            (JAW, inner),
        ]
        lip = pitched([(sign * x, z) for x, z in outline], 1.0, RAIL)
        lip = lip.intersect(
            side(
                [
                    (0.5, bottom),
                    (RAIL - 0.7, bottom),
                    (RAIL + 0.5, bottom + 1.2),
                    (RAIL + 0.5, high + 0.6),
                    (0.5, high + 5.2),
                ],
                12,
            )
        )
        parts.append(lip)
    return parts[0].union(parts[1])


@cache
def blank():
    base = end(0, SEAM).edges(">Z").fillet(0.45)
    base = base.union(prism(SEAM - 1, RIM - SEAM + 1, LAP).edges(">Z").chamfer(0.67))
    rise = SEAM - 4.4
    hole = rounded_void(FLOOR, rise - FLOOR)
    shoulder = cq.Solid.makeLoft(
        [
            rounded_wire(W - 2 * t, D - 2 * t, R - t, z)
            for t, z in ((WALL, rise), (LAP + WALL, rise + 3))
        ],
        True,
    )
    void = hole.union(cq.Workplane(obj=shoulder)).union(
        prism(rise + 3, RIM + 2 - rise - 3, LAP + WALL)
    )
    return base.cut(void).union(keepers_for_lining(SEAM))


def shroud(cavity=False):
    """The moving leaf is outside the contents compartment."""
    wall = 0 if cavity else 1.36
    start = ROOT if cavity else ROOT - 12
    raw = box(
        KEY - 11.65 - wall,
        KEY + 11.65 + wall,
        -D / 2 + (-1 if cavity else 0.75),
        -D / 2 + 11.8 + wall,
        start,
        RIM + (1 if cavity else 0),
    )
    path = [
        (-2, start),
        (6.05 + wall, start),
        (6.88 + wall, 78),
        (8.62 + wall, 86),
        (11.55 + wall, 112),
        (11.55 + wall, RIM + 2),
        (-2, RIM + 2),
    ]
    part = raw.intersect(side(path, 15))
    if cavity:
        return part.edges(
            cq.selectors.BoxSelector((0, -25, ROOT - 0.05), (32, -20, ROOT + 0.05))
        ).fillet(1.0)
    # Merge into the ordinary wall without a floating shelf.
    part = (
        part.edges().filter(lambda e: e.Center().y > -24 and e.BoundingBox().zlen > 1).fillet(1.92)
    )
    return part.intersect(side([(-1, 14), (15, 34), (15, RIM + 1), (-1, RIM + 1)], 15)).intersect(
        prism(0, SEAM).union(prism(SEAM, RIM - SEAM + 0.2, LAP))
    )


def body(weld=True):
    base = blank().union(shroud()).cut(shroud(True))
    # Back relief for the second pair of catches. No control on this side.
    relief = box(KEY - 11.65, KEY + 11.65, -D / 2 - 1, -D / 2 + RAIL + 0.45, SEAM, RIM + 1).rotate(
        (0, 0, 0), (0, 0, 1), 180
    )
    land = box(KEY - 12.8, KEY + 12.8, -D / 2 + 1.0, -D / 2 + RAIL + 1.75, SEAM - 10, RIM)
    land = land.intersect(side([(0, SEAM - 10), (6, SEAM - 1), (6, RIM + 1), (0, RIM + 1)], 14))
    land = land.intersect(prism(0, SEAM).union(prism(SEAM, RIM - SEAM + 0.2, LAP)))
    base = base.union(land.rotate((0, 0, 0), (0, 0, 1), 180)).cut(relief)
    # Soften the edges a thumb passes on the way in, especially at a tilt.
    sides = base.edges("|Z").filter(
        lambda e: (
            abs(e.Length() - (SEAM - ROOT - 0.45)) < 0.1 and e.Center().y < -28 and e.Center().x > 0
        )
    )
    base = sides.fillet(0.32)
    # Both sides of the short cup remain touch surfaces with the lid off.
    base = base.edges(">Z").fillet(0.24)
    if not weld:
        return base
    joined = base.union(latch())
    # Continuous radius across the rear of the spring root.
    return (
        joined.edges()
        .filter(
            lambda e: (
                abs(e.Center().z - ROOT) < 0.001
                and abs(e.Center().y + D / 2 - SPINE - SPRING / 2) < 0.001
                and e.Length() > 18
            )
        )
        .fillet(1.18)
    )


@cache
def hood():
    # Build as printed. Both long edges fit the release.
    length = H - SEAM - SEAT
    shell = end(0, length).edges(">Z").fillet(0.54).cut(rounded_void(FLOOR, length))
    # One small service opening, backed by the liner. Push close to a
    # retaining lip so the opposite edge can pivot, then tip out the pad.
    port = cq.Workplane("XY").center(28, 0).slot2D(15, 10, 90).extrude(FLOOR + 1)
    shell = shell.cut(port)
    edges = shell.edges().filter(
        lambda e: (
            abs(e.Center().y) < 9
            and 21 < e.Center().x < 35
            and (abs(e.Center().z) < 0.001 or abs(e.Center().z - FLOOR) < 0.001)
        )
    )
    shell = edges.chamfer(0.42)
    shell = (
        shell.union(keepers_for_lining(length, True))
        .rotate((0, 0, 0), (1, 0, 0), 180)
        .translate((0, 0, H))
    )
    lands = keeper()
    return shell.union(lands).union(lands.rotate((0, 0, 0), (0, 0, 1), 180))


def layout():
    lid = hood().rotate((0, 0, 0), (1, 0, 0), 180).translate((98, 0, H))
    return cq.Compound.makeCompound([body().val(), lid.val()])
