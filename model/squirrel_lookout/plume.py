"""One continuous brush with swept locks and a narrow, removable heel."""
from math import atan2, cos, exp, pi, radians, sin, tau

from model.squirrel.skin import skin
from model.squirrel_lookout.joint import FIT, bearing


# Each station runs from the inside to the outside of the bend, in XZ.
# Across the crest the stations tip over until the fur curls down again.
BRUSH = (
    (7.3, -4.8, 14.52, -4.8, 2.45, 0),
    (6.87, -3.65, 16.15, -3.65, 3.8, .03),
    (6.93, -1.6, 17.76, -1.6, 5.2, .08),
    (7.55, 3, 19.8, 3, 6.45, .26),
    (7.17, 8, 22.67, 8, 7.72, .6),
    (5.89, 13, 26.08, 14.4, 9.56, .8),
    (2.58, 18.28, 28.68, 22, 11.84, .89),
    (-2.87, 24.48, 29.33, 30.5, 14.32, 1.07),
    (-8.74, 30.3, 27.5, 36.3, 15.44, 1.2),
    (-13.44, 34.4, 21.3, 42.6, 16.2, 1.23),
    (-17.6, 38.67, 13, 48.51, 16, 1.24),
    (-22.25, 43.56, 3.21, 54.34, 15.7, 1.28),
    (-26.1, 48.26, -6.4, 59.42, 14.11, 1.29),
    (-29.2, 51.86, -16.4, 61.61, 11.56, 1.10),
    (-31.77, 53.95, -24.66, 60.68, 7.65, .56),
    (-33.34, 55.58, -30.67, 59.23, 4.12, .23),
    (-33.96, 56.59, -32.77, 57.96, 1.76, 0),
)


# Angular position, centre station, extent, drift and depth. Stagger
# the ends of the partings so they follow the turn in the brush.
LOCKS = (
    (54, 4, 4, 7, 1.28), (99, 5, 4.3, 5, 1.52),
    (130, 6.5, 3, 4, 1.51), (44, 8, 3.4, 4, 1.72),
    (86, 8.5, 3.6, 6, 2.34), (119, 9.4, 2.7, 5, 2.19),
    (159, 9.6, 3.8, 4, 1.63), (61, 11.8, 3.6, 6, 2.12),
    (98, 12.1, 3.8, 6, 2.66), (131, 12.9, 3.6, 8, 2.62),
    (20, 12.64, 3.7, 3, 2.), (113, 15, 2.6, 8, 1.32),
    (70, 14.62, 1.8, 9, 1.12)
)


def fur(u, j):
    phase = u + .07*sin(5*u+.61*j) + .067*cos(3*u-.64*j)
    wave = .60*sin(8*phase+.54*j) + .36*cos(13*phase-.67*j)
    for start, centre, length, drift, depth in LOCKS:
        t = (j-centre)/length
        if abs(t) >= 1:
            continue
        a = abs(u) - radians(start - (j-centre)*drift + 6*t*t)
        lock = exp(-(a/.19)**2) - 2*exp(-(a/.117)**2)
        wave += depth*lock*(1-t*t)
    return wave


def plume():
    rings = []
    count = 64
    scale = 3/(2+cos(tau/count))
    for j, (a, b, c, d, half, relief) in enumerate(BRUSH):
        row = []
        tilt = atan2(d-b, c-a)
        for i in range(count):
            u = tau*i/count - pi
            r = relief*fur(u, j)
            x = (a+c)/2 + ((c-a)*scale/2+.63*r*cos(tilt))*cos(u)
            z = (b+d)/2 + ((d-b)*scale/2+.63*r*sin(tilt))*cos(u)
            y = (half*scale+r)*sin(u)
            row.append((x, y, z))
        rings.append(row)
    return skin(rings)


def tail(fit=FIT):
    return bearing(fit).fuse(plume()).clean().translate((0, 0, fit.heel))
