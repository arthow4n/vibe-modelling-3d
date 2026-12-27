"""Print the frame with the broad continuous spine on the bed. Units mm."""

from math import hypot

import cadquery as cq

from sizing import Design

# Fixed after comparing the shortest passing layouts in sizing.py.
FRAME = Design(pivot=17.5, seat=15.4, stop=9.8)
PITCH = 84.
STARTS = (0., PITCH, 2*PITCH)
RIGHT = STARTS[-1]+80
RIM = FRAME.seat+1.4


def outline():
    # The long scallops uncover the five thin patches. At the far edge a
    # shorter opening admits the driver even at the bottom of its stroke.
    path = [(-5, -5, 5)]
    for x in STARTS:
        path.extend(((x+7, -5, 4), (x+7, FRAME.ledge, 5),
                     (x+22, FRAME.ledge, 3), (x+22, 27, 4),
                     (x+58, 27, 4), (x+58, FRAME.ledge, 3),
                     (x+76.8, FRAME.ledge, 5), (x+76.8, -5, 4)))
    path.extend(((RIGHT+5, -5, 4), (RIGHT+5, 55, 10)))
    for x in reversed(STARTS):
        path.extend(((x+60, 55, 3.6), (x+60, 45, 4),
                     (x+20, 45, 4), (x+20, 55, 3.6)))
    path.append((-5, 55, 10))
    return path


def rounded_footprint(path):
    """Tangent arcs at right angles, including re-entrant corners."""
    def inset(corner, neighbour):
        x, y, r = corner
        dx, dy = neighbour[0]-x, neighbour[1]-y
        length = hypot(dx, dy)
        if length <= r+neighbour[2] or dx*dy:
            raise ValueError(f'Check radii and tangents at {corner}')
        return x+r*dx/length, y+r*dy/length

    wire = cq.Workplane("XY")
    for i, vertex in enumerate(path):
        x, y, _ = vertex
        start = inset(vertex, path[i-1])
        end = inset(vertex, path[(i+1) % len(path)])
        mid = tuple(b+(u+v-2*b)*(1-2**-.5) for u, v, b in zip(start, end, (x, y)))
        wire = (wire.lineTo(*start) if i else wire.moveTo(*start)).threePointArc(mid, end)
    return wire.close()


def build():
    body = rounded_footprint(outline()).extrude(RIM)
    body = body.faces('<Z').edges().chamfer(.55)
    body = body.faces('>Z').edges().fillet(.9)
    for x in STARTS:
        # Use the same bore for the two cuts. The step at the rear edge
        # of the central land is the working contact, keep its corner sharp.
        pocket = (cq.Workplane('XY', origin=(x+40, 25, FRAME.stop))
                  .rect(80+2*FRAME.play, 50+2*FRAME.play)
                  .extrude(RIM-FRAME.stop+1).edges('|Z').fillet(3.2))
        high = pocket.translate((0, 0, FRAME.seat-FRAME.stop))
        well = cq.Workplane('XY', origin=(x+40, 50-FRAME.pivot, 0)).box(
            90, 30, RIM+2, centered=(True, False, False))
        # Form a 45 degree entry on the cutter. Trying to round every
        # edge after the openings meet leaves very short edges at the toes.
        mouth = (cq.Workplane('XY', origin=(x+40, 25, RIM-.4))
                 .rect(80.8+2*FRAME.play, 50.8+2*FRAME.play)
                 .extrude(2).edges('|Z').fillet(3.6)
                 .faces('<Z').edges().chamfer(.4))
        body = body.cut(high).cut(pocket.intersect(well)).cut(mouth)
    return body.val()


result = build()
