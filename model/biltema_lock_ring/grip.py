"""Biltema 27-0643 grip trial. All dimensions in mm, shoulder face at Z=0."""

from math import sqrt

import cadquery as cq

from ring_dimensions import NOMINAL_DIAMETER, RING_OUTSIDE_DIAMETER

AXIAL_GAP = 8.7
AXIAL_ALLOWANCE = 0.1
SEAT_WIDTH = 2.25  # Unbroken annulus, independent of the flexible strips.
RADIAL_PRELOAD = 0.35  # Geometric overlap at each strip, not a force.
STRIP_THICKNESS = 1.15
LEAD_OFFSET = 0.6
LEAD_HEIGHT = 1.0
EXIT_THICKNESS = 0.80  # Bring the two 0.42 mm paths together at the last slice plane.
BODY_RECESS = 0.6

length = AXIAL_GAP + AXIAL_ALLOWANCE
outer = RING_OUTSIDE_DIAMETER / 2
seat = outer - SEAT_WIDTH
# The centred free contact circle is smaller than the nominal shaft.
contact = NOMINAL_DIAMETER / 2 - RADIAL_PRELOAD
back = contact + STRIP_THICKNESS
height = length - BODY_RECESS

if not (0 < RADIAL_PRELOAD < LEAD_OFFSET < LEAD_HEIGHT < height / 2
        and 0 < BODY_RECESS < length and 0 < AXIAL_GAP <= length):
    raise ValueError("Keep a clear entry, two ramps, a straight grip and a recessed exit.")
if not (0 < EXIT_THICKNESS <= STRIP_THICKNESS < EXIT_THICKNESS + LEAD_OFFSET):
    raise ValueError("Keep the exit taper within the outward ramp.")
if not (seat / 2 < contact < back < back + LEAD_OFFSET < seat < outer):
    raise ValueError("Keep three separate strips and open relief behind each ramp.")

# Sweep the strip sideways into both roots. Clip the embedded ends inside
# the rim so the outside diameter and full-height seat stay unchanged.
profile = [
    (contact + LEAD_OFFSET, 0), (contact, LEAD_HEIGHT),
    (contact, height - LEAD_HEIGHT), (contact + LEAD_OFFSET, height),
]
outline = profile + [
    (contact + LEAD_OFFSET + EXIT_THICKNESS, height),
    (back, height - LEAD_HEIGHT), (back, LEAD_HEIGHT), (back + LEAD_OFFSET, 0),
]
blank = cq.Workplane("XY").circle(outer).extrude(length)
strip = (
    cq.Workplane("XZ").polyline(outline).close()
    .extrude(sqrt(outer**2 - contact**2), both=True)
    .intersect(blank)
)
result = blank.cut(cq.Workplane("XY").circle(seat).extrude(length))
for angle in (0, 120, 240):
    result = result.union(strip.rotate((0, 0, 0), (0, 0, 1), angle))
