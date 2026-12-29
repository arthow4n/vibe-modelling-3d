"""Features on the feeding head. Shapes are grown into the skull, not inlays."""
from math import cos, sin, tau

from model.squirrel.skin import oval, skin


def lean(shape, *, pitch=0, roll=0, yaw=0):
    for angle, axis in ((pitch, (0, 1, 0)), (roll, (1, 0, 0)), (yaw, (0, 0, 1))):
        if angle:
            shape = shape.rotate((0, 0, 0), axis, angle)
    return shape


def cushion(x, y, z):
    """A blunt, rounded ovoid with planar end patches smaller than a bead."""
    return oval([(h*z, 0, 0, r*x, r*y) for h, r in (
        (-1, .08), (-.997, .32), (-.68, .83), (0, 1.08),
        (.68, .83), (.997, .32), (1, .08)
    )])


def both(near):
    """Pair a feature across the sagittal plane."""
    return near, near.mirror('XZ')


def eye():
    # Start inside the skull. Roll an upper and lower lid over a domed
    # eye in one surface. The groove between them catches a shadow even
    # when the print is all one colour. X+ corner leads into the muzzle.
    rings = []
    for x, z, depth, hood in (
        (4.3, 3.9, -3.1, 0), (5.85, 4.5, -1.66, 0),
        (4.62, 3.69, -.45, .13), (4.0, 3.26, .21, .27),
        (3.58, 2.86, .33, .24), (3.28, 2.64, -.36, .05),
        (2.97, 2.4, -.43, 0), (2.84, 2.45, .54, .01),
        (2.3, 2.07, 1.03, .02), (1.37, 1.41, 1.35, 0),
        (.65, .63, 1.48, 0), (.14, .13, 1.5, 0),
    ):
        ring = []
        for i in range(20):
            a = tau * i / 20
            u, v = cos(a), sin(a)
            ring.append((x*u*(1.04 + .09*u), -depth - hood*v, z*v*(1 + .08*v - .21*u)))
        rings.append(ring)
    return lean(skin(rings), pitch=17, roll=-20, yaw=30).translate((31.2, -9.83, 54.9))


def pinna():
    # The base blends into the temple. A dished relief opens obliquely
    # forwards. Leave a broad rim instead of a thin pointed tip.
    outer = oval([
        (54, 19.4, -7, 2, 1.2), (57, 19.8, -8.3, 4.8, 3.7),
        (62, 18.8, -9, 4.5, 3.8), (66.5, 17.7, -9.6, 3.2, 3.2),
        (69.9, 17.2, -10.2, 2, 2.1), (70.6, 17.2, -10.2, .5, .5)
    ])
    inner = lean(cushion(2.4, 2.58, 5.35), pitch=-14, roll=4, yaw=20)
    return outer.cut(inner.translate((20.15, -11.48, 64.03)))


def nose():
    pad = oval([
        (45.65, 43.3, 0, .6, .5), (46.3, 43.75, 0, 1.42, 1.67),
        (47.15, 43.6, 0, 2.13, 3.12), (48.5, 43.2, 0, 2.0, 3.34),
        (49.5, 42.8, 0, 1.5, 2.4), (49.93, 42.1, 0, .52, .9)
    ])
    nostril = lean(cushion(1.42, .52, .48), pitch=13, roll=-26, yaw=-56).translate((44.81, -2.12, 47.39))
    return pad.cut(*both(nostril))


def lip():
    # Lift the upper face of the crease out through the cheek. A
    # round-bottomed cutter here left a shelf for supports on the lip.
    path = [(37.3, 6.71, 46.68), (38.25, 6.04, 46.23), (39.5, 5.84, 45.94),
            (40.5, 5.47, 45.58), (41.7, 4.93, 45.37), (42.74, 4.31, 45.21),
            (43.45, 4.25, 45.07), (43.8, 4.54, 45.02)]
    section = [(-1.56, -.53), (-.41, -.36), (.46, -.13), (.79, 0),
               (.51, .24), (-.11, .86), (-1.4, 1.84), (-2.02, 1.29)]
    return skin([[(x, -y+d, z+h) for d, h in section] for x, y, z in path])


def head(skull):
    whisker_pad = lean(cushion(4.76, 3.39, 3.24), pitch=8, yaw=18).translate((39.72, -2.68, 45.51))
    cheeks = skull.fuse(*both(eye()), *both(pinna()), *both(whisker_pad), nose())
    # Lift the chin just enough to see the acorn up against the muzzle.
    raised = cheeks.rotate((20, 0, 52), (20, 1, 52), -5.2)
    return raised.cut(*both(lip()))
