"""Plain Ø16 TPU trial for the Biltema 27-0643 U-lock. Units are mm."""

import cadquery as cq

from ring_dimensions import NOMINAL_DIAMETER, RING_OUTSIDE_DIAMETER

AXIAL_GAP = 8.7  # Approximate. Verify on the fully seated lock.
AXIAL_ALLOWANCE = 0.1

# Zero nominal diametral allowance. Keep the outside fixed as the bore changes.
bore_radius = NOMINAL_DIAMETER / 2
outer = RING_OUTSIDE_DIAMETER / 2
length = AXIAL_GAP + AXIAL_ALLOWANCE
if not (0 < bore_radius < outer and AXIAL_GAP > 0 and length > 0):
    raise ValueError("Use a positive wall, bore, gap and free length.")

result = cq.Workplane("XY").circle(outer).circle(bore_radius).extrude(length)
