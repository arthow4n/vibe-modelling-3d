"""Reopen the delivered STEP layouts. See print.md for scope and motion."""

from math import cos, radians, sin
from pathlib import Path

import cadquery as cq
from shell import PIVOT, SEAM, turn

from cad_inspection.exchange import compare

HERE = Path(__file__).parent


def parts(name):
    solids = cq.importers.importStep(str(HERE / (name + ".step"))).solids().vals()
    return sorted(solids, key=lambda p: p.Center().y)


def closed(name):
    base, lid = parts(name)
    return base, turn(lid, -180)


def sweep(name, offset):
    base, lid = closed(name)
    for angle in [
        0,
        0.08,
        0.12,
        0.9,
        1.3,
        2,
        3,
        3.5,
        4,
        7,
        24,
        49,
        72,
        84,
        86,
        87,
        90,
        98,
        118,
        127,
        140,
        151,
        165,
        180,
    ]:
        # Take up 0.24 mm vertical play at the end of the daily opening.
        # Also show the rigid overlaps during first folding, centred.
        lift = 0.24 * min(1, angle / 80) if angle <= 87 else 0
        top = turn(lid, angle).translate((0, 0, lift))
        contact = base.intersect(top).Solids()
        expected = (
            (3.62, -42.7) if 0.1 < angle < 4 else (offset, 48.8) if 90 <= angle <= 151 else None
        )
        if expected is None:
            if contact:
                raise ValueError((name, angle, "unexpected obstruction"))
            continue
        if len(contact) != 2:
            raise ValueError((name, angle, "check the two springs"))
        for sign, item in zip((-1, 1), sorted(contact, key=lambda s: s.Center().x)):
            centre = item.Center()
            x, y = expected
            if abs(centre.x - sign * x) > 1 or abs(centre.y - y) > 1:
                raise ValueError((name, angle, centre))
        print(name, angle, "rigid overlap per spring in mm³", round(contact[0].Volume(), 3))


def liner():
    return parts("../sunglasses_case_liner/sunglasses_case_liner")[0].translate((0, 0, 3.2))


def stand():
    base, lid = closed("sunglasses_shell")
    bottom = liner()
    top = bottom.rotate((0, 0, SEAM), (0, 1, SEAM), 180)
    for a, b, target in [(base, bottom, 0.2), (lid, top, 0.2), (bottom, top, 1.0)]:
        if abs(a.distance(b) - target) > 0.001:
            raise ValueError("Check liner seating")
    print("Liner gaps 0.20 mm to each case half, 1.00 mm across seam")
    for lined in [False, True]:
        bodies = [(base, 1.22), (lid, 1.22)]
        if lined:
            bodies.extend([(bottom, 1.2), (top, 1.2)])
        terms = [(s.Center(), s.Volume() * rho) for s, rho in bodies]

        def rear(angle, terms=terms):
            t = radians(angle)
            return sum(
                m * (PIVOT + (p.y - PIVOT) * cos(t) + (p.z - SEAM) * sin(t) if i % 2 else p.y)
                for i, (p, m) in enumerate(terms)
            ) / sum(m for _, m in terms)

        # 42 − 2.24 bevel − tangent allowance for the small foot radius.
        tipping = next(d / 10 for d in range(870, 1500) if rear(d / 10) > 39.5)
        print(
            "Lined" if lined else "Bare",
            "rearward centre at 87° and 96.5° in mm",
            round(rear(87), 2),
            round(rear(96.5), 2),
            "tips at about",
            tipping,
            "degrees",
        )
        if tipping < 100:
            raise ValueError("Investigate tipping")


if __name__ == "__main__":
    for key, x in [("fold_trial", 7.4), ("sunglasses_shell", 32.1)]:
        print(compare(HERE / (key + ".step"), mm=0.04, fraction=0.002))
        sweep(key, x)
    stand()
