"""Biltema off-lock thickness samples, in mm. Never install in the lock."""

import cadquery as cq

LENGTH = 10.00
WIDTH = 6.00
CLIP = 2.00  # Remove one corner of the thicker sample in plan only.
EDGE_GAP = 12.0  # Keep the two samples separate even with 5 mm brims.
if not 0 < CLIP < min(LENGTH, WIDTH):
    raise ValueError("The clipped corner must leave both overall dimensions intact.")

offset = (LENGTH + EDGE_GAP) / 2
x, y = LENGTH / 2, WIDTH / 2
plain = cq.Workplane("XY").rect(LENGTH, WIDTH).extrude(0.20)
clipped = (
    cq.Workplane("XY")
    .polyline([(-x, -y), (x, -y), (x, y - CLIP), (x - CLIP, y), (-x, y)])
    .close()
    .extrude(0.30)
)

result = cq.Assembly(name="flat_coupons")
result.add(plain, name="plain_020", loc=cq.Location((-offset, 0, 0)))
result.add(clipped, name="clipped_030", loc=cq.Location((offset, 0, 0)))
