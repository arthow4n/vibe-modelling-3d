"""Study fit only. Swap at this boundary when the shared seat is verified.

The skin has no pivot coordinates or mating offsets baked into it. This
uses the Lookout socket, journals and installed datum directly. Only the
edge selection for Lookout's external 0.65 mm rounding differs, since a
row of spline patches replaces the original long cheek edge.
"""
from model.squirrel_lookout.joint import FIT, PIVOT, journals, pocket


def receive(blank):
    cut, = blank.cut(pocket().translate(PIVOT)).Solids()
    x, _, z = PIVOT
    rim = []
    for edge in cut.Edges():
        b = edge.BoundingBox()
        if (b.xmin > x and b.zmin < z < b.zmax and b.ylen < .001
                and abs(b.ymin-FIT.cheek) < .001):
            rim.append(edge)
    if len(rim) != 1:
        raise ValueError('Check the edge of the cheek at pivot height')
    rounded = cut.fillet(.65, rim)
    body, = rounded.fuse(journals().translate(PIVOT)).Solids()
    if not body.isValid() or len(body.Shells()) != 1:
        raise ValueError('Check the opening and both journal roots')
    return body
