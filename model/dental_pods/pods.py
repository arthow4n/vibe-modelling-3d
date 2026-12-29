"""Two separable screw capsules, millimetres. Upright, front towards -Y.

The brush lid also closes the only exit from the full-height keyway.
Two continuous thread starts per lid. Neither the brush nor the tube turns.
"""
from dataclasses import dataclass
from functools import cache

import cadquery as cq

from model.tpu_damping_box.l20_standard import CORE, PITCH, SKIN, TIE, TOTAL, floor_void

WALL, FLOOR = .92, 1.60
SEAT, NECK = 103., 8.8
AXES = 61.6
LEAD = 9.6  # two starts, 4.8 axial spacing
RADIAL, AXIAL = .30, .22
RIB_HT = 1.05
RAIL_H, RAIL_END = 98., SEAT - .50
SLACK = .26  # per face, T track
T_HEAD, T_BACK = 26.4, 28.5
HALF_STEM, HALF_KEY = 1.9, 4.25
TAB_EDGE = 24.7
TIP = (0, 0, 1)
O = (0, 0, 0)


@dataclass(frozen=True)
class Pod:
    x: float
    height: float
    radius: float  # straight lower body
    root: float  # thread root
    grip: float  # centre of raised bars

    @property
    def rim(self):
        return self.root + 3.2

    @property
    def inside(self):
        return self.radius - WALL


BRUSH = Pod(0., 264., 19.12, 23.2, 212.)
PASTE = Pod(AXES, 171., 25.15, 29.4, 143.)


def brick(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))


def spin(points):
    return cq.Workplane("XZ").polyline(points).close().revolve()


def soften_at(part, z, radius):
    return part.edges().filter(lambda e: e.geomType() == 'CIRCLE'
                               and abs(e.Center().z-z) < .001).fillet(radius)


def threads(dim, *, tool):
    """Groove continues through the skirt. Extend the cutter along the same helix.

    Flanks rise 1:1, including the relieved female profile, in either print pose.
    The two ends enclose solid stock. There is no separate wheel or sprung tooth.
    """
    extra = RADIAL if tool else 0
    start = SEAT + 1.66
    reach = 5.36
    lead_in = LEAD if tool else 0.
    toe, crest = dim.root-.14, dim.root + RIB_HT + extra
    flat = .16 + (AXIAL if tool else 0)
    half = crest - toe + flat
    if half * 2 >= LEAD / 2 or start + reach + half > SEAT + NECK + .25:
        raise ValueError("Check pitch, end relief and neck length")
    curve = cq.Wire.makeHelix(LEAD, reach + lead_in, dim.root)
    rib = (cq.Workplane("XZ")
           .polyline([(toe, -half), (crest, -flat), (crest, flat), (toe, half)])
           .close().sweep(cq.Workplane(obj=curve), isFrenet=True).val()
           .translate((0, 0, start - lead_in)))
    return cq.Workplane(obj=cq.Compound.makeCompound([rib, rib.rotate(O, TIP, 180)]))


def pitched_stop(flat):
    """Short flat bearing and 45 degree shoulders across the slot in the YZ plane."""
    shoulder = RAIL_H - (7-flat)
    return (cq.Workplane("YZ", origin=(12, 0, 0))
            .polyline([(-7, -2), (7, -2), (7, shoulder),
                       (flat, RAIL_H), (-flat, RAIL_H), (-7, shoulder)])
            .close().extrude(24))


def brush_key():
    # The top of the key supports the small roof across the paste track.
    web = brick(16, T_BACK-.3, -HALF_STEM, HALF_STEM, 0, RAIL_H)
    foot = brick(T_HEAD, T_BACK, -HALF_KEY, HALF_KEY, 0, RAIL_H)
    key = web.union(foot).edges("|Z").fillet(.48)
    return key.faces(">Z or <Z").edges().chamfer(.32).intersect(pitched_stop(.75))


def paste_track():
    # Open at the bed. The slot ends in a short bridge. It faces the brush.
    # A full tab above the T bears on the underside of the closed brush lid.
    lip = brick(TAB_EDGE, AXES-20, -6.3, 6.3, 0, RAIL_END)
    lip = lip.edges("|Z").fillet(1.05).faces(">Z or <Z").edges().chamfer(.26)
    d = HALF_STEM + SLACK
    h = HALF_KEY + SLACK
    slot = brick(T_HEAD-SLACK, T_BACK+SLACK, -h, h, -1, RAIL_H)
    entry = brick(TAB_EDGE-1, T_BACK, -d, d, -1, RAIL_H)
    hole = slot.union(entry).edges("|Z").fillet(.30)
    # Keep play between the slopes. Stop on the 1.5 mm flat of the key.
    return lip.cut(hole.intersect(pitched_stop(1.05)))


@cache
def body(dim):
    r, root = dim.radius, dim.root
    start = SEAT-15.
    top = SEAT+NECK
    # Short collar. Keep a material seat under the full circle except at the track.
    outside = spin([(0, 0), (r-3.1, 0), (r, 3.1), (r, start),
                    (dim.rim, SEAT-3), (dim.rim, SEAT), (root, SEAT),
                    (root, top-.4), (root-.40, top), (0, top)])
    outside = soften_at(outside, 3.1, 5.)
    outside = soften_at(outside, start, 8.)
    outside = soften_at(outside, SEAT-3, 3.2)
    outside = soften_at(outside, 0., .45)
    if dim == BRUSH:
        # Keep the paste slot clear of the shoulder throughout the slide.
        outside = outside.cut(brick(TAB_EDGE-.4, 40, -20, 20, -1, SEAT+.1))
        outside = outside.union(brush_key())
    else:
        outside = outside.union(paste_track().translate((-dim.x, 0, 0)))
    inside = spin([(0, FLOOR), (dim.inside-2.1, FLOOR), (dim.inside, FLOOR+2.1),
                   (dim.inside, start), (root-1.6, SEAT-4), (root-1.6, top+1), (0, top+1)])
    inside = soften_at(inside, FLOOR+2.1, 2.45)
    inside = soften_at(inside, start, 7.)
    inside = soften_at(inside, SEAT-4, 4.)
    part = outside.cut(inside)
    part = part.edges().filter(lambda e: e.geomType() == 'CIRCLE'
        and abs(e.Center().z-top) < .01 and abs(e.radius() - (root-1.6)) < .01).fillet(.42)
    return part.union(threads(dim, tool=False)).val().translate((dim.x, 0, 0))


def grip(radius, centre, length):
    """Low, round longitudinal ribs on the lid alone. They start on the side wall."""
    h = length / 2
    r = 1.85
    rib = (cq.Workplane("XY", origin=(radius-.98, 0, centre-h)).circle(r)
           .extrude(length).edges(">Z or <Z").fillet(1.64).val())
    return cq.Workplane(obj=cq.Compound.makeCompound(
        [rib.rotate(O, TIP, 30*i) for i in range(12)]))


@cache
def lid(dim):
    # The bore under the bars is uninterrupted. Print standing on the closed end.
    bore = dim.root + RADIAL
    r = bore + WALL
    h = dim.height
    outside = spin([(0, SEAT), (dim.rim-.3, SEAT), (dim.rim, SEAT+.3),
                    (dim.rim, SEAT+10), (r, SEAT+13), (r, h-4), (r-4, h), (0, h)])
    outside = soften_at(outside, h-4, 6.8)
    outside = soften_at(outside, h, .55)
    for z in [SEAT+10, SEAT+13]:
        outside = soften_at(outside, z, 3.)
    hole = spin([(0, SEAT-2), (bore+.6, SEAT-2), (bore+.6, SEAT),
                 (bore, SEAT+.6), (bore, h-FLOOR-3.1),
                 (bore-3.1, h-FLOOR), (0, h-FLOOR)])
    hole = soften_at(hole, h-FLOOR-3.1, 5.3)
    shell = outside.union(grip(r, dim.grip, 53. if dim == BRUSH else 31.))
    return shell.cut(hole).cut(threads(dim, tool=True)).val().translate((dim.x, 0, 0))


def heel(dim):
    """Loose, washable floor pads. Crop the L20 post field to a round solid land."""
    r = dim.inside - .35
    foot = spin([(0, 0), (r-2, 0), (r, TOTAL), (0, TOTAL)])
    core = floor_void(2*r, 2*r).intersect(cq.Workplane("XY").circle(r-4.1).extrude(3))
    return foot.cut(core)


@cache
def liner(dim):
    foot = heel(dim)
    r = dim.inside - .35
    if dim == BRUSH:
        # A soft guide ending below the tentative switch. No intended interference.
        # Ring ties keep both skins connected and leave the inner wall unbroken.
        inner = r-TOTAL
        h = 88.
        wall = spin([(r-.3, TOTAL-.25), (r, TOTAL), (r, h), (inner+.72, h),
                     (inner, h-1.4), (inner, TOTAL-.25)])
        voids = []
        z = TOTAL+2.4
        while z+PITCH < h-2:
            voids.append(spin([(inner+SKIN, z), (inner+SKIN+CORE, z),
                               (inner+SKIN+CORE, z+PITCH-TIE), (inner+SKIN, z+PITCH-TIE)]).val())
            z += PITCH
        wall = wall.cut(cq.Workplane(obj=cq.Compound.makeCompound(voids)))
    else:
        # The closed 30 mm tube cap lands inside the guide before the shoulder arrives.
        wall = spin([(18.85, TOTAL-.3), (18.85, 16.), (17.65, 16.),
                     (16.85, 14.), (16.85, TOTAL-.3)])
    part = foot.union(wall.edges(">Z").fillet(.36)).val()
    return part.translate((dim.x, 0, FLOOR))


def flip(s, x, h):
    return s.rotate((x, 0, 0), (x+1, 0, 0), 180).translate((0, 0, h))


def hard_layout():
    solids = []
    for dim, dx in [(BRUSH, 0), (PASTE, 19)]:
        solids.append(body(dim).translate((dx, 0, 0)))
        solids.append(flip(lid(dim), dim.x, dim.height).translate((dx, 78, 0)))
    return cq.Compound.makeCompound(solids)


def soft_layout():
    return cq.Compound.makeCompound([liner(d).translate((0, 0, -FLOOR)) for d in (BRUSH, PASTE)])


def trial():
    """Keep the complete brush thread, stop, actual rail cross-section and both lips."""
    lo, hi = SEAT-23., SEAT+24.
    barrel = body(BRUSH).intersect(brick(-40, 40, -40, 40, lo, hi).val())
    ring = lid(BRUSH).intersect(brick(-40, 40, -40, 40, lo, hi).val())
    mate = body(PASTE).intersect(brick(20, 43., -14, 14, lo, hi).val())
    return cq.Compound.makeCompound([
        barrel.translate((0, 0, -lo)), flip(ring, 0, hi).translate((0, 66, 0)),
        mate.translate((19, 0, -lo))])
