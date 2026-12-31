"""Production plates and small local cuts, outside faces against the bed."""
from functools import cache

import cadquery as cq

from model.dental_duo import design as d


def crop(shape, x0, x1, y0, y1):
    part = shape.intersect(d.extent(x0, x1, y0, y1, -1., 55.).val()).clean()
    if not part.isValid() or len(part.Solids()) != 1:
        raise ValueError(f'Check section at {(x0, x1, y0, y1)}')
    return part


@cache
def sample(variant, key):
    """Preserve each tested surface in its installed and its print direction."""
    if key == 'grip':
        return crop(d.body(variant, 'tray'), -112., -94., 13.55, 49.2)
    if variant == 'rail':
        return crop(d.body(variant, key), 23., 119., -60., -44.)
    if key == 'pin':
        return d.pin(1).val().translate((-89., 0., 0.))
    skin = d.body(variant, key)
    # Bring one complete knuckle into line with the button. Two thin
    # floor strips retain the hinge-to-catch distance, without the contents.
    front = crop(skin, -33., 9., -64., -34.)
    rear = crop(skin, 56., 98., 40., 70.).translate((-89., 0., 0.))
    z = 0. if key == 'tray' else 50.-d.FLOOR
    straps = [d.extent(x, x+6., -35., 41., z, z+d.FLOOR).val() for x in (-32., 2.)]
    piece = front.fuse(rear, *straps).clean()
    if not piece.isValid() or len(piece.Solids()) != 1:
        raise ValueError(f'Check trial frame {key}')
    return piece


def orient_lid(shape, height):
    return shape.rotate(d.ORIGIN, d.X, 180.).translate((0., 0., height))


def centred(shape, x, y):
    bbox = shape.BoundingBox()
    return shape.translate((x-bbox.center.x, y-bbox.center.y, -bbox.zmin))


def plate(variant, *, trial):
    if variant not in d.PARTS:
        raise ValueError(variant)
    height = 50. if variant == 'cove' else 52.
    build = sample if trial else d.body
    lower = build(variant, 'tray')
    top = orient_lid(build(variant, 'lid'), height)
    if not trial:
        if variant == 'cove':
            # Bring the front edges together. The hinge ends face out
            # to clear the Q2C's 11 x 16 mm excluded front-left corner.
            def turn(shape, offset):
                return shape.rotate(d.ORIGIN, (0., 0., 1.), 180.).translate((0., offset, 0.))

            parts = [turn(lower, -60.3), turn(top, 60.3),
                     *(d.printed_pin().val().translate((x, 0., 0.)) for x in (-124., 124.))]
        else:
            parts = [lower.translate((0., -63., 0.)), top.translate((0., 63., 0.))]
    elif variant == 'cove':
        parts = [centred(lower, -39., 0.), centred(top, 14., 0.),
                 centred(d.printed_pin().val(), 54., -31.),
                 centred(sample(variant, 'grip'), 54., 5.)]
    else:
        parts = [centred(lower, -16., -13.), centred(top, -16., 13.),
                 centred(sample(variant, 'grip'), 54., 0.)]
    return cq.Compound.makeCompound(parts)


def tube_insert():
    return centred(d.body('cove', 'spacer'), 0., 0.)
