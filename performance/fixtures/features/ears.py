"""Run in the scratch copy described in README.md. Keep these studies out of exports."""
from functools import partial

import cadquery as cq
import numpy as np
from cad_inspection import Camera, Frame, Inspection, Region, View
import brush
import face
import skin

MODE = 'patches'
TITLES = {'patches': 'Untrimmed patches', 'sewn': 'Whole skin', 'finished': 'Finished solid'}
VIEW = View(Camera((0, -1, 0)), Frame(Region((-40, -24, 74), (10, 24, 111)), margin_mm=0))


def form(lift):
    if MODE == 'patches':
        # A polynomial Bézier patch cannot rise above its highest pole.
        # The side view starts at 74 mm. Keep another 3 mm below it.
        faces = []
        for net in skin.nets(lift):
            if not np.isfinite(net).all():
                raise ValueError('Invalid control net')
            if net[:, :, 2].max() + brush.SOLE >= 71.:
                faces.append(cq.Face(skin.patch(net)))
        if not faces:
            raise ValueError('No patches reach the study region')
        shape = cq.Compound.makeCompound(faces)
    elif MODE == 'sewn':
        shape = skin.blank(lift)
    elif MODE == 'finished':
        floor = cq.Solid.makeBox(160, 160, 20, (-80, -80, -20))
        trimmed = skin.blank(lift).cut(floor)
        base, = [f for f in trimmed.Faces() if f.geomType() == 'PLANE' and abs(f.Center().z) < 1e-5]
        pad = cq.Solid.extrudeLinear(base.outerWire(), base.innerWires(), (0, 0, -brush.SOLE))
        shape = face.details(trimmed.fuse(pad)).cut(brush.socket())
        if not shape.isValid() or len(shape.Solids()) != 1:
            raise ValueError('Invalid body')
        shape = shape.Solids()[0]
    else:
        raise ValueError(MODE)
    return shape.translate((0., 0., brush.SOLE))


def inspect(lift):
    part = result if lift == 10.4 else form(lift)
    return Inspection(part, VIEW, f'Top at {part.BoundingBox().zmax:.5f} mm · {len(part.Faces())} faces',
                      f'{TITLES[MODE]} · lift {lift:g} mm')


result = form(10.4)
inspections = {name: partial(inspect, lift)
               for name, lift in [('short', 7.5), ('current', 10.4), ('tall', 13.)]}
