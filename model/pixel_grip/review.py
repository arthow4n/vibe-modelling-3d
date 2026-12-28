"""Install the soft shell, trim and keyed grip in the phone's rear view."""

import json
from pathlib import Path

import cadquery as cq

from cad_inspection.review import compact_surface
from model.pixel_grip import jacket as j
from model.pixel_grip import joint as g

DEST = Path(__file__).resolve().parents[2] / "docs" / "objects" / "pixel-grip.json"


def installed():
    phone = cq.importers.importStep(str(j.shell.PHONE))
    return {
        "phone": g.move(phone, -g.REAR - j.shell.D),
        "case": j.invert(j.body()),
        "guard": g.move(j.guard(), -j.TRIM_FOOT),
        "rim": g.receiver(),
        "veil": g.floor(),
        "dial": g.move(g.dial(), -g.LOCK),
        "hub": g.move(g.stator(), -g.LOCK),
        "carrier": g.move(g.rotor(), -g.LOCK),
        "hoop": g.move(g.hoop(), -g.LOCK),
    }


if __name__ == "__main__":
    data = {}
    for key, body in installed().items():
        data[key] = compact_surface(body.val(), tolerance=0.018, angular=0.135)
        print(key, len(data[key][1]) // 3, "triangles")
    DEST.write_text(json.dumps(data, separators=(",", ":")) + "\n")
