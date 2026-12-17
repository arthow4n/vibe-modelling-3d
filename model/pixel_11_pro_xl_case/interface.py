"""Shared seating dimensions, mm. The outer back is Z zero."""
import cadquery as cq

BACK, WEB, FLANGE_T = 3.4, 1.4, 1.4
BORE, FLANGE = 30., 35.  # radii
JOURNAL = BORE - .30
BEAD = BORE + .8


def disk(radius, bottom, top):
    return cq.Workplane("XY", origin=(0, 0, bottom)).circle(radius).extrude(top-bottom)
