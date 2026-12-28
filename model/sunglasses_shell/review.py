"""Rebuild the orbit views from the three STEP layouts and accepted liner."""

import json
from math import sqrt
from pathlib import Path

from check import closed, liner, parts

from cad_inspection.review import compact_surface

DEST = Path(__file__).resolve().parents[2] / "docs" / "objects"


def original():
    """Reverse E's bed transforms. The separate keeper slides into its receiver."""
    keeper, base, lid = parts("../sunglasses_case/sunglasses_case")
    keeper = (
        keeper.translate((-(82 + 14 + 29.4), -22.1, -5.5))
        .rotate((0, 0, 0), (0, 1, 0), 90)
        .translate((0, -22, 4.5))
    )
    axis = 42 + 5.6 * sqrt(2) + 0.8
    lid = lid.rotate((0, axis, 34.5), (1, axis, 34.5), 180)
    if abs(lid.intersect(keeper).Volume()) > 0.001:
        raise ValueError("Check E keeper placement")
    return {"oldBase": base, "oldLid": lid, "keeper": keeper}


def write(name, **parts):
    data = {k: compact_surface(p, tolerance=0.03, angular=0.175) for k, p in parts.items()}
    path = DEST / f"sunglasses-{name}.json"
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(path.name, sum(len(d[1]) // 3 for d in data.values()), "triangles")


if __name__ == "__main__":
    base, lid = closed("sunglasses_shell")
    write("shell", base=base, lid=lid, liner=liner())
    foot, top = closed("fold_trial")
    write("comparison", trialBase=foot, trialLid=top, **original())

    from verify_e import assembly

    case, cover, clasp = assembly()
    block, strip = closed("hinge_trial")
    write(
        "e",
        base=case,
        lid=cover,
        keeper=clasp,
        lower=block,
        upper=strip,
        liner=liner(),
        **{k: v for k, v in original().items() if k != "keeper"},
    )
