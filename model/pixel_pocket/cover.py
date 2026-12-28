"""TPU shell on its back. Camera and controls share the earlier print frame."""

import cadquery as cq

from model.pixel_grip import jacket as old
from model.pixel_pocket import pivot as p

s = old.shell
BRAKE = .10               # radial overlap at the three contact pads
LEAF = 1.15
SLOT = 1.15
LENGTH = 10.0
PADS = (90, 210, 330)
LINER = p.RIM - .50
TRIM_FOOT = s.FOOT + s.GUARD_SEAT


def socket():
    """Cut from inside. A broad, closed ledge carries pull at every angle."""
    # Let the pads rub on the large buried flange. Leave the circular
    # mouth smooth and continuous around the two ends of the pin.
    spring_r = p.POCKET + LEAF + SLOT / 2
    slit = (cq.Workplane("XY", origin=(spring_r, 0, p.LEDGE))
            .slot2D(LENGTH, SLOT, 90).extrude(p.BACK))
    stop = (cq.Workplane("XY", origin=(p.RIM - BRAKE + 3.2, 0, -1))
            .circle(3.2).extrude(p.BACK+2))
    mouth = p.disc(p.LAND+p.FIT, -1, p.BACK+1)
    seat = p.disc(p.POCKET, p.LEDGE, p.BACK+1)
    for angle in PADS:
        seat = seat.cut(p.turn(stop, angle))
    seat = seat.edges("|Z").fillet(1.0).edges("<Z").fillet(.23)
    holes = mouth.union(seat)
    for angle in PADS:
        holes = holes.union(p.turn(slit, angle))
    return holes


def recess(blank, y):
    part = blank.cut(socket().translate((0, y, 0)))
    return (part.faces("<Z").edges().filter(lambda e: e.geomType() == "CIRCLE"
            and abs(e.radius() - p.LAND - p.FIT) < .001).chamfer(.22))


def body():
    # Keep the split power/rocker diaphragms, diamond mic, low cable sill,
    # narrow camera guard and screen returns. Delete the old lock markings.
    assert p.BACK == s.BACK
    blank = s.with_keys(skin=.76, air=.22, split=True, bore=None, dock=lambda case: case)
    rails = old.port_support.pointed(blank)
    # Keep both acoustic and cable slots in the phone's frame.
    step = old.g.REAR - p.BACK
    body = p.shift(old.lower_edge(p.shift(rails, step)), -step)
    return recess(body, p.Y)


def guard():
    return s.guard(margin=.85, flare=1.35)


def witness():
    # Same lip, turning clearance, edge distance and brake as the real case.
    # A rigid board behind the liner substitutes for the installed phone.
    return recess(p.block(-s.SIDE, s.SIDE, -42, 42, 0, p.BACK).edges("|Z").fillet(12), 0)


def sheet():
    return p.disc(LINER, 0, p.SHEET)


def plate(*, sample):
    layout = cq.Assembly(name="trial" if sample else "case")
    layout.add(witness() if sample else body(), name="frame" if sample else "shell")
    layout.add(sheet(), name="shield", loc=cq.Location((86, 0, 0)))
    if not sample:
        layout.add(guard(), name="guard", loc=cq.Location((0, 106 - s.BAR_Y, 0)))
    return layout
