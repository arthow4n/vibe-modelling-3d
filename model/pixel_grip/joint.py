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
ARC = 24.0
HALF_WINDOW = 16.6
# Room for 40 degrees of travel in the fixed cover. The open part
# faces solid receiver material at the locked stop.
PADDLE = (-151.0, -29.0)
GUARD = (PADDLE[1] + TURN + 3.0, PADDLE[0] + 360.0 - 3.0)
# Opposed pairs. The 100° intervals leave two substantial webs beside
# the indexing key. A square pattern reduced both to one extrusion.
LUGS = (20, 120, 200, 300)
INNER = 8.55
DECK = 4.4
# Put the weight saved by the keyway near the finger and the square
# shoulder near the loaded edge. Keep the two 100° intervals.
MOUNT = 230
TOE = 4.2
RAIL = 1.30
LIMIT = 0.45
OFFSET = 5.0
DIAL = 5.2
WING = 4.8
WEB = 7.40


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


def handle():
    """Sacrificial strip on the right. Pull toward -Y before lifting."""
    a, b = WEB - 0.52, WEB + 0.52
    strip = slab(a, b, -3.60, 6.45, 4.60, 6.20)
    tab = (
        cq.Workplane("YZ", origin=(a, 0, 0))
        .polyline(
            [
                (-3.60, 4.60),
                (1.72, 4.60),
                (1.72, 13.80),
                (-5.96, 13.80),
                (-5.96, 7.56),
                (-3.60, 5.20),
            ]
        )
        .close()
        .extrude(1.04)
        .edges("|X and >Z")
        .fillet(1.05)
    )
    body = strip.union(tab)
    # One layer at each joint. Put material under the start of the
    # strip at the rear and the first long strand of the axle above.
    for y, z, width, length in [
        (OFFSET, 6.20, 0.52, 2.90),
        (5.91, DECK, 1.08, 0.94),
        (-2.87, DECK, 0.63, 1.10),
    ]:
        body = body.union(
            slab(WEB - width / 2, WEB + width / 2, y - length / 2, y + length / 2, z, z + 0.20)
        )
    return body


def bridged():
    tab = handle()
    return rotor().union(tab).union(tab.mirror("YZ")).union(hoop())


def _arc(r, R, limits, z, t, radius=0.90):
    return sector(r, R, *limits, z, t).edges("|Z").fillet(radius)


def _skirt(*, fixed):
    # At full press the fixed sector seats on top of the socket.
    # The control runs one step lower, on the flange around it.
    limits = GUARD if fixed else PADDLE
    plate = _arc(
        16.55 if fixed else 13.45,
        23.84 if fixed else WIDE,
        limits,
        3.40 if fixed else 4.0,
        DIAL if fixed else WING,
    )
    if fixed:
        # Break up the long tangential bridges over the rotating collar.
        # Short radial ribs print a layer before the continuous roof.
        plate = plate.union(_arc(12.45, 22.0, limits, 4.4, DIAL))
        ribs = [sector(12.68, 17.0, a - 4, a + 4, 4.20, 4.5).val() for a in range(20, 201, 15)]
        plate = plate.union(cq.Compound.makeCompound(ribs))
        return plate
    plate = plate.union(_arc(13.45, RIM, limits, 3.5, 4.3, 0.6))
    rim = _arc(25.12, WIDE, limits, 1.60, 4.2, 0.49).edges("<Z").chamfer(0.13)
    return plate.union(rim)


def stator():
    # Keep the cap still even when an index finger rests against it.
    post = sector(11, 20, 84, 96, 0, 2.05)
    core = race(HUB).union(post).cut(race(INNER + 0.46)).edges("<Z").chamfer(0.10)
    plate = rotate(core, MOUNT).union(_skirt(fixed=True))
    mark = cq.Workplane("XY", origin=(0, 21.34, 4.52)).slot2D(3.35, 1.1, 90).extrude(0.98)
    return plate.edges(">Z").fillet(0.38).cut(mark)


def dial(*, arc=ARC):
    core = disk(RIM, 0, 3.60).cut(race(HUB + 0.42))
    # Keep a continuous 0.80 mm roof over the projecting key.
    core = core.cut(quarter.sector(24, 44, 96, -1, 2.80)).edges("<Z").chamfer(0.13)
    for a in LUGS:
        toe = (
            sector(RIM - 0.83, TAB, a - arc / 2, a + arc / 2, 0, LEG)
            .edges("|Z")
            .fillet(0.64)
            .edges("<Z")
            .chamfer(0.20)
        )
        if a != LUGS[0]:
            # Ease the three guides. Keep the lug below the finger square.
            toe = toe.edges(">Z").chamfer(0.35)
        core = core.union(toe)
    scoop = sector(16.95, 29, -106, -74, 2.9, 6.0).edges("|Z").fillet(1.75)
    wing = _skirt(fixed=False).cut(scoop)
    wing = (
        wing.edges("|Z")
        .filter(lambda e: hypot(e.Center().x, e.Center().y) > 26 and e.Center().y < -18)
        .fillet(1.0)
    )
    # Keep the original contact height and rounded leading face at the
    # notch. Drop both wings two layers so the finger can find that edge.
    plate = rotate(core, MOUNT).union(wing).edges(">Z").fillet(0.30)
    lip = _arc(14.55, 25.31, (-114, -66), WING - 0.68, DIAL, 3.20).cut(scoop)
    lip = (
        lip.edges("|Z")
        .filter(lambda e: abs(e.Center().x) < 7.6 and e.Center().y < -22)
        .fillet(0.75)
    )
    plate = plate.union(lip.edges(">Z").fillet(0.42))
    # Shift mass toward the camera. Leave this rim below the guard.
    upper = sector(24.47, 26.65, PADDLE[1] - 5, PADDLE[0] + 365, 1.60, RUN)
    upper = upper.edges("|Z").fillet(0.44)
    upper = upper.edges("<Z").chamfer(0.13)
    upper = upper.edges(">Z").fillet(0.32)
    return plate.union(upper)


def flange(r, x, z, t):
    # The third flat points at the camera. Two flats alone allow the
    # key to sit opposite its mark, with the control over the wrong end.
    return disk(r, z, t).intersect(slab(-x, x, -34, x, z - 1, t + 1)).edges("|Z").fillet(4.3)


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
        half = HALF_WINDOW
        for b, c, z in [
            (a - half, a + half, SEAT),
            (a - half, a + TURN + half, DOOR),
            (a + TURN - half, a + TURN + half, -1),
        ]:
            mouth = mouth.union(sector(14, TAB + GAP, b, c, z, 5))
        if ramps and a != LUGS[0]:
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
