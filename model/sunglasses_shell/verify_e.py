"""Small hinges. Compare delivered STEP assemblies against the actual printed E."""

from pathlib import Path

from check import closed, liner, parts
from shell import PIVOT, SEAM, box, turn
from short_hinge import latch

from cad_inspection.exchange import compare

HERE = Path(__file__).parent


def assembly(name="compact_e"):
    keeper, base, lid = parts(name)
    axis = 42 + 5.6 * 2**0.5 + 0.8 if name.startswith("../") else PIVOT
    lid = lid.rotate((0, axis, SEAM), (1, axis, SEAM), 180)
    keeper = keeper.translate((-125.4, -22.1, -5.5)).rotate((0, 0, 0), (0, 1, 0), 90)
    return base, lid, keeper.translate((0, -22, 4.5))


def overlap(a, b):
    return sum(s.Volume() for s in a.intersect(b).Solids())


def clear(a, b):
    if overlap(a, b) > 0.001:
        raise ValueError("Check assembly or bearing clearance")


def identical(a, b):
    delta = a.Volume() + b.Volume() - 2 * overlap(a, b)
    if abs(delta) > 0.001:
        raise ValueError(f"Geometry changed by {delta} mm³")


def test():
    for name in ("compact_e", "hinge_trial"):
        print(compare(HERE / (name + ".step"), mm=0.04, fraction=0.002))
    base, lid, keeper = assembly()
    old_base, old_lid, old_keeper = assembly("../sunglasses_case/sunglasses_case")
    # Exclude only the two hinge footprints, including the little
    # patches of rim round filled where the ears meet the back wall.
    front = box(-85, 85, -55, 60, -1, 71)
    for x in (-30, 30):
        front = front.cut(box(x - 10.1, x + 10.1, 39.9, 61, 17, 52))
    front = front.val()
    for a, b in ((old_base, base), (old_lid, lid), (old_keeper, keeper)):
        identical(a.intersect(front), b.intersect(front))
    print("Both halves outside the hinge feet, loop, receiver and keeper match E")
    bottom = liner()
    top = bottom.rotate((0, 0, SEAM), (0, 1, SEAM), 180)
    for a, b, d in ((base, bottom, 0.2), (lid, top, 0.2), (bottom, top, 1.0)):
        if abs(a.distance(b) - d) > 0.001:
            raise ValueError("Check liner seating")
    print("Liner seats unchanged")
    clear(lid, keeper)
    if overlap(base, keeper) >= 1:
        raise ValueError("Check taper")
    for shift in [(0, 0, 0.4), (0, -0.4, 0)]:
        if overlap(base, keeper.translate(shift)) < 1:
            raise ValueError("Check keeper capture")
    for motion in [turn(lid, 1), lid.translate((0, 0, 0.4))]:
        if overlap(keeper, motion) < 0.01:
            raise ValueError("Lost retention")
    loop = latch.loop().translate((0, 2 * (PIVOT - latch.REFERENCE_HY) + 22, 4.5))
    # As in E, test available space with the rail held out. The flexing
    # leaves aren't modelled by a rigid translation of the whole loop.
    released = turn(loop, -180).val().translate((0, -latch.RELEASE_TRAVEL - 0.3, 0))
    for angle in range(7):
        clear(keeper, turn(released, angle))
        clear(base, turn(released, angle))
    print("Retained and released rail checks passed")
    trial = closed("hinge_trial")
    for angle in [0, 1, 2, *range(5, 181, 5)]:
        clear(trial[0], turn(trial[1], angle))
        cover = turn(lid, angle)
        clear(base, cover)
        if angle >= 5:
            clear(keeper, cover)
    print("Both sets of bearings clear to 180 degrees")


if __name__ == "__main__":
    test()
