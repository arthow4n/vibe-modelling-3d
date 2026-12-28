"""One frame with the full lever, both thumb pads and two complete hinges.

The bearings are closer together. Rails replace the panels. The frame
cannot reproduce full case stiffness, lid weight, support or pocket fit.
"""

import cadquery as cq

from shell import assemble, blank, box, layout


def frame():
    front = box(-54, 54, -49, -34.5, -1, 36).edges("|Z").fillet(3.8)
    rear = box(-36, 36, 35, 43, -1, 36).edges("|Z").fillet(1.49)
    piece = blank().intersect(front).union(blank().intersect(rear))
    for sign in (-1, 1):
        rail = (
            cq.Workplane("XY")
            .rect(7, 74)
            .workplane(offset=6.8)
            .rect(2, 74)
            .loft(ruled=True)
            .translate((sign * 22, 0, 0))
        )
        piece = piece.union(rail.edges("|Y and >Z").fillet(0.67))
    return piece


result = layout(assemble(frame(), (-24.3, 24.3)))
