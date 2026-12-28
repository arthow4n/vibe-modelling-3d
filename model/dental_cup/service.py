"""Reassemble the delivered STEP beds, then try removing each insert.

Any overlap here is rigid material that has to move out of the way.
No TPU deformation or snap force is calculated.
"""

import math
from pathlib import Path

import cadquery as cq
import numpy as np

HERE = Path(__file__).parent


def read(name):
    solids = cq.importers.importStep(str(HERE / (name + ".step"))).solids().vals()
    if len(solids) != 2 or not all(s.isValid() for s in solids):
        raise ValueError(f"{name} plate needs two valid solids")
    return sorted(solids, key=lambda s: s.Center().x)


def clear(a, b):
    volume = a.intersect(b).Volume()
    if abs(volume) > 1e-5:
        raise ValueError(f"Unexpected overlap {volume} mm³")


def stand(parts):
    # Approximate masses from uniform density for the plastic. Vary contents
    # directly. Tip around the least favourable edge of an inscribed rectangle
    # with rounded ends. Allow 5 mm for the bevel at the bed.
    for name, items in parts.items():
        total = sum(m for m, _ in items)
        centre = sum(m * np.array(p) for m, p in items) / total
        x, y, h = centre
        run = (
            14
            - math.hypot(max(abs(x) - 24, 0), max(abs(y) - 11, 0))
            - min(max(abs(x) - 24, abs(y) - 11), 0)
        )
        print(
            name,
            "CG mm",
            centre.round(2),
            "tip degrees",
            round(math.degrees(math.atan2(run, h)), 1),
        )


def main():
    cup, lid = read("dental_cup")
    boot, pad = read("cushions")
    lid = lid.translate((-98, 0, 0))
    pad = pad.translate((-95, 0, 1.6))
    boot = boot.translate((0, 0, 1.6))
    clear(cup, boot)
    clear(lid, pad)
    for angle in (0, 180):

        def seated(s, angle=angle):
            return (
                s.rotate((0, 0, 0), (1, 0, 0), 180)
                .rotate((0, 0, 0), (0, 0, 1), angle)
                .translate((0, 0, 265))
            )

        for a in (cup, boot):
            for b in (lid, pad):
                clear(a, seated(b))
        if cup.intersect(seated(lid).translate((0, 0, 2))).Volume() < 1:
            raise ValueError("Check capture")
        print(angle, "degrees seated, rigid lift blocked")

    def plastic(s, rho):
        return rho * s.Volume() / 1000, s.Center().toTuple()

    base = [plastic(cup, 1.27), plastic(boot, 1.21)]
    brush = (140, (21, 6, 98))
    tube = (135, (-18.3, -1.65, 148))
    stand(
        {
            "hood": [plastic(lid, 1.27), plastic(pad, 1.21)],
            "empty": base,
            "brush": base + [brush],
            "tube": base + [tube],
            "both": base + [tube, brush],
        }
    )
    for deg in (1, 2, 3, 4.5):
        tilted = pad.rotate((-39, 0, 2), (-39, 1, 2), -deg)
        print("pad tilt", deg, "overlap mm³", round(lid.intersect(tilted).Volume(), 3))
        if deg >= 3:
            clear(lid, tilted)
    for x, z in [(0.5, 0), (1, 0), (1, 1), (1, 2), (1, 4), (1, 6)]:
        clear(lid, tilted.translate((x, 0, z)))
    for dz in [6, 12, 120, 158, 162, 165, 168, 170, 172, 174]:
        clear(lid, pad.translate((0, 0, dz)))
    for dz in [1, 1.5, 2, 2.5]:
        common = cup.intersect(boot.translate((0, 0, dz)))
        # The top of the flared TPU foot is at 1.6 + 2 + dz.
        cams = ((8.5, 26), (-12, -26), (-39, 0))
        patches = common.Solids()
        if (
            len(patches) != 3
            or common.BoundingBox().zmax > 3.6 + dz + 1e-5
            or not all(
                min(math.dist(spot, p.Center().toTuple()[:2]) for p in patches) < 0.5
                for spot in cams
            )
        ):
            raise ValueError("Check clip positions")
        print("heel lift", dz, "overlap mm³", round(common.Volume(), 3))
    for dz in [
        3,
        7,
        10,
        14,
        20,
        30,
        37,
        48,
        54,
        60,
        67,
        69,
        70,
        72,
        78,
        82,
        84,
        86,
        87,
        88,
        89,
        90,
        93,
        94,
        97,
        104,
        111,
        113,
        115,
        117,
    ]:
        clear(cup, boot.translate((0, 0, dz)))
    print("Other sampled removal positions clear")


if __name__ == "__main__":
    main()
