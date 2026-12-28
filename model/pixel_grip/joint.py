"""Separate rotary release and captive finger loop. Dimensions in millimetres.

Positive y points at the camera. Grip parts start at Z=0 on the PETG bed.
Translate those by -LOCK for the drawn-up assembly with the case back at
zero. Only the collar turns during removal.
"""

from math import hypot, sqrt

import cadquery as cq

from model.pixel_11_pro_xl_case import bayonet, captive, grip, quarter

sector = bayonet.wedge
slab = quarter.slab
AXIS = bayonet.AXIS


def disk(r, z, t):
    return cq.Workplane("XY", origin=(0, 0, z)).circle(r).extrude(t - z)


def rotate(part, degrees):
    return part.rotate(*AXIS, degrees)


def move(part, z):
    return part.translate((0, 0, z))


def revolved(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0), (0, 1))


SEAT = 1.20
REAR = 4.0
DOOR = 1.80
GAP = 0.40
LEG = 1.2
LOCK = SEAT + LEG
RUN = 3.40  # rim on shoulder
HUB = 11.25
RIM = 16.0
WIDE = 26.30
TAB = 22.40
TURN = 40
ARC = 30.0
# Opposed pairs. The 100° intervals leave two substantial webs beside
# the indexing key. A square pattern reduced both to one extrusion.
LUGS = (20, 120, 200, 300)
INNER = 8.55
DECK = 4.4
MOUNT = 70
TOE = 4.2
RAIL = 1.30
LIMIT = 0.45
OFFSET = 5.0
DIAL = 5.2


# shallow hourglass held both ways on a single waist
def race(r):
    return revolved(
        [
            (0, 0),
            (r + 1.79, 0),
            (r + 1.79, 0.23),
            (r, 2.02),
            (r, 2.37),
            (r + 1.79, 4.16),
            (r + 1.79, DECK),
            (0, DECK),
        ]
    )


def hoop(*, stop=True):
    # Keep axle and the Ø24 clear aperture rising from the short feet.
    foot = captive.FOOT
    root = 6.72
    centre = captive.AXIS + grip.ARM
    ri = 12.0
    ro = 16.2
    x = ri / sqrt(2)
    crown = 16.2
    tip = x * 2 - crown
    y0 = centre - 11.1
    leg = root + grip.BAND
    body = (
        cq.Workplane("XZ", origin=(0, 1.88, 0))
        .moveTo(leg, foot)
        .lineTo(leg, y0)
        .lineTo(ro, y0 + ro - leg)
        .lineTo(ro, centre + 2.7)
        .threePointArc((0, centre + 2.7 + ro), (-ro, centre + 2.7))
        .lineTo(-ro, y0 + ro - leg)
        .lineTo(-leg, y0)
        .lineTo(-leg, foot)
        .lineTo(-root, foot)
        .lineTo(-root, y0)
        .lineTo(-ri, y0 + ri - root)
        .lineTo(-ri, centre)
        .radiusArc((-x, centre + x), ri)
        .lineTo(-tip, centre + crown)
        .lineTo(tip, centre + crown)
        .lineTo(x, centre + x)
        .radiusArc((ri, centre), ri)
        .lineTo(ri, y0 + ri - root)
        .lineTo(root, y0)
        .lineTo(root, foot)
        .close()
        .extrude(3.76)
    )
    # Keep the section soft where the hoop runs between adjacent fingers.
    body = body.edges("|Y").filter(lambda e: 9 < e.Center().z < 19.0).fillet(2.95)
    body = body.faces(">Y or <Y").edges().fillet(0.89)
    heels = (
        slab(-leg, leg, -2.30, 2.30, foot, 9.3)
        .cut(slab(-root, root, -4, 4, 0, 10))
        .edges("|X and <Z")
        .chamfer(0.75)
        .edges("|X and >Z")
        .chamfer(0.95)
        .edges("|Z")
        .fillet(0.65)
    )
    # raised tongue travels with the axle, at centre of hinge
    bar = (
        slab(-1.90, 1.90, -RAIL, RAIL, captive.AXIS + 0.75, captive.AXIS + TOE)
        .edges("|Z")
        .fillet(0.36)
        .edges(">Z")
        .fillet(0.19)
    )
    loop = body.union(heels).union(
        captive.shaft(captive.SHAFT).intersect(slab(-10, 10, -4, 4, foot, 12))
    )
    if stop:
        loop = loop.union(bar)
    return move(loop, DECK - grip.DECK).translate((0, OFFSET, 0))


def rotor(*, stop=True, limit=LIMIT):
    base = race(INNER)
    cone = revolved([(0, 3.8), (9.46, 3.8), (19, 13.34), (0, 13.34)])
    for x in (-4.35, 4.35):
        eye = (
            cq.Workplane("XY", origin=(x, 0, grip.DECK - 0.1))
            .box(4.10, 8.6, captive.AXIS + 4.2 - grip.DECK + 0.1, centered=(True, True, False))
            .edges("|X and >Z")
            .fillet(4.1)
            .edges("|Z")
            .fillet(0.4)
        )
        part = eye.cut(captive.shaft(captive.SHAFT + captive.GAP)).translate(
            (0, OFFSET, DECK - grip.DECK)
        )
        base = base.union(part.intersect(cone))
    for sign in (-1, 1) if stop else ():
        cap = DECK - grip.DECK + captive.AXIS - RAIL + limit
        a, b = sorted((sign * 2.86, sign * 4.44))
        plinth = (
            slab(-2.70, 2.7, a + OFFSET, b + OFFSET, DECK - 0.1, cap)
            .edges("|Z")
            .fillet(0.22)
            .edges(">Z")
            .fillet(0.11)
        )
        base = base.union(plinth)
    return base


def bridged():
    """Two break points under the heels. Leave the space between the eyes clear."""
    base = rotor()
    for x in (-7.0, 7.0):
        web = cq.Workplane("XY", origin=(x, OFFSET, DECK)).box(
            0.52, 3.0, 2.0, centered=(True, True, False)
        )
        base = base.union(web)
    return base.union(hoop())


def stator():
    core = race(HUB)
    # The low tongue runs under the collar roof, including its full turn.
    post = sector(11, 20, 84, 96, 0, 2.48)
    # Pair of marks. With the post against the removal stop, this one
    # points at the short radial groove on the moving cap.
    mark = cq.Workplane("XY", origin=(0, 11.70, DECK - 0.55)).circle(0.68).extrude(0.8)
    return rotate(
        core.union(post)
        .cut(race(INNER + 0.46))
        .edges(">Z")
        .fillet(0.22)
        .edges("<Z")
        .chamfer(0.10)
        .cut(mark),
        MOUNT,
    )


def dial():
    core = disk(RIM, 0, DECK).cut(race(HUB + 0.42))
    # An interrupted wall only below the roof. Full circle above the stop.
    core = core.cut(quarter.sector(24, 44, 96, -1, 3.33)).edges("<Z").chamfer(0.13)
    for a in LUGS:
        toe = (
            sector(RIM - 0.83, TAB, a - ARC / 2, a + ARC / 2, 0, LEG)
            .edges("|Z")
            .fillet(0.64)
            .edges("<Z")
            .chamfer(0.13)
        )
        if a != LUGS[2]:
            # Ease the leading edge over the three shallow guides. Keep
            # the lug directly beneath the finger square.
            toe = toe.edges(">Z").chamfer(0.35)
        core = core.union(toe)
    # The opening parks directly over the lug with the square lock face.
    over = disk(WIDE, 3.60, DIAL).cut(disk(13.45, 3, 6))
    over = rotate(core.union(over), MOUNT)
    # Close the side seam. Land the full edge on the socket at full press.
    rim = disk(WIDE, 1.6, 4.85).cut(disk(24.55, 1.5, 6)).edges("<Z").chamfer(0.13)
    over = over.union(rim)
    # Slope the outside edge away from the folded hoop.
    over = over.cut(revolved([(23.40, DIAL), (27, DIAL - 0.95), (27, 6), (23.40, 6)]))
    scoop = sector(16.95, 29, -106, -74, 2.9, 6.0).edges("|Z").fillet(1.75)
    over = over.cut(scoop)
    cover = (
        over.edges("|Z")
        .filter(lambda e: hypot(e.Center().x, e.Center().y) > 26 and e.Center().y < -18)
        .fillet(1.0)
        .edges(">Z")
        .fillet(0.42)
    )
    score = cq.Workplane("XY", origin=(0, 15.60, DIAL - 0.55)).slot2D(2.2, 1.13, 90).extrude(0.75)
    return cover.cut(rotate(score, MOUNT - TURN))


def flange(r, x, z, t):
    return disk(r, z, t).intersect(slab(-x, x, -34, 34, z - 1, t + 1)).edges("|Z").fillet(4.3)


def floor():
    return disk(25.1, -REAR, -3.60)


def receiver(*, ramps=True):
    # Coordinates are from rear of case +Z into phone; convert at end.
    face = disk(24, 0, 3.60)
    # Seat the thin back disc against the shoulder, between the insert
    # and phone. No moving part should rub the glass of the back.
    lip = flange(32.4, 30.9, 1.8, REAR).cut(disk(25.42, 3.6, REAR + 0.2))
    full = face.union(lip)
    mouth = disk(RIM + GAP, -1, 6).union(sector(14, 20.45, 82.5, 97.5, -1, 6))
    for a in LUGS:
        half = ARC / 2 + 1.6
        for b, c, z in [
            (a - half, a + half, SEAT),
            (a - half, a + TURN + half, DOOR),
            (a + TURN - half, a + TURN + half, -1),
        ]:
            mouth = mouth.union(sector(14, TAB + GAP, b, c, z, 5))
        if ramps and a != LUGS[2]:
            # Plane running down 0.6mm in 2.7 at three of the leading edges.
            start = a + half
            ramp = (
                cq.Workplane("YZ", origin=(14, 0, 0))
                .polyline([(-0.75, SEAT), (0, SEAT), (2.70, DOOR), (2.70, 6), (-0.75, 6)])
                .close()
                .extrude(10)
            )
            mouth = mouth.union(rotate(ramp, start).intersect(disk(TAB + GAP, 0, 6)))
    return full.cut(rotate(mouth, MOUNT)).mirror("XY")
