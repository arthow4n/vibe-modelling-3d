"""One Q2C bed. +Y points to the camera in use and the rear of the bed."""
import cadquery as cq
from model.pixel_11_pro_xl import pixel_11_pro_xl as phone

INSET = 2.5
BAR_GAP = 2.0
WIDTH = phone.W - 2 * INSET
LENGTH = phone.H - phone.BAR_TOP - phone.BAR_H - BAR_GAP - INSET
RADIUS = phone.CORNER - INSET
BACK_Y = -phone.H / 2 + INSET + LENGTH / 2
THICKNESSES = (5, 10, 15)
GAP = 12.0


def block(thickness):
    return (cq.Workplane("XY").box(WIDTH, LENGTH, thickness, centered=(True, True, False))
            .edges("|Z and <Y").fillet(RADIUS).val())


def position(index):
    return ((index - 1) * (WIDTH + GAP), 0, 0)


result = cq.Compound.makeCompound([block(t).translate(position(i))
                                   for i, t in enumerate(THICKNESSES)])
