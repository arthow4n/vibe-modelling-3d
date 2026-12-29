"""Reopen the two printed STEP parts. Run with ./execute.py model/squirrel/check_animal.py."""
import json
from pathlib import Path

import cadquery as cq
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

from model.squirrel.check_joint import check, route, samples
from model.squirrel.lock import AXIS, FIT, SEAT, pose


def open_part(path):
    solid, = cq.importers.importStep(str(path)).solids().vals()
    if not solid.isValid() or len(solid.Shells()) != 1:
        raise ValueError(f'Check {path} for a split or enclosed void')
    return solid


def properties(part):
    # Use adaptive quadrature on the large, periodically fluted faces.
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(part.wrapped, props, 1e-7)
    return dict(mm3=props.Mass(), centre_mm=props.CentreOfMass().Coord())


def back_clearance(fixed, brush):
    # Exclude only the intended bearing, its supporting foot and the pin.
    # No animal surface above the seat can be behind this crop.
    cage = cq.Solid.makeBox(100, 100, 100, (AXIS + 8, -50, SEAT + .01))
    animal = fixed.intersect(cage)
    if not animal.isValid() or len(animal.Solids()) != 1:
        raise ValueError('Check where the animal is cropped')
    # Include the unloaded stroke and both sides of the transfer. A small
    # forward shift models the extreme radial float separately.
    points = sorted(set(samples(route(), turn_step=5, lift_step=2)))
    # Measure boundary to boundary. The cropped solid classifier can
    # report an interior point on the cut floor even with the brush
    # entirely above it. The separate full-pair test checks common volume.
    back, = animal.Shells()
    surface, = brush.Shells()

    def gap(a, h):
        placed = surface.moved(pose(a, h)).translate((FIT.radial, 0, 0))
        return back.distance(placed)

    margin, a, h = min((gap(*p), *p) for p in points)
    if margin < 1:
        raise ValueError(f'Less than 1 mm to the body at {a}°, lift {h} mm')
    return dict(samples=len(points), forward_shift_mm=FIT.radial,
                minimum_mm=margin, turn_degrees=a, lift_mm=h)


def inspect(folder):
    body, tail = (open_part(folder/f'{name}.step') for name in ('body', 'tail'))
    return dict(body=properties(body), tail=properties(tail),
                back_clearance=back_clearance(body, tail), joint=check(body, tail))


if __name__ == '__main__':
    print(json.dumps(inspect(Path(__file__).parent), indent=2))
