"""One frame with the full lever, both thumb pads and two complete hinges.

The bearings are closer together. Rails replace the panels. The frame
cannot reproduce full case stiffness, lid weight, support or pocket fit.
"""

import cadquery as cq

from shell import assemble, blank, box, layout


def frame():
    # Keep the inclined thumb shelf on the working side of each half.
    # Crop the opposite side beyond the catch. Both bearings still turn.
    front = box(-51, 26, -49, -35.8, -1, 36).edges("|Z").fillet(5.5)
    rear = box(-36, 36, 36, 43.5, -1, 36).edges("|Z").fillet(1.75)
    piece = blank().intersect(front).union(blank().intersect(rear))
    for sign in (-1, 1):
        rail = (
            cq.Workplane("XY")
            .rect(4.75, 76)
            .workplane(offset=6.4)
            .rect(1.38, 76)
            .loft(ruled=True)
            .translate((sign * 16, 0, 0))
        )
        piece = piece.union(rail.edges("|Y and >Z").fillet(0.48))
    return piece


result = layout(assemble(frame(), (-24.3, 24.3)))
