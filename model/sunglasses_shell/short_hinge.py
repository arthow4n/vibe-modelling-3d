"""Printed E with a shallower back. Preserve cavity, edges and all front parts."""

import cadquery as cq
from shell import PIVOT, SEAM, box, hinge, turn

from model.sunglasses_case import e_closure as latch

CENTRES = (-30, 30)  # Keep the spacing of the printed case.


def half():
    outer = box(-82, 82, -42, 42, 0, SEAM).edges("|Z").fillet(10).edges("<Z").chamfer(2)
    cavity = box(-79, 79, -39, 39, 3, SEAM + 1).edges("|Z").fillet(7)
    return outer.cut(cavity).edges(">Z").fillet(0.6)


def plate(trial=False):
    base = half()
    if trial:
        # Keep both bearings on real back walls, with flat feet on the bed.
        base = base.intersect(box(-44, 44, 32, 45, -1, 36).edges("|Z").fillet(1.7))
    lid = base.mirror("XY", (0, 0, SEAM))
    for x in CENTRES:
        socket, ears = hinge(x)
        # As on E, cones belong to the base and sockets to the lid.
        base = base.union(ears.mirror("XY", (0, 0, SEAM)))
        lid = lid.union(socket.mirror("XY", (0, 0, SEAM)))
    lid = turn(lid, 180)
    parts = []
    if not trial:
        dz = SEAM - latch.REFERENCE_SEAM
        dy = 42 - latch.REFERENCE_DEPTH / 2
        base = base.union(latch.receiver().translate((0, -dy, dz)))
        lid = lid.union(latch.loop().translate((0, 2 * (PIVOT - latch.REFERENCE_HY) + dy, dz)))
        keeper = latch.keeper().rotate((0, 0, 0), (0, 1, 0), -90).translate((125.4, 22.1, 5.5))
        parts.append(keeper.val())
    return cq.Compound.makeCompound([base.val(), lid.val(), *parts])
