"""L20 skins, inside the casing. Shape and placement in mm.

Use uncut envelopes for quick first-assembly and handling checks. Every pocket
is strictly inside the material. The print bed includes all the enclosed air.
"""
from functools import cache
import cadquery as cq

from model.sunglasses_slide import slide as s
from model.tpu_damping_box.l20_standard import TOTAL, floor_void

TAPE = .2
SEAT = s.FLOOR + TAPE
RIM = 63.8
PAD = s.CEILING + s.GAP + .1


@cache
def core(width, height):
    return floor_void(width, height).val()


def wall(width, z0, z1, inner_y):
    """Rotate a standard panel into a long wall, retaining 4 mm edge lands."""
    slab = core(width, z1-z0).rotate((0, 0, 0), (1, 0, 0), -90)
    return slab.translate((0, inner_y, (z0+z1)/2))


def end_panels(z0, z1):
    right = wall(64, z0, z1, 77.2).rotate((0, 0, 0), (0, 0, 1), -90)
    return [right, right.mirror("YZ")]


def perforate(part, voids):
    return part.cut(cq.Compound.makeCompound(voids)).clean()


@cache
def cup(*, hollow):
    base = s.well(2.8, SEAT, RIM).cut(s.well(2.8+TOTAL, SEAT+TOTAL, RIM+1))
    base = base.edges('>Z').fillet(.48)
    if not hollow:
        return base
    # Keep the changing section, rounded corners and wall ends solid.
    cavities = [core(158.4, 78.4).translate((0, 0, SEAT)),
                wall(144, SEAT, RIM, 37.2),
                wall(144, SEAT, 16., -39.2),
                wall(144, 32., RIM, -49.2),
                *end_panels(SEAT, RIM)]
    return perforate(base, cavities)


@cache
def roof(*, hollow):
    part = s.box(-77.9, 77.9, -47.8, 37.8, 0, TOTAL).edges('|Z').fillet(5.9)
    part = part.edges('>Z').fillet(.4)
    if hollow:
        part = perforate(part, [core(155.8, 85.6).translate((0, -5., 0))])
    return part.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, 0, PAD+TOTAL))


def layout():
    base = cup(hollow=True).translate((0, 0, -SEAT))
    lid = roof(hollow=True).rotate((0, 0, 0), (0, 1, 0), 180)
    lid = lid.translate((0, 99., PAD+TOTAL))
    return cq.Assembly(name='pads').add(base, name='cup').add(lid, name='roof_pad')
