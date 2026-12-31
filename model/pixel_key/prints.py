"""One group per material, with a known bed origin at every bearing."""
import cadquery as cq
from model.pixel_key import key as b
from model.pixel_arc.prints import centred

# Place using the swivel centre, and for the ring, the hinge. The ends
# must stay at known coordinates in both the STEP and path checks.
CENTRES = dict(plate=(-76., 0.), shield=(6., 0.), rotor=(84.49, 26.37), ring=(84.95, -47.80),
               key=(84.95, -67.))


def placed(name, shape):
    if name == 'sleeve':
        return centred(b.invert(shape))
    x, y = CENTRES[name]
    if name == 'ring':
        return b.move(b.invert(shape), x, y-b.AXIS, b.HEIGHT+b.CAP)
    if name == 'key':
        return b.move(b.invert(shape), x, y-b.Y, b.ROOF)
    if name == 'rotor':
        return b.move(shape, x, y-b.Y, -b.COVER-b.FREE/2)
    return b.move(shape, x, y, -b.THRUST if name == 'plate' else 0.)


def bed(job):
    builds = {'full': dict(plate=b.plate, shield=b.shield, rotor=b.rotor, ring=b.ring, key=b.key),
              'rim': dict(sleeve=b.sleeve)}
    group = cq.Assembly(name='key_'+job)
    for name, make in builds[job].items():
        piece = placed(name, make())
        assert piece.val().isValid() and len(piece.val().Solids()) == 1
        assert abs(piece.val().BoundingBox().zmin) < .00001
        group.add(piece, name=name, color=cq.Color(b.COLORS[name]))
    return group
