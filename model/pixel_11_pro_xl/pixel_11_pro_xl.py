"""Provisional exterior, mm. Back facing viewer, +Y toward top, glass at Z=0."""
import cadquery as cq
from cad_inspection import Camera, Frame, Inspection, Label, View

W, H, D = 76.5, 162.7, 8.5
CORNER, ROLL = 12.5, 1.5
BAR_W, BAR_H, BAR_TOP, RISE = 69.5, 24.6, 13.6, 4.0
BAR_X = 0.0
BAR_Y = H / 2 - BAR_TOP - BAR_H / 2
KEYS = (("Power", 46.3, 12.2), ("Volume", 65.3, 21.3))  # top, length
KEY_Z, KEY_WIDTH, PROUD = 4.7, 3.5, 0.5
# Mouth marks only. Recess depth is graphical, never a socket dimension.
MOUTHS = (("Speaker", -17.5, 10.0, 2.0), ("USB-C", 0.0, 9.0, 3.0),
          ("Microphone", 17.5, 10.0, 2.0))
MIC_X, MIC_D = -25.0, 1.3
END_Z, MARK = 4.5, 0.6
LENGTH = 20.0


def build():
    if abs(BAR_X) + BAR_W / 2 > W / 2 - ROLL or not (
        CORNER <= BAR_TOP < H - BAR_H - CORNER and BAR_W > BAR_H > 0
    ):
        raise ValueError("Keep the capsule on the flat back between corner zones")
    phone = (cq.Workplane("XY").box(W, H, D, centered=(True, True, False))
             .edges("|Z").fillet(CORNER).edges("#Z").fillet(ROLL))
    bar = (cq.Workplane("XY", origin=(BAR_X, BAR_Y, D))
           .slot2D(BAR_W, BAR_H).extrude(RISE))
    phone = phone.union(bar)
    for _, top, length in KEYS:
        key = (cq.Workplane("YZ", origin=(-W / 2, H / 2 - top - length / 2, KEY_Z))
               .slot2D(length, KEY_WIDTH).extrude(-PROUD))
        phone = phone.union(key)
    for _, x, width, height in MOUTHS:
        mouth = (cq.Workplane("XZ", origin=(x, -H / 2, END_Z))
                 .slot2D(width, height).extrude(-MARK))
        phone = phone.cut(mouth)
    return phone.cut(cq.Workplane("XZ", origin=(MIC_X, H / 2, END_Z))
                     .circle(MIC_D / 2).extrude(MARK))


result = build()


def coupon(end):
    """Keep the exact assembled end, then turn the planar cut onto the bed."""
    direction = {"top": 1, "bottom": -1}[end]
    if not CORNER < LENGTH < KEYS[0][1]:
        raise ValueError("Retain full corners and stop before the power key")
    cut_y = direction * (H / 2 - LENGTH)
    window = cq.Workplane("XY", origin=(0, cut_y + direction * LENGTH / 2, 0))
    region = window.box(W + 2 * PROUD, LENGTH, 2 * (D + RISE + 1))
    return (result.intersect(region).translate((0, -cut_y, -D / 2))
            .rotate((0, 0, 0), (1, 0, 0), direction * 90))


def exterior(title, direction, labels=(), up=(0, 1, 0), margin=4):
    return Inspection(result, View(Camera(direction, up=up), frame=Frame(margin_mm=margin),
                                   annotations=labels),
                      purpose="Provisional exterior in mm. Estimates per README.", title=title)


def dimensions():
    return exterior("Pixel 11 Pro XL  /  nominal body + estimated island (mm)", (0, 0, 1), (
        Label((0, H / 2, D), f"Body  {W} wide x {H} tall", (-85, -25)),
        Label((BAR_X, BAR_Y + BAR_H / 2, D + RISE), f"Top gap ~{BAR_TOP}", (24, -23)),
        Label((BAR_X, BAR_Y, D + RISE), f"~{BAR_W} x {BAR_H}", (-42, 28)),
        Label((BAR_X - BAR_W / 2, BAR_Y, D), f"Gap ~{(W-BAR_W)/2+BAR_X:g}", (-100, 54)),
        Label((BAR_X + BAR_W / 2, BAR_Y, D), f"Gap ~{(W-BAR_W)/2-BAR_X:g}", (24, 54)),
        Label((0, BAR_Y - BAR_H / 2, D + RISE), f"Rise ~{RISE} above {D} body", (-70, 65)),
        Label((W / 2, -H / 2 + CORNER, D / 2), f"~R{CORNER}", (20, 10)),
    ), margin=15)


inspections = {
    "front": lambda: exterior("Front  /  glass", (0, 0, -1)),
    "back": lambda: exterior("Back  /  camera envelope", (0, 0, 1)),
    "side": lambda: exterior("Side  /  controls", (-1, 0, 0)),
    "top": lambda: exterior(
        "Top  /  looking from +Y   |   back up, +X left", (0, 1, 0),
        (Label((MIC_X, H / 2, END_Z), f"Mic  X {MIC_X:g}", (-65, 64)),),
        up=(0, 0, 1), margin=6),
    "bottom": lambda: exterior(
        "Bottom  /  looking from -Y   |   back up, +X right", (0, -1, 0),
        tuple(Label((x, -H / 2, END_Z), f"{name}  X {x:+g}", (-55, 64))
              for name, x, _, _ in MOUTHS),
        up=(0, 0, 1), margin=6),
    "dimensions": dimensions,
}
