"""Off-lock TPU thickness samples only. No verified seat. Do not install."""

import cadquery as cq

BORE = 16.4  # Illustrative dimensions in mm, not measured lock clearances.
OUTSIDE = 18.0
EDGE_GAP = 12.0
if not 0 < BORE < OUTSIDE:
    raise ValueError("A positive radial band is required.")

offset = (OUTSIDE + EDGE_GAP) / 2
result = cq.Assembly()
for x, thickness in ((-offset, 0.20), (offset, 0.30)):
    coupon = cq.Workplane("XY").circle(OUTSIDE / 2).circle(BORE / 2).extrude(thickness)
    result.add(coupon, name=f"off_lock_{thickness:.2f}", loc=cq.Location((x, 0, 0)))
