"""Look for weak or very hard catches. mm, N and MPa. See catch.md.

Run with ./execute.py --isolated model/sunglasses_shell/catch.py
The two ramps are tangents to small round noses. Slide the noses past
one another, using local compliances at the tips of the actual parts.
"""

from math import hypot, sqrt

from shell import (
    BLADE_FRONT,
    BLADE_RADIUS,
    FINGER_POINTS,
    KEY_EDGE,
    NOSE_RADIUS,
    PIVOT,
    POCKET_FRONT,
    ROOT,
    SEAM,
    STEM,
    THICKNESS,
    TINE,
)

# Static response at 1500 MPa, including opposing key displacement.
XX, XZ = 0.19597 + 0.00047, 0.03856 + 0.00004


def fillet(vertices, r):
    """Centre of the arc, from the bisector of the two CAD facets."""
    a, (x, z), b = vertices

    def unit(v):
        dx, dz = v[0] - x, v[1] - z
        length = hypot(dx, dz)
        return dx / length, dz / length

    i, j = unit(a)
    k, l = unit(b)
    factor = r / abs(i * l - j * k)
    return x + (i + k) * factor, z + (j + l) * factor


def run(opening, modulus=1500, friction=0.30, extra=0, offset=0):
    # Single-tine compliance derivatives dX/dFx, dX/dFz.
    # Include the opposing force on the blade. Positive X is out.
    xx, xz = [n * 1500 / modulus for n in (XX, XZ)]
    side = 1 if opening else -1
    x, z = fillet(FINGER_POINTS[3:6], NOSE_RADIUS)
    u, _ = fillet(KEY_EDGE[1:], BLADE_RADIUS)
    radius = NOSE_RADIUS + BLADE_RADIUS
    arm = z - ROOT
    eccentricity = STEM + TINE / 2 - x

    def slope(a, b):
        return abs((a[0] - b[0]) / (a[1] - b[1]))

    limit = (
        min(slope(*FINGER_POINTS[4:]), slope(*KEY_EDGE[1:3]))
        if opening
        else min(slope(*FINGER_POINTS[3:5]), slope(*KEY_EDGE[2:]))
    )
    tangent = radius * limit / hypot(1, limit)
    peak = strain = 0
    for step in range(2501):
        separation = step / 1000
        arc = min(separation, tangent)
        distance = sqrt(radius**2 - arc**2)
        m = arc / distance
        spread = distance - (separation - arc) * m + u - x + extra
        ratio = side * (m + friction) / (1 - friction * m)
        total = 0
        for sign in (-1, 1):
            # For lateral offset this is an envelope at common nose
            # separation, not a simultaneous solve for the two contacts.
            dx = max(0, spread + sign * offset)
            fx = dx / (xx + xz * ratio)
            fz = fx * ratio
            total += abs(fz)
            strain = max(
                strain,
                (6 * (fx * arm + fz * eccentricity) / TINE**2 + fz / TINE) / THICKNESS / modulus,
            )
        peak = max(peak, total)
    return round(peak, 2), round(strain * 100, 2)


def old_catch(play, friction=0.30):
    # Two 45 degree flanks, central contact on half the tooth. Force
    # towards the back and upwards on the base, opposite on the lid.
    ratio = (1 + friction) / (1 - friction)
    return 2 * ratio * (1 - play) / (0.37571 + 0.12101 + ratio * (0.02607 + 0.02152))


if __name__ == "__main__":
    margin = PIVOT - POCKET_FRONT - hypot(PIVOT - BLADE_FRONT, SEAM - KEY_EDGE[-1][1])
    print("Entry margin before play, mm", round(margin, 3))
    print(
        "Old catch before / after taking up play, N", *[round(old_catch(v), 2) for v in [0, 0.60]]
    )
    for row in [
        (900, 0.15, -0.15, 0),
        (1500, 0.15, 0, 0),
        (1500, 0.30, 0, 0),
        (1500, 0.30, 0, 0.20),
        (1500, 0.45, 0, 0),
        (2100, 0.45, 0.15, 0),
        (2100, 0.45, 0.15, 0.20),
    ]:
        print(row, "open, close (peak N and nominal root %)", run(True, *row), run(False, *row))
