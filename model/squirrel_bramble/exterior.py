"""One continuous skin with flat soles and an uncut seat between the hips."""
import cadquery as cq

from model.squirrel_bramble.sculpt import cage
from model.squirrel_bramble.subdivision import patches, sew


def exterior():
    skin = sew(patches(*cage()))
    # Finish the last four layers as straight pads. On the trimmed skin
    # alone, even an optimal STEP box extends below the toes. Each pad
    # follows the actual section, including the valleys between digits.
    z = .8
    floor = cq.Solid.makeBox(180, 120, 20, (-90, -60, z-20))
    upper, = skin.cut(floor).clean().Solids()
    soles = [f for f in upper.Faces() if f.geomType() == 'PLANE']
    if len(soles) != 5 or any(abs(f.Center().z-z) > 1e-6 for f in soles):
        raise ValueError('Check the four paws and the centre of the rump')
    pads = [cq.Solid.extrudeLinear(f.outerWire(), f.innerWires(), (0, 0, -z)) for f in soles]
    blank, = upper.fuse(*pads).Solids()
    if not blank.isValid() or len(blank.Shells()) != 1:
        raise ValueError('Open seam at the soles or hips')
    return blank
