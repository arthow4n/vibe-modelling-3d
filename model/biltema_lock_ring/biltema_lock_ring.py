"""One-piece TPU trial ring for the Biltema 27-0643 U-lock. Units are mm."""

import cadquery as cq

# Approximate shackle measurements. Verify the gap with the lock fully seated.
SHAFT_DIAMETER = 16.0
AXIAL_GAP = 8.7

# First-fit choices. A negative axial allowance shortens the ring for clearance.
DIAMETRAL_CLEARANCE = 0.4
RADIAL_WALL = 4.2
AXIAL_ALLOWANCE = 0.1

bore_radius = (SHAFT_DIAMETER + DIAMETRAL_CLEARANCE) / 2
length = AXIAL_GAP + AXIAL_ALLOWANCE
if min(SHAFT_DIAMETER, AXIAL_GAP, RADIAL_WALL, length) <= 0 or DIAMETRAL_CLEARANCE < 0:
    raise ValueError("Use positive dimensions and nonnegative bore clearance.")

# Keep both annular faces flat and interchangeable for external seating.
result = (
    cq.Workplane("XY")
    .circle(bore_radius + RADIAL_WALL)
    .circle(bore_radius)
    .extrude(length)
)
