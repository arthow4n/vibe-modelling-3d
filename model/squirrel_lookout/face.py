"""One-piece face of an alert eastern grey squirrel."""
from math import cos, sin, tau

from model.squirrel.skin import oval, skin


def skull():
    # Sides narrow rapidly from the cheekbones towards the nose.
    rows = [
        (6.75, -23.19, -20.93, 1.18), (9.44, -27.76, -20, 3.39), (10.69, -29.91, -17, 5.1),
        (12.75, -33.44, -16.2, 8.35), (15.64, -38.45, -16, 10.5),
        (18.28, -42.9, -16.3, 11.87), (20.47, -46.4, -16.5, 12.32),
        (22.81, -48.24, -16.5, 12.6), (24.8, -48.15, -17, 12.3),
        (27.5, -46.25, -17, 11.9), (32, -41, -18, 10.2), (35, -36, -20, 8.3),
        (37, -31.6, -22, 5.1), (37.9, -28, -25.5, 1.3)]

    def shape(j, u, x, y):
        # Paired whisker pads grow with the chin.
        bump = (.32, .78, 1.08, .68, .01)[j-4] if 4 <= j <= 8 else 0
        q = abs(y)
        cheeks = min(-x, 1)**3 if x < 0 else 0
        return (x - .101*bump*cheeks*sin(4.4*q)**2,
                y*(1+.11*x-.2*min(x, 0)**2 + .12*cheeks*bump))

    return oval([(z, (a+b)/2, 0, (b-a)/2, d) for z, a, b, d in rows],
                n=36, contour=shape)


def incline(shape, *, rx=0, ry=0, rz=0):
    for axis, angle in [((1, 0, 0), rx), ((0, 1, 0), ry), ((0, 0, 1), rz)]:
        if angle:
            shape = shape.rotate((0, 0, 0), axis, angle)
    return shape


def pebble(x, y, z):
    return oval([(z*h, 0, 0, x*f, y*f) for h, f in
                 [(-1, .08), (-.98, .36), (-.61, .94), (0, 1.03),
                  (.61, .94), (.98, .36), (1, .08)]], n=14)


def pair(piece):
    return piece, piece.mirror('XZ')


def eye():
    # The pale orbital rim and the cornea need separate highlights even
    # in plain filament. A small pit towards the nose catches a shadow.
    rings = []
    for rx, rz, depth, brow in [
        (4.38, 3.77, -3.2, 0), (5.9, 4.65, -2.05, 0),
        (5.30, 4.48, -.82, .12), (4.82, 4.15, -.14, .25),
        (4.02, 3.50, .47, .37), (3.69, 3.18, .27, .33),
        (3.48, 2.92, -.5, .16), (3.24, 2.85, -.39, .03),
        (3.18, 2.84, .49, .02), (2.78, 2.55, 1.47, 0),
        (1.84, 1.76, 1.91, 0), (1.06, 1.02, 2.10, 0), (.24, .24, 2.15, 0)
    ]:
        ring = []
        for i in range(24):
            u, v = cos(tau*i/24), sin(tau*i/24)
            ring.append((rx*u*(1-.05*u), -depth-brow*v, rz*v*(1+.06*v+.14*u)))
        rings.append(ring)
    globe = skin(rings)
    glint = pebble(.83, .78, .76).translate((-.88, -2.16, .85))
    return incline(globe.cut(glint), rx=-21, rz=-26).translate((-37.6, -9.83, 26.8))


def ear():
    outer = oval([
        (29.2, -26.4, -7.2, 2.4, 1.9), (32, -26.6, -8, 4.36, 3.8),
        (35, -26.55, -8.6, 4.18, 3.9), (38.7, -26.3, -9.6, 3.8, 3.8),
        (41.7, -25.5, -10.1, 3.0, 2.86), (43.5, -25, -10, 1.55, 1.94),
        (44.1, -25, -9.8, .47, .68)], n=16)
    dish = incline(pebble(3.2, 2.45, 5.08), ry=12, rz=-48)
    return outer.cut(dish.translate((-28.75, -11.15, 38.44)))


def nose():
    button = oval([
        (20.74, -45.9, 0, .38, .43), (22.17, -46.69, 0, 1.16, 1.29),
        (23.3, -47.26, 0, 1.67, 2.71), (24.5, -47.54, 0, 1.95, 3.24),
        (25.5, -47.35, 0, 1.49, 3.06), (26.2, -46.94, 0, .63, 1.5),
        (26.35, -46.9, 0, .21, .6)], n=16)
    nostril = incline(pebble(1.11, .56, .52), ry=-17, rz=-29)
    return button.cut(*pair(nostril.translate((-49, -1.72, 24.34))))


def lips():
    # The shallow line comes up in the middle under the button nose.
    rows = [
        (0, 21.23, -47.33, .71, .76),
        (1, 20.86, -47.20, .66, .75),
        (2.53, 20.22, -46.27, .61, .78),
        (4, 19.82, -45.13, .59, .79),
        (5.12, 19.65, -43.82, .58, .77),
        (5.68, 19.63, -43.20, .55, .81),
        (6.28, 19.73, -42.57, .54, .82),
        (7.18, 20.20, -42.17, .53, .78),
        (8.05, 21.06, -42.32, .40, .61),
        (8.55, 21.52, -42.09, .18, .21)]
    rows = [(y, z, x-.19, 1.06*h, .84*w) for y, z, x, h, w in rows]
    return oval([(-y, z, x, h, w) for y, z, x, h, w in rows[:0:-1]] + rows, axis='y')


def face():
    return skull().fuse(*pair(eye()), *pair(ear()), nose()).cut(lips())


def head():
    return face().rotate((-21, 0, 0), (-21, 0, 1), 9)
