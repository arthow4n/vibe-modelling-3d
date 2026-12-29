"""A vertical brush with the tip folded forwards over the back.

The bed is the annular bearing face. The pin axis passes through (0, 0).
In the centre position +X points towards the animal's nose.
"""
from math import cos, sin, tau

from model.squirrel.lock import FIT, socket
from model.squirrel.skin import skin

# Height, back and front X, half-width, relief, sweep of the tufts in
# radians. Keep a quiet round skirt through the first few layers.
PROFILE = (
    (0,   -9.6,   9.6,  9.6, 0,    0),
    (.6, -10.2,  10.2, 10.2, 0,    0),
    (3,  -10.8,  10.3, 10.2, .1,   0),
    (9,  -12.7,  10.1, 10.3, .32, -.13),
    (16, -13.2,   9.97, 10.4, .53, -.22),
    (22, -12.85,  10.7, 10.6, .60, -.32),
    (29, -12.25,  12.4, 11.55,.74, -.36),
    (35, -13.3,  14.2, 12.7, .86, -.23),
    (41, -16.1,  18.2, 13.9, 1.0,  .02),
    (47, -18.0,  23.6, 15.4, 1.2,  .30),
    (53, -18.4,  29.5, 16.2, 1.35, .50),
    (60, -16.5,  35.6, 17.0, 1.4,  .57),
    (66, -12.3,  37.4, 16.4, 1.45, .44),
    (72,  -6.0,  36.1, 14.7, 1.35, .18),
    (77,    .6,  32.8, 11.6, 1.1, -.18),
    (80,   6.4,  26.9,  8.9, .8,  -.4),
    (82,  10.3,  21.9,  4.1, .52, -.54),
    (82.6,14.3,  17.7,  1.4, .18, -.58),
    (82.7,15.8,  16.5,   .4, 0,   -.59),
)


def brush():
    # Fan the ridges away from the spine of the brush on both flanks.
    # Modulate their depth and spacing so groups disappear and reappear
    # around the curl. Keeping these *inside* the cage makes one skin.
    rings = []
    n = 60
    scale = 3 / (2 + cos(tau / n))
    for z, back, front, width, relief, sweep in PROFILE:
        ring = []
        for i in range(n):
            a = tau * i / n
            wave = a + .052*sin(4*a - .068*z) + .053*sin(.25*z + 2*a)
            locks = (.77*cos(15*wave - .02*z) + .57*sin(9*wave + .19*z)
                     - .34*cos(21*wave - .12*z) + .48*sin(6*a + .28*z))
            angle = a + sweep * sin(a) + .046*sin(.22*z + 5*a)*relief
            x = (back + front) / 2 + ((front - back) / 2 * scale + relief * locks) * cos(angle)
            y = (width * scale + relief * locks) * sin(angle)
            ring.append((x, y, z))
        rings.append(ring)
    return skin(rings)


def tail(joint=FIT):
    return brush().cut(socket(joint))
