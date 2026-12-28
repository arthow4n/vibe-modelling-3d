"""TPU shell on its back. Camera and controls share the earlier print frame."""

import cadquery as cq

from model.pixel_grip import jacket as old
from model.pixel_pocket import pivot as p

s = old.shell
BRAKE = .16               # nominal radial overlap at the three contact pads
LEAF = 1.32               # continuous rim under each pad, before adding the bump
SLOT = 1.25
LENGTH = 12.0
PADS = (30, 150, 270)
LINER = p.RIM + .05


def socket():
    """Cut from inside. A broad, closed ledge carries pull at every angle."""
    radius = p.LAND + p.FIT
    # Short arcs leave each pad free to deflect radially into the relief.
    # This drag is independent of the structural shoulder and folding force.
    spring_r = radius + LEAF + SLOT / 2
    # Straight slot with circular ends, tangent to the central crown.
    slit = (cq.Workplane("XY",origin=(spring_r,0,-1))
            .slot2D(LENGTH,SLOT,90).extrude(p.BACK+2))
    stop = (cq.Workplane("XY",origin=(p.LAND - BRAKE + 3.2,0,-1))
            .circle(3.2).extrude(p.BACK+2))
    mouth = p.turn(p.disc(radius, -1, p.BACK + 1), 62)
    for angle in PADS:
        mouth = mouth.cut(p.turn(stop, angle))
    mouth = mouth.edges("|Z").fillet(1.0)
    # Ease the bed-facing opening separately from the contact pads.
    seat = p.disc(p.POCKET,p.LEDGE,p.BACK+1).edges("<Z").fillet(.26)
    holes = mouth.union(seat)
    for angle in PADS:
        holes = holes.union(p.turn(slit, angle))
    return holes


def recess(blank, y):
    part = blank.cut(socket().translate((0,y,0)))
    inside = cq.selectors.NearestToPointSelector((0,y+p.LAND+p.FIT,0))
    return part.edges(inside).chamfer(.22)


def body():
    # Keep the split power/rocker diaphragms, diamond mic, low cable sill,
    # narrow camera guard and screen returns. Delete the old lock markings.
    assert p.BACK == old.g.REAR
    blank = s.with_keys(skin=.76, air=.22, split=True, bore=None, dock=lambda case: case)
    rails = p.shift(old.port_support.pointed(blank), old.RAISE)
    panel = (s.rounded(s.GAP+s.WALL, 0, old.RAISE+1.50)
             .edges("<Z").chamfer(1.50)
             .edges(cq.selectors.BoxSelector((-50,-90,1.49),(50,90,1.51)))
             .fillet(1.0).cut(s.capsule(s.WINDOW,-1,p.BACK)))
    return recess(old.lower_edge(rails.union(panel)), p.Y)


def witness():
    # Same lip, turning clearance, edge distance and brake as the real case.
    # A rigid board behind the liner substitutes for the installed phone.
    return recess(p.block(-s.SIDE,s.SIDE,-38,38,0,p.BACK).edges("|Z").fillet(12),0)


def sheet():
    return p.disc(LINER, 0, p.SHEET)


def plate(*, sample):
    layout = cq.Assembly(name="trial" if sample else "case")
    layout.add(witness() if sample else body(), name="frame" if sample else "shell")
    layout.add(sheet(),name="shield",loc=cq.Location((86,0,0)))
    layout.add(p.bow_on_bed(),name="spring",loc=cq.Location((86,-46,0)))
    if not sample:
        layout.add(old.guard(), name="guard", loc=cq.Location((0,106 - s.BAR_Y,0)))
    return layout
