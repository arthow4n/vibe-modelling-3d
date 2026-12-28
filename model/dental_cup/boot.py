"""Lift-out handle and tube guides, plus one crown pad."""

from functools import cache
from math import cos, radians, sin

import cadquery as cq
from cup import D, R, W, box, rounded_wire

from model.tpu_damping_box.l20_standard import CORE, PITCH, SKIN, TIE, TOTAL, floor_void

TOOTH = (-18.3, -1.65)
ORIGIN = (22.0, 7.3)
DX, DY = -1.50, -1.7
BORE = 15.85
TOP = 94.0
OUT = BORE + TOTAL
EDGE = 5.52
FLARE = 0.91
LIFT = 70.0
SPLIT = 66.0
# z above root, bore radius, outer radius. Same sections as seat.py.
HANDLE = [(0, BORE, OUT), (22, 13.9, 15.8), (23.8, 13.9, 15.8), (28, 16.0, 17.55)]
# First 2.4 mm guide the bottom edge down to the annular landing.
SILL = 2.4
TUBE = [
    (0, 17.55, 19.92),
    (4, 17.76, 20.52),
    (10.6, 19.23, 22.13),
    (19.6, 18.55, 21.45),
    (25.6, 17.30, 19.70),
    (27.5, 16.98, 19.32),
    (28, 16.94, 19.3),
    (28.6, 17.04, 19.39),
    (31.5, 18.75, 20.45),
]
ARC = 32
CENTERS = (57, 125, 237, 305)


def centre(z):
    return ORIGIN[0] + DX * z / TOP, ORIGIN[1] + DY * z / TOP


def boundary(z, height=0, margin=0):
    t = EDGE + margin - height * FLARE
    return rounded_wire(W - 2 * t, D - 2 * t, R - t, z)


def chamfered(z=0):
    a = boundary(z)
    b = boundary(z + TOTAL, TOTAL)
    return cq.Workplane(obj=cq.Solid.makeLoft([a, b], True))


def relief(part, margin=0):
    back = box(-32 - margin, -1 + margin, 23.18 - margin, 35, -1, 50)
    front = box(1.45 - margin, 30 + margin, -35, -16.3 + margin, -1, 50)
    return part.cut(back.edges("|Z").fillet(2.4)).cut(front.edges("|Z").fillet(2.6))


@cache
def foot(lid):
    shape = chamfered()
    if not lid:
        shape = relief(shape)
    core = floor_void(W - 2 * EDGE, D - 2 * EDGE)
    limit = cq.Workplane(obj=cq.Solid.extrudeLinear(boundary(0, 0, 4.2), [], (0, 0, TOTAL)))
    if lid:
        # No squeeze required past the four hood catches. Retain the
        # ends, perpendicular to those catches.
        shape = shape.intersect(box(-44, 44, -25.04, 25.04, -1, 3))
        # Keep a solid thumb landing on both edges, so either way around
        # covers the service opening without exposing the air layer.
        for sign in (-1, 1):
            stop = box(21.3, 42, -9.9, 9.9, -1, 3).rotate((0, 0, 0), (0, 0, 1), 90 * (1 - sign))
            limit = limit.cut(stop)
    else:
        limit = relief(limit, 3.4)
    return shape.cut(core.intersect(limit))


def barrel(r, z0, z1):
    x, y = centre(z0)
    return cq.Workplane(
        obj=cq.Solid.extrudeLinear(
            cq.Wire.makeCircle(r, (x, y, z0), (0, 0, 1)),
            [],
            (DX * (z1 - z0) / TOP, DY * (z1 - z0) / TOP, z1 - z0),
        )
    )


def wall_air():
    # Ties at the same pitch, turned around the barrel so each skin
    # prints as a pair of continuous tracks between the tie levels.
    r = BORE + SKIN
    voids = []
    lo = 5.8
    while lo + PITCH < SPLIT - 1.6:
        hi = lo + PITCH - TIE
        voids.append(barrel(r + CORE, lo, hi).cut(barrel(r, lo - 0.1, hi + 0.1)).val())
        lo += PITCH
    return cq.Workplane(obj=cq.Compound.makeCompound(voids))


def shoulder(z, inner, outer):
    x, y = centre(z)

    def p(a, r):
        return cq.Vector(x + r * cos(radians(a)), y + r * sin(radians(a)), z)

    def arc(r):
        return cq.Edge.makeThreePointArc(p(-25, r), p(0, r), p(25, r))

    return cq.Wire.assembleEdges(
        [
            arc(outer),
            cq.Edge.makeLine(p(25, outer), p(25, inner)),
            arc(inner),
            cq.Edge.makeLine(p(-25, inner), p(-25, outer)),
        ]
    )


def guides():
    # Build six separate flutes. Rotate around the inclined centre by
    # constructing each wire in its own horizontal plane.
    flutes = []
    for i in range(6):

        def wire(z, a, b, slot=i):
            h = SPLIT + z
            c = (*centre(h), h)
            return shoulder(h, a, b).rotate(c, (c[0], c[1], h + 1), 42 + slot * 60)

        finger = cq.Workplane(obj=cq.Solid.makeLoft([wire(*row) for row in HANDLE], True))
        finger = finger.edges(">Z").fillet(0.48)
        flutes.append(finger.val())
    return cq.Workplane(obj=cq.Compound.makeCompound(flutes))


def sleeve():
    part = barrel(OUT, TOTAL - 0.2, SPLIT)
    # Keep the initial outgrowth within a layer width of the flared floor.
    limit = cq.Workplane(obj=cq.Solid.makeLoft([boundary(0), boundary(5, 5)], True))
    limit = limit.union(cq.Workplane(obj=cq.Solid.extrudeLinear(boundary(5, 5), [], (0, 0, TOP))))
    part = part.intersect(limit)
    # Shallow centring ramp. A flat 30 mm end adds at most 1.4 mm
    # of height. A smaller or rounded butt sits further down.
    socket = barrel(BORE, TOTAL + 1.4, SPLIT + 1)
    bell = cq.Solid.makeLoft(
        [
            cq.Wire.makeCircle(r, (*centre(z), z), (0, 0, 1))
            for z, r in [(TOTAL - 0.16, 11.8), (TOTAL + 1.4, BORE)]
        ],
        True,
    )
    socket = socket.union(cq.Workplane(obj=bell))
    return part.cut(socket).cut(wall_air()).union(guides())


def stand(count=3, half_width=8.0, peak=33.0):
    """Open under the cap so a rinsed insert can empty on either side."""
    x, y = TOOTH
    z = TOTAL + LIFT
    profile = [
        (14.2, TOTAL - 0.2),
        (16.0, TOTAL - 0.2),
        (16.0, z - 7.5),
        (19.2, z - 1.65),
        (20, z + SILL),
        (17.55, z + SILL),
        (14.1, z),
        (11.2, z),
        (11.2, z - 1.6),
        (14.2, z - 7.5),
    ]
    bell = cq.Workplane("XZ", origin=(x, y, 0)).polyline(profile).close().revolve()
    r = half_width
    h = peak - 1.25 * r
    window = (
        cq.Workplane("XZ", origin=(x, y + 21, 0))
        .polyline([(-r, 0), (r, 0), (r, h), (0, peak), (-r, h)])
        .close()
        .extrude(21)
    )
    # Shorten the unsupported span at the top of each window. A 3.2 mm
    # round there attracted supports inside the post.
    window = window.edges("|Y").filter(lambda e: e.Center().z < h + 1).fillet(3.2)
    window = window.edges("|Y").filter(lambda e: e.Center().z > peak - 0.01).fillet(1.05)
    for i in range(count):
        bell = bell.cut(window.rotate((x, y, 0), (x, y, 1), i * 360 / count))
    return bell


def seat():
    """Relieve the lid and hinge. Guide the tube above the closure."""
    x, y = TOOTH
    base = TOTAL + LIFT + SILL
    _, lo, hi = TUBE[0]
    profile = [(lo, base), (lo, base - 0.16), (hi, base - 0.16)]
    profile.extend((outer, base + z) for z, _, outer in TUBE)
    profile.extend((inner, base + z) for z, inner, _ in TUBE[:0:-1])
    # In the XZ workplane positive revolve goes clockwise from +X.
    tooth = cq.Workplane("XZ", origin=(x, y, 0)).polyline(profile).close().revolve(ARC)
    tooth = tooth.edges(">Z").fillet(0.61).val()
    return cq.Workplane(
        obj=cq.Compound.makeCompound(
            [tooth.rotate((x, y, 0), (x, y, 1), a + ARC / 2) for a in CENTERS]
        )
    )


@cache
def insert():
    return foot(False).union(sleeve()).union(stand()).union(seat())


def layout():
    return cq.Compound.makeCompound([insert().val(), foot(True).val().translate((95, 0, 0))])
