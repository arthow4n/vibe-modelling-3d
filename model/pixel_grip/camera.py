"""Reopen the bed files and test an intentionally large outgoing cone.

The light can start anywhere in a round window plus 1.2 mm radial
allowance. Start 0.6 mm behind the nominal island surface. Allow the
specified diagonal field in every direction. A hit needs a closer look.
The separate 4:3 projection uses a point and a rectangular field.
"""

from math import radians, tan

import cadquery as cq

from model.pixel_grip import jacket as j
from model.pixel_grip import joint as g
from model.pixel_grip.check import bed, separate
from model.pixel_grip.stop import fold


def light(x, radius, field):
    spread = tan(radians(field / 2))
    length = 55
    r = radius + 1.2
    return cq.Solid.makeCone(r, r + length * spread, length, (x, 55.5, -0.6), (0, 0, 1))


def check():
    base, loop, guard, dial, _, _ = separate()
    skin, loose = bed("pixel_case")
    trim = loose.translate((0, j.shell.BAR_Y - 106, -j.TRIM_FOOT))
    fixed = [j.invert(skin), trim] + [g.move(s, -g.LOCK) for s in (base, guard, dial)]
    for name, rays in [
        ("wide", light(-23, 3.9, 82)),
        ("ultra", light(-7.4, 6.3, 123)),
    ]:
        gaps = [p.distance(rays) for p in fixed]
        print(name, "skin, trim, swivel, guard, dial", gaps, flush=True)
        assert min(gaps) > 1.8
        parked = []
        for angle, rise in ((0, 0), (74.32, -0.327), (81, 0), (87.59, 0.327)):
            gap = g.move(fold(loop, angle, rise), -g.LOCK).distance(rays)
            parked.append(gap)
        print(name, "upright, three stops toward USB", parked)
        assert min(parked[1:]) > 12
        if name == "ultra":
            assert parked[0] < 1e-5
        else:
            assert parked[0] > 8


if __name__ == "__main__":
    check()
