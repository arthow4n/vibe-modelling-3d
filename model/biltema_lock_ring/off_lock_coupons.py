"""Off-lock TPU thickness samples only. No verified seat. Do not install."""

import cadquery as cq

from ring_dimensions import NOMINAL_DIAMETER

OUTSIDE = 18.0
EDGE_GAP = 12.0
if not 0 < NOMINAL_DIAMETER < OUTSIDE:
    raise ValueError("A positive radial band is required.")

offset = (OUTSIDE + EDGE_GAP) / 2
result = cq.Assembly(name="off_lock_coupons")
for x, thickness in ((-offset, 0.20), (offset, 0.30)):
    coupon = cq.Workplane("XY").circle(OUTSIDE / 2).circle(NOMINAL_DIAMETER / 2).extrude(thickness)
    result.add(coupon, name=f"microns_{round(1000 * thickness)}", loc=cq.Location((x, 0, 0)))
