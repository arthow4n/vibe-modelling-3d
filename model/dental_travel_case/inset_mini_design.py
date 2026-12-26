"""A closed, full-section lock demonstrator. Keep the parent assembly datums."""
from functools import cache

import cadquery as cq

import inset_design as lock

END = 1.0
BOTTOM = lock.CASE.seam - 23
TOP = lock.CASE.seam + lock.CASE.lap + 2


def close_end(part, *, plane, direction):
    """Close the crop with the real exterior outline, including the lid taper."""
    clip = lock.block(-45, 45, -45, 45, BOTTOM+END, TOP-END)
    ring = part.section(plane).val()
    outside = max(ring.Wires(), key=lambda w: w.Length())
    plate = cq.Workplane(obj=cq.Solid.extrudeLinear(outside, [], (0, 0, direction*END)))
    plate = plate.edges('<Z' if direction < 0 else '>Z').chamfer(.4)
    return part.intersect(clip).union(plate).clean()


@cache
def shells():
    body, lid = lock.shells()
    return (close_end(body, plane=BOTTOM+END, direction=-1),
            close_end(lid, plane=TOP-END, direction=1))


@cache
def print_body():
    return close_end(lock.print_body(), plane=BOTTOM+END, direction=-1)


def layout():
    _, lid = shells()
    return (cq.Assembly(name='mini_crossbolt')
            .add(print_body().translate((55, 60, -BOTTOM)), name='body')
            .add(lid.rotate((0, 0, 0), (1, 0, 0), 180)
                 .translate((150, 60, TOP)), name='lid')
            .add(lock.bolt().translate((100, 95, lock.HEIGHT/2-lock.Z)), name='slide'))


def pose(*, travel, lift):
    assembly = cq.Assembly(name='demo')
    body, lid = shells()
    assembly.add(body, name='body')
    if lift is not None:
        assembly.add(lid.translate((0, 0, lift)), name='lid')
    assembly.add(lock.bolt().translate((-travel, 0, 0)), name='slide')
    return assembly
