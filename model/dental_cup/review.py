"""Rebuild the display meshes from the same shapes used in the two layouts."""

import argparse
import json
from pathlib import Path

import boot
import cup

ROOT = Path(__file__).resolve().parents[2]


def placed():
    """Seated, upright coordinates in millimetres. No compression assumed."""
    return dict(
        base=cup.body().val(),
        lid=cup.hood().val(),
        boot=boot.insert().val().translate((0, 0, cup.FLOOR)),
        pad=boot.foot(True)
        .val()
        .rotate((0, 0, 0), (1, 0, 0), 180)
        .translate((0, 0, cup.H - cup.FLOOR)),
    )


def surface(part):
    # Don't send hundreds of enclosed air cavities to an exterior viewer.
    # Weld duplicate face vertices and round to 10 microns for display.
    shell = max(part.Shells(), key=lambda s: s.Area())
    points, faces = shell.tessellate(0.044, 0.155)
    ids, order, indices = {}, [], []
    for p in points:
        key = tuple(round(v * 100) for v in p.toTuple())
        order.append(ids.setdefault(key, len(ids)))
    for face in faces:
        tri = tuple(order[i] for i in face)
        if len(set(tri)) == 3:
            indices.extend(tri)
    return [[v for xyz in ids for v in xyz], indices]


def verify(items):
    for name, part in items.items():
        if not part.isValid() or len(part.Solids()) != 1:
            raise ValueError(f"Check {name} solid")
        print(f"{name} {part.Volume() / 1000:.2f} cm³")
    for axis in (0, 180):
        lid = items["lid"].rotate((0, 0, 0), (0, 0, 1), axis)
        pair = dict(items, lid=lid)
        for i, (name, p) in enumerate(pair.items()):
            for other, q in list(pair.items())[i + 1 :]:
                v = p.intersect(q).Volume()
                if abs(v) > 1e-5:
                    raise ValueError(f"{axis}° overlap {name}/{other} {v} mm³")
        # A rigid overlap screen cannot establish retention under load.
        if cup.latch().val().intersect(lid.translate((0, 0, 2))).Volume() < 1:
            raise ValueError("Missing capture")
        print(f"{axis}° seated clear, blocked at 2 mm with the spring at rest")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-scene", action="store_true")
    args = parser.parse_args()
    items = placed()
    verify(items)
    if args.write_scene:
        # Split the spring only for the illustrated press. The root blend
        # on the joined production part is absent from the moving pair.
        items.update(fixed=cup.body(False).val(), leaf=cup.latch().val())
        data = {name: surface(p) for name, p in items.items()}
        dest = ROOT / "docs" / "objects" / "dental-cup.json"
        dest.write_text(json.dumps(data, separators=(",", ":")) + "\n")
        print("Updated", dest.name)


if __name__ == "__main__":
    main()
