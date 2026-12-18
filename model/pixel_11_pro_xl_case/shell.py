"""Shell and captured camera surround. Bed frame is the phone STEP rotated 180 degrees about Y."""
from pathlib import Path

import cadquery as cq
from model.pixel_11_pro_xl_case import interface as fit

PHONE = Path(__file__).resolve().parents[1] / "pixel_11_pro_xl/pixel_11_pro_xl.step"
W, H, D, CORNER = 76.5, 162.7, 8.5, 12.5
BACK, GAP, WALL = fit.BACK, .05, 2.0
LIP, BITE = 1.5, 1.44
GLASS = BACK + D
HEIGHT = GLASS + LIP
SIDE = W / 2 + GAP + WALL
END = H / 2 + GAP + WALL
BAR_Y = 55.45
KEY_Z = GLASS - 4.7
KEYS = ((28.95, 12.2), (5.4, 21.3))
KEY_AIR, SKIN = .22, .84
PORT_Z = GLASS - 4.5
GUARD_SEAT, FOOT, RISE = 1.7, 1.2, 4.4
GUARD_GAP = .35
WINDOW = 3.0  # parallel offset from camera capsule


def capsule(offset, bottom, top):
    return (cq.Workplane("XY", origin=(0, BAR_Y, bottom))
            .slot2D(69.5 + 2*offset, 24.6 + 2*offset).extrude(top-bottom))


def ledge(bottom, top, width, gap=0):
    # Keep the flange clear of both phone rails.
    limit = cq.Workplane("XY", origin=(0, BAR_Y, 0)).box(width, 50, 20)
    return capsule(4.7-gap, bottom, top).intersect(limit)


def guard(*, margin=1.35, flare=1.05):
    """Inside face down in its own print coordinates, +Z toward table."""
    base = ledge(0, FOOT, 76.3-2*GUARD_GAP, GUARD_GAP).edges("|Z").fillet(.5)
    neck = capsule(WINDOW-GUARD_GAP, FOOT-.2, RISE)
    bead = (capsule(WINDOW+.55, GUARD_SEAT+FOOT, RISE).edges("<Z").chamfer(.9)
            .edges(">Z").fillet(.45))
    rim = base.union(neck).union(bead).cut(capsule(margin, -1, 6))
    inner = cq.selectors.NearestToPointSelector((0, BAR_Y-12.3-margin, RISE))
    return rim.edges(inner).chamfer(flare)


def rounded(offset, z, height):
    return (cq.Workplane("XY", origin=(0, 0, z))
            .box(W + 2 * offset, H + 2 * offset, height, centered=(True, True, False))
            .edges("|Z").fillet(CORNER + offset))


def build():
    return with_keys(skin=SKIN, air=KEY_AIR, split=False, bore=fit.BORE)


def with_keys(*, skin, air, split, bore, dock=None):
    if not (0 < GAP < WALL and 0 < BITE < CORNER and LIP > .8):
        raise ValueError("Check capture and lip blend")
    shell = (rounded(GAP + WALL, 0, HEIGHT)
             .edges("<Z").chamfer(.85).edges(">Z").fillet(1.2))
    # A 45 degree return over the rolled glass edge, then a soft entry.
    seat = rounded(GAP, BACK, D + .72).edges(">Z").chamfer(GAP + BITE)
    throat = rounded(-BITE, GLASS, LIP + 1)
    shell = shell.cut(seat.union(throat))
    inner = cq.selectors.BoxSelector((-W/2, -H/2, HEIGHT-.01), (W/2, H/2, HEIGHT+.01))
    shell = shell.edges(inner).fillet(.4)
    shell = shell.cut(capsule(WINDOW, -1, BACK+1))
    shell = shell.cut(ledge(GUARD_SEAT, BACK+1, 76.3))
    if dock is not None:
        shell = dock(shell)
    else:
        pocket = fit.FLANGE + fit.PLAY
        seat = fit.disk(pocket, fit.WEB, BACK+1).edges("<Z").fillet(fit.ROOT)
        # Keep the circular seam off the coordinate planes. Orca 2.4.2 split
        # the V4S chamfer vertex on Y=0 into two indices during STEP import.
        throat = fit.disk(bore, -1, BACK+1).rotate((0,0,0), (0,0,1), 30)
        shell = (shell.cut(seat).cut(throat)
                 .edges().filter(fit.edge(bore, fit.WEB)).fillet(fit.LIP)
                 .edges().filter(fit.edge(bore, 0)).chamfer(fit.BED))

    # Continuous diaphragm with three short raised contact lands.
    skin_x = SIDE - skin
    height = 7.5 if split else 7.2
    for y, length in KEYS:
        pocket = (cq.Workplane("YZ", origin=(W/2 - 1, y, KEY_Z))
                  .rect(length + 4, height).extrude(skin_x - (W/2 - 1))
                  .edges("|X").fillet(1.6).edges(">X").chamfer(1.1))
        if split:
            pocket = pocket.edges(">X").fillet(.32)
        shell = shell.cut(pocket)
    if split:
        # Tie the two long edges together at the rocker fulcrum. Leave
        # more rest clearance here than under either actuation pad.
        rib = (cq.Workplane("YZ", origin=(W/2+.5+air+.10, KEYS[1][0], KEY_Z))
               .rect(2.0, 7.2).extrude(.8).edges("|X").fillet(.65)
               .edges("<X").fillet(.35))
        shell = shell.union(rib)
    pad_x = W/2+.5+air
    for y, length in ((KEYS[0][0], 7), (KEYS[1][0]+5, 5), (KEYS[1][0]-5, 5)):
        pad = (cq.Workplane("YZ", origin=(pad_x, y, KEY_Z))
               .slot2D(length, 2.3).extrude(skin_x-pad_x+.16).edges("<X").chamfer(.45))
        bump = (cq.Workplane("YZ", origin=(SIDE-.2, y, KEY_Z))
                .slot2D(length, 2.2).extrude(.6).edges(">X").fillet(.4))
        shell = shell.union(pad).union(bump)

    # Ease into the roofs to shorten TPU bridges without shrinking the plug gauge.
    for x, half, floor, shoulder, crown, flat in (
        (0, 7, -3.6, 2.6, 4.7, 2.95),
        (-17.5, 6.8, -2.2, 1.35, 4.25, 1.1),
        (17.5, 6.8, -2.2, 1.35, 4.25, 1.1)
    ):
        profile = [(-half, floor), (half, floor), (half, shoulder),
                   (flat, crown), (-flat, crown), (-half, shoulder)]
        if dock is not None:
            # Open scallops through the lip. Never close a TPU bridge.
            start = 3.3 if x == 0 else 1.9
            profile = [(-half,floor),(half,floor),(half,start),
                       (half-2,6),(half-2,8),(2-half,8),(2-half,6),(-half,start)]
        hole = (cq.Workplane("XZ", origin=(x, -END+(6 if dock else 4), PORT_Z))
                .polyline(profile).close().extrude(8).edges("|Y").fillet(.6))
        shell = shell.cut(hole)
    mic = (cq.Workplane("XZ", origin=(25, END+3, PORT_Z))
           .polyline([(-2.6,-2), (2.6,-2), (2.6,1), (.5,3.1),
                      (-.5,3.1), (-2.6,1)]).close().extrude(8)
           .edges("|Y").fillet(.65))
    return shell.cut(mic).faces(">Y" if dock else ">Y or <Y").edges("%CIRCLE").fillet(.3)
