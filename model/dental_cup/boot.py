"""One lift-out handle guide with soft cap seat, plus one crown pad."""

from math import pi
from functools import cache
import cadquery as cq
from model.tpu_damping_box.l20_standard import SKIN, CORE, TOTAL, TIE, PITCH, floor_void
from cup import W, D, R, rounded_wire, box

TOOTH = (-18.0, -1.6)
ORIGIN = (22.0, 7.3)
DX, DY = -1.50, -1.7
BORE = 15.85
TOP = 94.0
OUT = BORE + TOTAL
EDGE = 5.52
FLARE = 0.91
LIFT = 34.0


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
    if not lid:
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
    while lo + PITCH < TOP - 1.6:
        hi = lo + PITCH - TIE
        voids.append(barrel(r + CORE, lo, hi).cut(barrel(r, lo - 0.1, hi + 0.1)).val())
        lo += PITCH
    return cq.Workplane(obj=cq.Compound.makeCompound(voids))


def sleeve():
    part = barrel(OUT, TOTAL - 0.2, TOP)
    # Keep the initial outgrowth within a layer width of the flared floor.
    limit = cq.Workplane(obj=cq.Solid.makeLoft([boundary(0), boundary(5, 5)], True))
    limit = limit.union(cq.Workplane(obj=cq.Solid.extrudeLinear(boundary(5, 5), [], (0, 0, TOP))))
    part = part.intersect(limit)
    part = part.cut(barrel(BORE, 1, TOP + 1))
    rim = part.edges(">Z").filter(lambda e: e.Length() < 2 * pi * (BORE + 0.3))
    return rim.chamfer(1.0).cut(wall_air())


def stand():
    """Open under the cap so a rinsed insert can empty on either side."""
    x, y = TOOTH
    z = TOTAL + LIFT
    profile = [
        (14.2, TOTAL - 0.2),
        (16.0, TOTAL - 0.2),
        (16.0, z - 4.8),
        (18.0, z - 2.0),
        (18.0, z),
        (11.2, z),
        (11.2, z - 1.6),
        (14.2, z - 5.8),
    ]
    bell = cq.Workplane("XZ", origin=(x, y, 0)).polyline(profile).close().revolve()
    window = (
        cq.Workplane("XZ", origin=(x, y + 21, 0))
        .polyline([(-9, 0), (9, 0), (9, 16), (0, 26), (-9, 16)])
        .close()
        .extrude(42)
    )
    return bell.cut(window.edges("|Y").fillet(2.5))


def seat():
    x, y = TOOTH
    profile = [
        (15.8, TOTAL - 0.2),
        (17.9, TOTAL - 0.2),
        (16.65, 8.5),
        (16.65, 10.0),
        (21.0, 15.0),
        (19.0, 15.0),
        (14.55, 10.0),
        (14.55, 8.5),
    ]
    tooth = cq.Workplane("XZ", origin=(x, y, 0)).polyline(profile).close().revolve(45)
    tooth = tooth.edges(">Z").fillet(0.48).translate((0, 0, LIFT))
    return cq.Workplane(
        obj=cq.Compound.makeCompound(
            [tooth.val().rotate((x, y, 0), (x, y, 1), i * 60 + 7.5) for i in range(6)]
        )
    )


@cache
def insert():
    return foot(False).union(sleeve()).union(stand()).union(seat())


def layout():
    return cq.Compound.makeCompound([insert().val(), foot(True).val().translate((95, 0, 0))])
