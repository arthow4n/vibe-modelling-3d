"""Shared inspection-only packing profiles. Millimetres, handle and cap at Z = 0.

Stations follow docs/objects/dental-cup.mjs (upright, without the stand's tilt).
Use a full bristle block in mechanical checks. Fine tufts in the coloured views
show orientation. Only overall dimensions are reported measurements.
"""
from functools import cache

import cadquery as cq

BRUSH_LENGTH, TUBE_LENGTH = 255., 160.
HANDLE, CAP = 30., 30.


def rings(rows):
    contours = []
    for z, rx, ry in rows:
        path = cq.Workplane("XY", origin=(0, 0, z))
        contours.append((path.circle(rx) if rx == ry else path.ellipse(rx, ry)).val())
    return cq.Solid.makeLoft(contours, True)


@cache
def brush(diameter=HANDLE):
    r = diameter/2
    if not 27 <= diameter <= 30:
        raise ValueError("Check the measured handle range")
    handle = (cq.Workplane("XZ").polyline([
        (0, 0), (r-2, 0), (r-.7, .6), (r, 2), (r, 128), (r-.3, 138),
        (r-1, 151), (r-2.6, 159), (r-4, 164), (10.05, 165), (10.05, 166.4),
        (10, 168), (8, 175), (6.3, 182), (4.3, 212), (4.1, 222), (4.4, 227), (0, 227),
    ]).close().revolve())
    head = rings([(227, 4.4, 4.4), (231, 6, 4), (236, 7.5, 4), (249, 7.5, 4),
                  (253, 5.6, 3.8), (BRUSH_LENGTH, 2, 2)])
    tuft = cq.Workplane("XY").box(11, 18.9, 22.).translate((0, -11.45, 240.6)).edges("|Y").fillet(1.7)
    switch = cq.Workplane("XZ", origin=(0, -r+1.6, 115)).ellipse(5.4, 8.2).extrude(2.)
    return handle.union(cq.Workplane(obj=head)).union(tuft).union(switch).val()


@cache
def paste():
    tube = rings([(21, 11., 11.), (22, 14., 14.), (25, 18.9, 18.9), (28, 20., 20.),
                  (35, 20., 20.), (54, 20.5, 19.), (85, 21.8, 16.), (118, 23.5, 13.),
                  (140, 25.8, 7.5), (155, 27.5, 1.15)])
    # Full rectangular seal at the end of the taper. Use the thicker edge throughout.
    seam = cq.Workplane("XY").box(55., 2.1, 5.).translate((0, 0, TUBE_LENGTH-2.5)).edges("|Z").fillet(.7)
    cap = cq.Workplane("XY").circle(CAP/2).extrude(21).edges(">Z or <Z").fillet(1.5)
    return cap.union(cq.Workplane(obj=tube)).union(seam).val()
