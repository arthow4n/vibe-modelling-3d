"""Export just the six installed shapes and a virtual puck for the use view."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cad_inspection.review import compact_surface
from model.pixel_arc import arc as a, prints


def record():
    parts = dict(a.installed(), gauge=a.disc(28., a.BACK, a.BACK+4.))
    meshes = {}
    for key, part in parts.items():
        solid = part.val()
        assert solid.isValid() and len(solid.Solids()) == 1
        meshes[key] = compact_surface(solid, tolerance=.022, angular=.19)
    return dict(model=sha256(Path(a.__file__).read_bytes()).hexdigest(),
                meshes=meshes, colors=dict(a.COLORS, gauge="#8064a1"),
                bearing=a.Y, pivot=[0., a.AXIS, a.HEIGHT])


def insertion():
    """Temporary source for the inside view of the trial in views.mjs."""
    parts = dict(plate=prints.sample(a.plate()), rotor=a.rotor(),
                 ring=a.move(a.lift(a.loop(), a.INSERT), z=-16))
    return {k: compact_surface(p.val(), tolerance=.022, angular=.19) for k, p in parts.items()}


if __name__ == "__main__":
    target = Path(sys.argv[1])
    if target.name != "pixel-arc.json":
        raise ValueError("Choose an output path ending in pixel-arc.json")
    target.write_text(json.dumps(record(), separators=(",", ":"))+"\n")
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(insertion(), separators=(",", ":"))+"\n")
