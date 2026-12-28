"""Two ways to accidentally drive the collar. Sample the rigid contacts in mm.

Use the unbridged parts. A free geometric path can still stick.
"""

from math import atan, degrees

from model.pixel_grip import joint as g


def fold(hoop, angle, rise=0):
    h = g.DECK - g.grip.DECK + g.captive.AXIS
    return hoop.rotate((0, g.OFFSET, h), (1, g.OFFSET, h), angle).translate((0, 0, rise))


def limit(hoop, base, dial, sign, rise):
    # Bracket the first contact in a neighbourhood of the intended fold.
    lo, hi = 77.0, 101.0
    assert fold(hoop, sign * lo, rise).distance(base) > 0.00001
    assert fold(hoop, sign * hi, rise).distance(base) < 0.00001
    for _ in range(12):
        angle = (lo + hi) / 2
        if fold(hoop, sign * angle, rise).distance(base) < 0.00001:
            hi = angle
        else:
            lo = angle
    item = fold(hoop, sign * lo, rise)
    height = max(item.BoundingBox().zmax, base.BoundingBox().zmax) - g.LOCK
    return sign * lo, item.distance(dial), height


def contact(dial):
    free = g.hoop(stop=False).val()
    flat = fold(free, 90)
    held = fold(free, 93)
    overlap = held.intersect(dial).Volume()
    print("Flat clearance, forced overlap", flat.distance(dial), overlap, flush=True)
    assert flat.distance(dial) > 0.98 and overlap > 10
    assert held.BoundingBox().zmin > g.LOCK + 2
    hoop, base = g.hoop().val(), g.rotor().val()
    for sign in (-1, 1):
        for rise in (0.0, 0.327, -0.327):
            a, gap, height = limit(hoop, base, dial, sign, rise)
            print(
                f"Pin {rise:+.3f}, fold {a:.2f}°, dial gap {gap:.3f}, height {height:.2f}",
                flush=True,
            )
            assert gap > 0.5 and 79 < abs(a) < 92
            if not rise:
                assert height < 10


def tip(dial, turn, near, far):
    # A virtual press at each end of the contact diameter. Both are positive
    # towards the phone. The dial turns in its own plane before applying tilt.
    roll = degrees(atan((near - far) / (2 * g.TAB)))
    body = dial.rotate(*g.AXIS, turn).rotate((0, 0, 0), (1, 0, 0), roll)
    return body.translate((0, 0, -g.LOCK - (near + far) / 2))


def guides(dial):
    square, ramp = (g.receiver(ramps=v).val() for v in (False, True))
    frozen = tip(dial, 6, 0.81, 0.05)
    assert frozen.intersect(ramp).Volume() > 0.3
    for a in (0, 1.65, 2, 4, 6, 8, 10, 26, 38, 40):
        drop = 0.05 + 0.76 * min(a / 8, 1)
        item = tip(dial, a, 0.81, drop)
        assert item.BoundingBox().zmin > -3.32
        gap = item.distance(ramp)
        assert gap > 0.05
        if a == 4:
            assert item.intersect(square).Volume() > 0.5
        print(f"Turn {a:g}°, far drop {drop:.3f}, receiver gap {gap:.3f}", flush=True)


if __name__ == "__main__":
    part = g.dial().val()
    contact(part)
    guides(part)
