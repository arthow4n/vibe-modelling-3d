"""Additional rigid checks and viewing meshes for the front-opening case."""
from argparse import ArgumentParser
import json
from math import cos, radians, sin
from pathlib import Path

from cad_inspection.review import compact_surface
from model.dental_pods import items
from model.dental_wrap import case as c
from model.dental_wrap.assembly_guide import parts


def take_paste(packed):
    """Alternative to the straight packing path. Tip about the front of the seal."""
    x, y = c.PASTE
    pivot = (x, y-1.05, c.BASE)
    end = (x+1, *pivot[1:])
    tilt = radians(6)
    poses = [packed["tube"].rotate(pivot, end, i/2) for i in range(13)]
    tipped = poses[-1]
    poses.extend(tipped.translate((0, -s*sin(tilt), s*cos(tilt))) for s in range(1, 18))
    high = poses[-1]
    poses.extend(high.translate((0, -s, 0)) for s in range(5, 61, 5))
    for i, tube in enumerate(poses):
        for name in ("heel", "back", "brush"):
            if abs(tube.intersect(packed[name]).Volume()) > .001:
                raise ValueError(f"Check tube removal against {name} at pose {i}")
    print(f"Tip, lift and remove the tube. {len(poses)} poses clear with the brush in.")


def verify(packed):
    # The assembly guide checks the full insertion and a widened band.
    # Here try opening without moving the band and lowering the head
    # without leaning it. The band is held still in the first check.
    for a, b, delta in [
        ("face", "band", (0, -1, 0)),
        ("band", "face", (0, 0, -4)),
        ("brush", "back", (0, 0, 20)),
    ]:
        volume = packed[a].translate(delta).intersect(packed[b]).Volume()
        print(f"{a} {delta} against {b}  {volume:.3f} mm³")
        if volume < 1:
            raise ValueError(f"Check restraint of {a} against {b}")

    for diameter in (27., 30.):
        brush = items.brush(diameter).translate((*c.BRUSH, c.BASE))
        for name in ("face", "back", "heel", "tube"):
            if abs(brush.intersect(packed[name]).Volume()) > .001:
                raise ValueError(f"Check brush {diameter} against {name}")
        print(f"Centred brush {diameter} mm. No overlap, bristles towards face.")

    # At mid-thickness, extending just the two broad spans. A path
    # length comparison, independent of any particular TPU modulus.
    d = c.FIT + c.GAUGE/2
    for extra in (0., c.BUMP-c.FIT, 1.3):
        length = c.band_wire(d, 0, extra).Length()
        print(f"Extra width each side {extra:.2f} mm. Band path {length:.2f} mm.")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write-scene", action="store_true")
    args = parser.parse_args()
    packed = parts()
    verify(packed)
    take_paste(packed)
    if args.write_scene:
        shapes = {k: compact_surface(s) for k, s in packed.items() if k not in ("brush", "tube")}
        dest = Path(__file__).resolve().parents[2] / "docs/objects/dental-wrap.json"
        dest.write_text(json.dumps(shapes, separators=(",", ":"))+"\n")


if __name__ == "__main__":
    main()
