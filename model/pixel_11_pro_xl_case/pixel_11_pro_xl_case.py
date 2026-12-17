"""One-piece TPU trial. Bed frame is the phone STEP rotated 180 degrees about Y."""
from pathlib import Path

import cadquery as cq
from cad_inspection import Camera, Frame, Inspection, View

PHONE = Path(__file__).resolve().parents[1] / "pixel_11_pro_xl/pixel_11_pro_xl.step"
W, H, D, CORNER = 76.5, 162.7, 8.5, 12.5
BACK, GAP, WALL = 1.4, .20, 1.7
LIP, BITE = 1.1, .9
GLASS = BACK + D
HEIGHT = GLASS + LIP
SIDE = W / 2 + GAP + WALL
END = H / 2 + GAP + WALL
BAR_Y, BAR_MARGIN = 55.45, 1.7
KEY_Z = GLASS - 4.7
KEYS = ((28.95, 12.2), (5.4, 21.3))
KEY_AIR = .22
PORT_Z = GLASS - 4.5
# Free area and detachable carrier study only. No mount in the mesh.
LAND, ROTOR = 60, 38
SHOE_LOW, SHOE_HIGH = -21, -9


def rounded(offset, z, height):
    return (cq.Workplane("XY", origin=(0, 0, z))
            .box(W + 2 * offset, H + 2 * offset, height, centered=(True, True, False))
            .edges("|Z").fillet(CORNER + offset))


def build():
    if not (0 < GAP < WALL and 0 < BITE < CORNER and LIP > .8):
        raise ValueError("Check capture and lip blend")
    shell = (rounded(GAP + WALL, 0, HEIGHT)
             .edges("<Z").chamfer(.85).edges(">Z").fillet(1.2))
    # A 45 degree return over the rolled glass edge, then a soft entry.
    seat = rounded(GAP, BACK, D + .5).edges(">Z").chamfer(GAP + BITE)
    throat = rounded(-BITE, GLASS, LIP + 1)
    shell = shell.cut(seat.union(throat))
    inner = cq.selectors.BoxSelector((-W/2, -H/2, HEIGHT-.01), (W/2, H/2, HEIGHT+.01))
    shell = shell.edges(inner).fillet(.4)
    camera = (cq.Workplane("XY", origin=(0, BAR_Y, -1))
              .slot2D(69.5 + 2 * BAR_MARGIN, 24.6 + 2 * BAR_MARGIN).extrude(BACK + 2))
    shell = shell.cut(camera)

    # Recess from the inside only. Separate rounded landmarks for both rocker ends.
    for y, length in KEYS:
        pocket = (cq.Workplane("YZ", origin=(W/2 - 1, y, KEY_Z))
                  .slot2D(length + 1.8, 5.6).extrude(1 + .5 + KEY_AIR)
                  .edges(">X").chamfer(.55))
        shell = shell.cut(pocket)
    for y, length in ((KEYS[0][0], 9), (KEYS[1][0]+5, 6), (KEYS[1][0]-5, 6)):
        bump = (cq.Workplane("YZ", origin=(SIDE-.2, y, KEY_Z))
                .slot2D(length, 2.4).extrude(.65).edges(">X").fillet(.55))
        shell = shell.union(bump)

    # Rounded rectangular plug access, separate acoustic windows.
    for x, sign, width, high, radius in (
        (0, -1, 14, 7.2, 2.2), (-17.5, -1, 13.6, 4.4, 2),
        (17.5, -1, 13.6, 4.4, 2), (25, 1, 5.2, 4, 1.9)
    ):
        hole = (cq.Workplane("XY", origin=(x, sign * END, PORT_Z))
                .box(width, 8, high).edges("|Y").fillet(radius))
        shell = shell.cut(hole)
    return shell.faces(">Y or <Y").edges("%CIRCLE").fillet(.35)


result = build()


def installed():
    phone = (cq.importers.importStep(str(PHONE))
             .rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, GLASS)))
    return cq.Assembly(name="fit").add(result, name="TPU").add(phone, name="Pixel")


def view(title, direction, up=(0, 1, 0)):
    return Inspection(installed(), View(Camera(direction, up=up), frame=Frame(margin_mm=4),
                      colors=(("TPU", "#006969"), ("Pixel", "#87552c"))),
                      purpose="Seated STEP reference in first TPU shell", title=title)


inspections = {
    "front": lambda: view("Screen lip and covered controls", (.65, -.55, 1)),
    "back": lambda: view("Rear  /  uninterrupted back and camera cutout", (0, 0, -1)),
    "ports": lambda: view("Bottom  /  plug and audio", (0, -1, .08), (0, 0, 1)),
    "top": lambda: view("Top  /  microphone", (0, 1, .08), (0, 0, 1)),
}
