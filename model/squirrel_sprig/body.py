"""Sprig. PETG body on its natural footprint, dimensions in mm."""
import cadquery as cq
from brush import SOLE, socket
from face import details
from skin import blank


def seated_body():
    floor = cq.Solid.makeBox(160, 160, 20, (-80, -80, -20))
    trimmed = blank().cut(floor)
    # Continue the exact seated outline vertically for the first four
    # layers. This gives the first expanding contour a full-width base and
    # puts the planar underside below the cut patches' bounding extrema.
    base, = [f for f in trimmed.Faces() if f.geomType() == 'PLANE'
             and abs(f.Center().z) < 1e-5]
    pad = cq.Solid.extrudeLinear(base.outerWire(), base.innerWires(), (0, 0, -SOLE))
    piece = details(trimmed.fuse(pad)).cut(socket()).translate((0, 0, SOLE))
    if not piece.isValid() or len(piece.Solids()) != 1:
        raise ValueError('The seat and face must leave one valid solid')
    return piece.Solids()[0]


result = seated_body()
