"""Shared seating dimensions, mm. The outer back is Z zero."""
import cadquery as cq

BACK, WEB, FLANGE_T = 3.4, 1.4, 1.4
BORE, FLANGE = 18.2, 35.8  # radii
PLAY = .30
ROOT, LIP, BED = .45, .25, .2
JOURNAL = BORE - PLAY
BEAD = BORE + .8


def disk(radius, bottom, top):
    return cq.Workplane("XY", origin=(0, 0, bottom)).circle(radius).extrude(top-bottom)


def edge(radius, z):
    """One circular seat edge, identified by radius and plane."""
    return lambda e: (e.geomType() == "CIRCLE" and abs(e.radius() - radius) < 1e-6
                      and abs(e.Center().z - z) < 1e-6)
