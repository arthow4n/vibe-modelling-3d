"""Look for a way to rub the release when folding the ring. Distances in mm.

The old 90° pose cleared but the hand could carry on through 93°. Then
centred bearings passed the stop test while tilted bearings let the ring
hit the cap. Keep both of these counterexamples in the design check.
"""

from model.pixel_grip import joint as g


def fold(hoop, angle, rise=0):
    h = g.DECK - g.grip.DECK + g.captive.AXIS
    return hoop.rotate((0, g.OFFSET, h), (1, g.OFFSET, h), angle).translate((0, 0, rise))


def limit(hoop, base, dial, sign, rise):
    # Bracket first contact in the neighbourhood of the intended fold.
    lo, hi = 70.0, 101.0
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


def tipped(hoop, dial, base, angle):
    # One particular tilt combination. Press the assembly 0.42 towards the
    # floor with the collar 1 degree off its end stop. Let the pin rise to
    # within 0.003 of the roof, with the lock level and both bearings tipped.
    def lean(obj, degrees):
        body = obj.translate((0, 0, -g.LOCK))
        return body.rotate((0, 0, -0.2), (1, 0, -0.2), degrees).translate((0, 0, -0.42))

    control = lean(dial.rotate(*g.AXIS, 1), 0)
    swivel = lean(base, 3.21)
    key = lean(g.stator().val(), 1.31)
    ring = lean(fold(hoop, angle, 0.327), 3.21)
    seat, floor = g.receiver().val(), g.floor().val()
    for part in (ring, swivel, control, key):
        for other in (seat, floor):
            assert part.distance(other) > 0.035
    assert min(swivel.distance(key), key.distance(control), ring.distance(key)) > 0.035
    assert swivel.distance(control) > 0.8
    assert ring.distance(swivel) > 0
    return ring.distance(control), ring.intersect(control).Volume()


def contact(dial):
    free = g.hoop(stop=False).val()
    flat = fold(free, 90)
    held = fold(free, 93)
    overlap = held.intersect(dial).Volume()
    print("Flat clearance, forced overlap", flat.distance(dial), overlap, flush=True)
    # This counterexample uses the current release. Removing two
    # layers from its cheeks reduces the overlap, but 93° still fouls.
    assert flat.distance(dial) > 1 and overlap > 0
    assert held.BoundingBox().zmin > g.LOCK + 2
    hoop, base = g.hoop().val(), g.rotor().val()
    fixed = g.stator().val()
    for sign in (-1, 1):
        for rise in (0.0, 0.327, -0.327):
            a, gap, height = limit(hoop, base, dial, sign, rise)
            cover = fold(hoop, a, rise).distance(fixed)
            print(
                f"Pin {rise:+.3f}, fold {a:.2f}°, dial gap {gap:.3f}, "
                f"cover gap {cover:.3f}, height {height:.2f}",
                flush=True,
            )
            assert cover > 0.1 and gap > 1.25 and 74 < abs(a) < 88
            if rise > 0:
                assert height < 10.1
                gap, overlap = tipped(hoop, dial, base, a)
                print("Tipped clearance", gap, "overlap", overlap, flush=True)
                assert gap > 0.35 and overlap == 0
    low = g.rotor(limit=0.266).val()
    a, _, _ = limit(hoop, low, dial, 1, 0.327)
    gap, overlap = tipped(hoop, dial, low, a)
    print("Lower stop", a, "tipped clearance", gap, "overlap", overlap)
    assert overlap > 0.6


if __name__ == "__main__":
    contact(g.dial().val())
