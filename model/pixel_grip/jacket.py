"""Soft shell and camera trim. Print exterior down, turn around Y to install."""

import cadquery as cq

from model.pixel_11_pro_xl_case import port_support, shell
from model.pixel_grip import joint as g

RAISE = g.REAR - shell.BACK
TRIM_SEAT = shell.GUARD_SEAT + RAISE
TRIM_FOOT = shell.FOOT + TRIM_SEAT
TRIM_HEIGHT = 4.60
THROAT = 27.3
PLAY = 0.30


def invert(part):
    return part.rotate((0, 0, 0), (0, 1, 0), 180)


def guard():
    # Keep the earlier seated flange in the same position relative to the phone.
    # Start the bead at the higher back. A wider mouth clears the glass.
    rim = shell.ledge(0, shell.FOOT, 76.3 - 2 * shell.GUARD_GAP, shell.GUARD_GAP)
    rim = rim.edges("|Z").fillet(0.5)
    neck = shell.capsule(shell.WINDOW - shell.GUARD_GAP, shell.FOOT - 0.20, TRIM_HEIGHT)
    bead = shell.capsule(shell.WINDOW + 0.40, TRIM_FOOT, TRIM_HEIGHT)
    bead = bead.edges("<Z").chamfer(0.76).edges(">Z").fillet(0.30)
    loose = rim.union(neck).union(bead).cut(shell.capsule(0.85, -1, 6))
    inside = cq.selectors.NearestToPointSelector((0, shell.BAR_Y - 12.3 - 0.85, TRIM_HEIGHT))
    return loose.edges(inside).chamfer(1.40)


def padlock(opened):
    block = g.slab(-2.2, 2.2, -2.45, 0.35, -0.48, 0.2).edges("|Z").fillet(0.45)
    shackle = (
        cq.Workplane("XY", origin=(0, 0, -0.48))
        .moveTo(-1.78, -0.10)
        .lineTo(-1.78, 1.35)
        .threePointArc((0, 3.13), (1.78, 1.35))
        .lineTo(1.78, -0.10)
        .lineTo(0.84, -0.10)
        .lineTo(0.84, 1.35)
        .threePointArc((0, 2.19), (-0.84, 1.35))
        .lineTo(-0.84, -0.10)
        .close()
        .extrude(0.68)
    )
    if opened:
        shackle = shackle.translate((2.61, 0, 0))
    return block.union(shackle).translate((*g.quarter.polar(31.8, -90 + g.TURN * opened), 0))


def pocket():
    mark = cq.Workplane("XY", origin=(0, 30.5, -0.5)).slot2D(3.9, 1.1, 90).extrude(0.7)
    # Installed frame. The seat and mouth are centred on the phone.
    return (
        g.flange(32.4 + PLAY, 30.9 + PLAY, -g.REAR - 1, -1.8)
        .union(g.rotate(g.disk(THROAT, -g.REAR - 1, 0.2), 27))
        .union(mark)
        .union(padlock(True))
        .union(padlock(False))
    )


def lower_edge(blank):
    # Keep one low rail behind all three ports. Curve up into each corner.
    # Dropping the middle land below the back of the handset also clears
    # a full USB-C overmould at the low end of the estimated port location.
    half = [(8.15, 3.0), (12.85, 5.55), (25.5, 5.55), (29.95, 14.04), (34, 14.04), (34, 16)]
    outline = [(-x, z) for x, z in reversed(half)] + half
    opening = (
        cq.Workplane("XZ", origin=(0, -74, 0))
        .polyline(outline)
        .close()
        .extrude(14)
        .edges("|Y")
        .filter(lambda e: e.Center().z < 7)
        .fillet(3.35)
        .edges("|Y")
        .filter(lambda e: abs(abs(e.Center().x) - 29.95) < 0.1)
        .fillet(2.2)
    )
    # The cable relief fades back into the surface under the handset.
    rise = (
        cq.Workplane("YZ", origin=(-12, 0, 0))
        .polyline([(-81, 3), (-74, 7.667), (-74, 0), (-81, 0)])
        .close()
        .extrude(24)
    )
    opening = opening.cut(rise)
    edge = cq.selectors.NearestToPointSelector((0, -shell.END, 3.0))
    return blank.cut(opening).edges(edge).fillet(0.30)


def body():
    # Keep the split 0.76 mm diaphragms, pointed upper mic and open cable
    # and audio notches. Leave the old builds and their datums unchanged.
    blank = shell.with_keys(skin=0.76, air=0.22, split=True, bore=None, dock=lambda case: case)
    rails = g.move(port_support.pointed(blank), RAISE)
    # The deeper rear panel tapers into the side of the original case.
    front = shell.rounded(shell.GAP + shell.WALL, 0, RAISE + 1.50)
    front = (
        front.edges("<Z")
        .chamfer(1.50)
        .edges(cq.selectors.BoxSelector((-50, -90, 1.49), (50, 90, 1.51)))
        .fillet(1.0)
    )
    front = front.cut(shell.capsule(shell.WINDOW, -1, g.REAR))
    return lower_edge(rails.union(front)).cut(invert(pocket()))


def sample():
    blank = g.slab(-37.65, 37.65, -37.65, 37.65, 0, g.REAR).edges("|Z").fillet(9.0)
    return blank.cut(invert(pocket()))
