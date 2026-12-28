"""Access to V10's collar beneath the upright hoop, in rear-view mm.

A rigid ball centred normal to a groove is a control for obstructions in
a proposed pad placement. This does not model supple skin, an angled
finger, a nail, turning friction, or the possibility of changing grip.
"""

from functools import cache
from math import cos, radians, sin

import cadquery as cq

from model.pixel_11_pro_xl_case import check_covered as previous


@cache
def distance(angle, radius, height):
    theta = radians(angle)
    point = cq.Vertex.makeVertex(radius * cos(theta), radius * sin(theta), height)
    return min(previous.body(part).distance(point) for part in ("upright", "carrier"))


def screen(path, pad, direction=0, height=1.8):
    # The V10 view raises the swivel 0.05 above the check_covered datum.
    return min(distance((a - direction) % 360, r, height + pad - 0.05) - pad for a, r in path)


def controls(radius, angles, steps):
    return [(a + t, radius) for t in steps for a in angles]


if __name__ == "__main__":
    v10 = controls(14.78, (-52, -143), range(0, 39, 2))
    reserve = controls(20, (-20, 160), range(0, 41, 2))
    last = screen([(-52 + 36, 14.78)], 7.5)
    print("V10 second-last sample", last, flush=True)
    assert -4.70 < last < -4.66
    for pad in (6, 7.5, 9.5):
        old = screen(v10, pad)
        best = max((screen(v10, pad, s), s) for s in range(0, 180, 5))
        new = screen(reserve, pad, 90)
        assert best[0] < -1.8 and new > 3.8
        print(
            "Pad",
            pad,
            "V10 horizontal axle",
            old,
            "best of 36 orientations",
            best,
            "outboard",
            new,
            flush=True,
        )
