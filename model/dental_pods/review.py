"""Check what blocks a straight pull. Recreate the optional handling meshes."""
from argparse import ArgumentParser
import json
from pathlib import Path

from cad_inspection.review import compact_surface
from model.dental_pods import items, pods as p
from model.dental_pods.assembly_guide import parts


def verify(packed):
    # All normal insertions and the wrong sideways assembly are checked
    # by assembly_guide.py. Here try to pull the finished parts apart.
    def probe(a, b, delta, blocked):
        overlap = packed[a].translate(delta).intersect(packed[b]).Volume()
        print(f"{a} {delta} against {b}  {overlap:.3f} mm³")
        if (blocked and overlap < 1.) or (not blocked and abs(overlap) > .001):
            raise ValueError(f"Check restraint of {a} against {b}")

    for unit in ("brush", "paste"):
        probe(unit+"_lid", unit+"_case", (0, 0, .75), True)
    probe("paste_case", "brush_lid", (0, 0, .50), False)
    probe("paste_case", "brush_lid", (0, 0, 1.), True)
    probe("paste_case", "brush_case", (1., 0, 0), True)
    probe("paste_case", "brush_case", (0, 0, -.5), True)

    for diameter in (27., 30.):
        brush = items.brush(diameter).translate((0, 0, p.FLOOR+p.TOTAL))
        for angle in (0, 90, 180, 270):
            rotated = brush.rotate(p.O, p.TIP, angle)
            for name in ("brush_case", "brush_lid", "sleeve"):
                if abs(rotated.intersect(packed[name]).Volume()) > .001:
                    raise ValueError(f"Check brush {diameter} at {angle} degrees against {name}")
        print(f"Centred brush {diameter} mm. No overlap at quarter turns.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write-scene", action="store_true")
    args = parser.parse_args()
    packed = parts()
    verify(packed)
    if args.write_scene:
        shapes = {k: compact_surface(s) for k, s in packed.items() if k not in ("brush", "tube")}
        dest = Path(__file__).resolve().parents[2] / "docs/objects/dental-pods.json"
        dest.write_text(json.dumps(shapes, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    main()
