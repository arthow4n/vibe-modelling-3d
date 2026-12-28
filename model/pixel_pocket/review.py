"""Geometry for the pocket review. The case back is at Z=0, camera at +Y.

The pivot uses its bearing face as the origin to show it inside the trial frame.
"""

import json
from pathlib import Path

import cadquery as cq

from cad_inspection.review import compact_surface
from model.pixel_pocket import cover as c, pivot as p

DEST = Path(__file__).resolve().parents[2] / "docs" / "objects" / "pixel-pocket.json"
j = c.old


def parts():
    return {
        "phone": p.shift(cq.importers.importStep(str(c.s.PHONE)), -p.BACK - c.s.D),
        "shell": j.invert(c.body()),
        "guard": p.shift(c.guard(), -c.TRIM_FOOT),
        "trial": j.invert(c.witness()),
        "sheet": c.sheet(),
        "disk": p.rotor(),
        "rocker": p.rocker(),
        "axle": p.drive_pin(),
        "band": p.ring(),
        "pin": p.pin(),
    }


if __name__ == "__main__":
    data = {}
    for key, body in parts().items():
        data[key] = compact_surface(body.val(), tolerance=.018, angular=.135)
        print(key, len(data[key][1]) // 3, "triangles")
    DEST.write_text(json.dumps(data, separators=(",", ":")) + "\n")
