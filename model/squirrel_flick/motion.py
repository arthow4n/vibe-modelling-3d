"""Flick. Geometry in mm. X rearward, Z up. Positive turns lift the tip.

The second brush coordinate becomes world Z. Its broad side prints
on the bed, with the three spindle axes parallel to the nozzle axis.
"""
from math import cos, radians, sin


ROOT = (27., 11.)
FIRST = (36., 48.5)
SIDE = 6.4   # world Y at the flat side
PITCH = (23., 23., 22.)
REST = (151., 176., 191.)
TRAVEL = (34., 88., 132.)
PRINT = (15., 30., 32.)
FOLD = (0., 0., 0.)
LIFT = 4.2
DRAW = 24.
# Frame number and relative turns at successive bearings, in degrees.
# These hand-guided poses approximate a visible curve. See notes/field.md.
POSES = (
    (1070, FOLD), (1071, (2., 4., 4.)), (1072, (8., 7., 1.)),
    (1073, (8., 7., 1.)), (1074, (18., 35., 30.)),
    (1075, (22., 48., 41.)), (1076, (23., 51., 49.)),
    (1077, (19., 63., 67.)), (1078, (9., 82., 131.)),
    (1079, (9., 82., 131.)), (1080, (9., 82., 131.)),
    (1081, (12., 70., 122.)), (1082, (12., 70., 122.)),
    (1083, (20., 47., 84.)), (1084, (20., 47., 84.)),
    (1085, (20., 47., 84.)), (1086, (12., 66., 106.)),
)


def advance(point, length, angle):
    u = radians(angle)
    return point[0]+length*cos(u), point[1]+length*sin(u)


def chain(bends):
    """Origins and absolute directions of the three moving pieces."""
    p = FIRST
    angle = 0.
    for turn, direction, length in zip(bends, REST, PITCH, strict=True):
        angle += turn
        yield p, direction-angle
        p = advance(p, length, direction-angle)


def locations(bends):
    frames = list(chain(bends))
    return [p for p, _ in frames] + [advance(frames[-1][0], PITCH[-1], frames[-1][1])]


def turn(shape, angle, xy=(0, 0)):
    if not angle:
        return shape
    return shape.rotate((*xy, 0), (*xy, 1), angle)


def arranged(pieces, bends):
    """Local component axes to a laid-out brush, still flat."""
    base, *links = pieces
    return [base, *(turn(s, a).translate((*xy, 0)) for s, (xy, a) in
                    zip(links, chain(bends), strict=True))]


def from_bed(shapes, bends):
    """Repose the actual flat-print parts around their centres."""
    base, *links = shapes
    return [base, *(turn(s.translate((-x, -z, 0)), b-a).translate((*new, 0))
                    for s, ((x, z), a), (new, b) in
                    zip(links, chain(PRINT), chain(bends), strict=True))]


def upright(flat):
    return flat.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, SIDE, 0))


def draw(t):
    """0 seated, 1 lifted, 2 clear. Reverse for installation."""
    if not 0 <= t <= 2:
        raise ValueError('Expected a withdrawal between 0 and 2')
    return DRAW*max(0, t-1), 0., LIFT*min(1, t)
