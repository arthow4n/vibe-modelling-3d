"""A two-thumb sunglasses case. Millimetres, shut, long axis X, front at −Y.

The same rounded blank and lip serve both halves. Pivots, stops and a
self-centring clasp sit outside the interior of the printed E case.
"""

from functools import cache
from math import sqrt

import cadquery as cq

WIDTH, DEPTH, HEIGHT = 164, 84, 69
WALL, CORNER = 3, 10
SEAM = HEIGHT / 2
PIVOT = 45.8
BARREL, CONE = 3.45, 2.25
AXIAL, RADIAL = 0.20, 0.25
HINGES = (-49, 49)
STOP_DISTANCE = 16.9  # inboard of the hinge, including on the test piece
TIP_HEIGHT, TIP_OFFSET = 4.18, 3.57
ROOT, STEM, TINE, THICKNESS = 9.9, 4.65, 3.38, 3.62
BLADE_RADIUS, NOSE_RADIUS = 0.84, 0.77
FINGER_POINTS = [
    (STEM, ROOT - 1),
    (STEM + TINE, ROOT - 1),
    (STEM + TINE, 33.949),
    (5.07, 33.949),
    (2.69, 31.1),
    (STEM, 29.1361),
]
KEY_EDGE = [(2.44, 37), (2.44, 31.1805), (4.31, 29.3068), (2.81, 25.1516)]
POCKET_FRONT, BLADE_FRONT = -45.14, -44.04


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def lip():
    """Taper into the wall at one end. Roll the other end under the thumb."""
    z = SEAM - 0.22
    bottom = 4.92
    plate = (
        cq.Workplane("XZ", origin=(0, -40.12, 0))
        .moveTo(-69, z)
        .lineTo(23.62, z)
        .bezier([(23.62, bottom + 4), (19, bottom), (7, bottom)], includeCurrent=True)
        .lineTo(-7, bottom)
        .bezier([(-34, bottom), (-53, 16.9), (-69, z)], includeCurrent=True)
        .close()
        .extrude(6.6)
    )
    plate = plate.faces("<Y").edges().filter(lambda e: e.Center().z < 34).chamfer(5.09)
    plate = plate.faces("<Y").edges().filter(lambda e: e.Center().z < 34).fillet(3.2)

    def edge(x, r, dz):
        front = -46.72
        top = z - dz
        return (
            cq.Workplane("YZ", origin=(x, 0, 0))
            .moveTo(front - 5, z + 4)
            .lineTo(front + 12, z + 4)
            .lineTo(front + 12, top)
            .lineTo(front + r, top)
            .threePointArc((front + r - r / sqrt(2), top - r + r / sqrt(2)), (front, top - r))
            .lineTo(front, top - 6)
            .lineTo(front - 5, top - 6)
            .close()
            .wire()
            .val()
        )

    # Fall outward by 0.21 mm/mm so the thumb can wrap over the round.
    # Return to a small radius where the pocket needs its full thickness.
    pts = [(-81, 3.83, 0.21 * 58), (-23, 3.83, 0), (-12.2, 0.87, 0), (29, 0.87, 0)]
    cut = cq.Solid.makeLoft([edge(*args) for args in pts], ruled=True)
    return plate.intersect(box(-76, 30, -49, -40, 2, z)).cut(cut)


@cache
def blank():
    x, y = WIDTH / 2, DEPTH / 2
    part = box(-x, x, -y, y, 0, SEAM).edges("|Z").fillet(CORNER).edges("<Z").chamfer(2.24)
    part = (
        part.edges(cq.selectors.BoxSelector((-83, -43, 2.22), (83, 43, 2.26)))
        .fillet(6.11)
        .edges("<Z")
        .fillet(0.6)
    )
    inner = (
        box(-x + WALL, x - WALL, -y + WALL, y - WALL, WALL, SEAM + 2.5)
        .edges("|Z")
        .fillet(CORNER - WALL)
    )
    return part.cut(inner).edges(">Z").fillet(0.56).union(lip())


def barrel(x, length):
    v = BARREL / sqrt(2)
    root = 40
    return (
        cq.Workplane("YZ", origin=(x, 0, 0))
        .moveTo(root, SEAM - sqrt(2) * BARREL - (PIVOT - root))
        .lineTo(PIVOT + v, SEAM - v)
        .threePointArc((PIVOT + BARREL, SEAM), (PIVOT, SEAM + BARREL))
        .threePointArc((PIVOT - v, SEAM + v), (PIVOT - BARREL, SEAM))
        .lineTo(root, SEAM)
        .close()
        .extrude(length)
    )


def cone(x, radius, direction):
    # Blunt ends, as on E. Equal radial gap at fixed X along both tapers.
    return cq.Workplane(
        obj=cq.Solid.makeCone(radius, 0.18, radius - 0.18, (x, PIVOT, SEAM), (direction, 0, 0))
    )


def hinge(x):
    """Body gets the socket, lid gets both ears."""
    spacing = 3.82
    foot = 9.85
    ends = barrel(x - foot, foot - spacing).union(barrel(x + spacing, foot - spacing))
    middle = barrel(x - spacing + AXIAL, 2 * (spacing - AXIAL))
    for sign in (-1, 1):
        start = x + sign * spacing
        ends = ends.union(cone(start, CONE, -sign))
        middle = middle.cut(cone(start, CONE + RADIAL, -sign))
    return middle, ends.mirror("XY", (0, 0, SEAM))


def stop(x):
    """Rounded cam. Sloped inside face leaves only one crest for the rim."""
    y = PIVOT + TIP_OFFSET
    z = SEAM + TIP_HEIGHT
    t, r = 2.4, 0.65
    d = r / sqrt(2)
    inner = z - t + 2 * d
    p = (
        cq.Workplane("YZ", origin=(x - 6, 0, 0))
        .moveTo(40.85, 5.10)
        .lineTo(y, 14.22)
        .lineTo(y, z - r)
        .threePointArc((y - r, z), (y - r - d, z - r + d))
        .lineTo(y - t, inner)
        .lineTo(y - t, 14.28)
        .lineTo(40.85, 14.28)
        .close()
        .extrude(12)
    )
    for height, radius in [(14.28, 1.37), (14.22, 3.72), (inner, 0.75)]:
        p = (
            p.edges("|X")
            .filter(
                lambda e, height=height: abs(e.Center().z - height) < 0.001 and e.Center().y > 43
            )
            .fillet(radius)
        )
    return p.edges("|Z").filter(lambda e: e.Center().y > 44).fillet(0.5)


def finger():
    p = cq.Workplane("XZ", origin=(0, -40.94, 0)).polyline(FINGER_POINTS).close().extrude(THICKNESS)
    return p.edges("|Y").filter(lambda e: e.Center().z > 26).fillet(NOSE_RADIUS)


def clasp(body):
    pocket = box(-10.2, 10.2, POCKET_FRONT, -40.36, ROOT, 39).edges("|Z").fillet(0.8)
    spring = finger()
    joined = body.cut(pocket).union(spring).union(spring.mirror("YZ"))
    return (
        joined.edges("|Y")
        .filter(lambda e: abs(e.Center().z - ROOT) < 0.001 and abs(e.Center().x) < 9)
        .fillet(1.17)
    )


def key():
    pts = [(-x, z) for x, z in reversed(KEY_EDGE)] + KEY_EDGE
    blade = (
        cq.Workplane("XZ", origin=(0, -41.2, 0)).polyline(pts).close().extrude(-41.2 - BLADE_FRONT)
    )
    blade = blade.edges("|Y").filter(lambda e: e.Center().z < 35).fillet(BLADE_RADIUS)
    return blade.edges("<Z and |X").fillet(0.38)


def turn(lid, degrees):
    return lid.rotate((0, PIVOT, SEAM), (1, PIVOT, SEAM), -degrees)


@cache
def pair():
    return assemble(blank(), HINGES)


def assemble(body, centres):
    lid = body.rotate((0, 0, SEAM), (0, 1, SEAM), 180)
    for x in centres:
        socket, ears = hinge(x)
        body = body.union(socket).union(stop(x - STOP_DISTANCE if x > 0 else x + STOP_DISTANCE))
        lid = lid.union(ears)
    return clasp(body), lid.union(key())


def layout(parts):
    base, lid = parts
    return cq.Compound.makeCompound([base.val(), turn(lid, 180).val()])
