"""Smallest PETG test with both rotations, full hoop, receiver and floor.

The four shoes around each part stop short of the overhang and come
away from the underside. Load the whole plate in one piece.
"""

import cadquery as cq

from model.pixel_grip import joint as g


def pad(a, r, R, z, tab):
    strip = g.sector(r, R, a - 44, a + 44, 0, z)
    handle = g.slab(R - 1.6, R + tab, -3.3, 3.3, 0, z).edges("|Z").fillet(1.35)
    return strip.union(g.rotate(handle, a))


def layout(*, full=True):
    plate = cq.Assembly(name="grip_trial")
    put = lambda obj, name, x, y: plate.add(obj, name=name, loc=cq.Location((x, y, 0.0)))
    control = g.rotate(g.dial(), g.TURN / 2)
    fixed = g.stator()
    put(g.bridged(), "hoop", 0, 36)
    # Free underside access. The controls only move once these are removed.
    for j in range(4):
        axis = g.MOUNT + 90 + 90 * j
        shoe = pad(axis, 24.15, 26.7, 1.4, 4.0)
        width = 25.5 if j % 2 else 35.5
        step = g.sector(g.RIM + 0.52, 24.05, axis - width, axis + width, 0, 3.2)
        # Support the outside of each span without fouling the lug tips.
        step = step.union(g.sector(22.94, 24.05, axis - 44, axis + 44, 0, 3.2))
        shoe = shoe.union(step.union(g.sector(23.05, 24.7, axis - 44, axis + 44, 0, 1.4)))
        # Bridge the two heights with a single shoe. The higher step
        # sits under the paddle in its mid-travel printing position.
        if j in (0, 3):
            high = step.intersect(g.sector(16.51, 24.15, 227, 353, -0.5, 6))
            shoe = shoe.union(g.move(high, 0.60))
            shoe = shoe.cut(g.sector(16.5, 28, -87.7, -52.3, 2.6, 7))
        if j == 0:
            shoe = shoe.cut(g.sector(15.7, 20.7, axis - 9.5, axis + 9.5, -1, 6))
        if j in (1, 2):
            # Leave each break point over an opening in the socket,
            # clear of the bearing faces.
            tie = g.slab(17.66, 18.25, -0.37, 0.37, 3.05, 3.57)
            fixed = fixed.union(shoe.union(g.rotate(tie, 30 if j == 1 else 118.2)))
        else:
            tie = g.slab(25.72, 26.31, -0.37, 0.37, 1.25, 1.77)
            control = control.union(shoe.union(g.rotate(tie, 358 if j == 0 else 192)))
    put(fixed, "core", 0, 36)
    put(control, "release", 0, 36)
    if full:
        receiver = g.receiver().rotate((0, 0, 0), (0, 1, 0), 180)
        put(receiver, "receiver", -34.0, -32)
        put(g.move(g.floor(), g.REAR), "floor", 34, -32)
        for j in range(4):
            put(pad(45 + 90 * j, 24.55, 32.4, 1.6, 2.85), "shoe" + str(j), -34, -32)
    return plate


result = layout()
