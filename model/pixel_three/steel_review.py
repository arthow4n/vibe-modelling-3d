"""Only the changed parts. The shared viewer reuses the original frame and case."""
from pathlib import Path
import json

from cad_inspection.review import compact_surface
from model.pixel_three import steel

DEST = Path(__file__).resolve().parents[2] / "docs" / "objects" / "glide-r2.json"


def record():
    joint = dict(steel.swivel(), unformed=steel.gate(tool=False,formed=False))
    data = {}
    for key,obj in joint.items():
        assert obj.val().isValid() and len(obj.val().Solids())==1
        data[key] = compact_surface(obj.val(),tolerance=.016,angular=.14)
    return data


if __name__=="__main__":
    DEST.write_text(json.dumps(record(),separators=(",",":"))+"\n")
