"""One half abruptly picked up. Same small-motion approximation as catch.py.

For a step in acceleration, the base can travel through the slack before
the two noses meet. Compare work throughout, rather than only peak force.
"""

from math import hypot

import numpy as np

from catch import fillet, run
from shell import BLADE_RADIUS, FINGER_POINTS, KEY_EDGE, NOSE_RADIUS, PIVOT


def step(modulus, friction, extra, play=0, intervals=8000):
    """Prescribe lid acceleration. Hinge moment comes from the hanging half."""
    x, z = fillet(FINGER_POINTS[3:6], NOSE_RADIUS)
    u, v = fillet(KEY_EDGE[1:], BLADE_RADIUS)
    radius = NOSE_RADIUS + BLADE_RADIUS
    crest = z - v + play

    def slope(a, b):
        return abs((a[0] - b[0]) / (a[1] - b[1]))

    def tangent(a, b):
        m = min(slope(*a), slope(*b))
        return radius * m / hypot(1, m)

    # After the tips pass, the contact slides down the opposite flank.
    distance = np.linspace(0, crest + 5.0, intervals + 1)
    gap = crest - distance
    arc = np.clip(
        gap,
        -tangent(FINGER_POINTS[3:5], KEY_EDGE[2:]),
        tangent(FINGER_POINTS[4:], KEY_EDGE[1:3]),
    )
    width = np.sqrt(radius**2 - arc**2)
    slope_here = arc / width
    spread = np.maximum(0, width - (gap - arc) * slope_here + u - x + extra)
    ratio = (slope_here + friction) / (1 - friction * slope_here)
    force = 2 * spread * ratio * (modulus / 1500) / (0.19270 + 0.04141 * ratio)
    if force[-1] or abs(force.max() - run(True, modulus, friction, extra)[0]) > 0.02:
        raise ValueError("Check the release path against the peak calculation")

    # 1 N mm = 1 mJ. The 1.43 N lined base and a 0.4 N frame are as
    # in grip.py. Use small angles and the middle of the contact depth.
    work = np.cumsum((force[1:] + force[:-1]) * np.diff(distance) / 2)
    weight = (1.43 * (PIVOT + 1.4) + 0.4 * (PIVOT + 8.0)) / (PIVOT + 42.75)
    gravity = weight * distance[1:]
    return {
        "mJ": float(max(work)),
        "mJ above gravity": float(max(work - gravity)),
        "multiple of weight": float(max(work / gravity)),
    }


if __name__ == "__main__":
    for scenario in [
        (900, 0.15, -0.15),
        (1500, 0.15, 0),
        (1500, 0.30, 0),
        (1500, 0.45, 0),
        (2100, 0.45, 0.15),
        (900, 0.15, -0.15, 0.2),
    ]:
        result = step(*scenario)
        fine = step(*scenario, intervals=32000)
        if max(abs(fine[k] - v) for k, v in result.items()) > 0.001:
            raise ValueError("Refine the travel spacing")
        print(scenario, {k: round(v, 2) for k, v in result.items()})
