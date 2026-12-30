"""R3 stationary parts and fasteners for inspection. Reuse the R2 swivel."""
import json
from pathlib import Path

from cad_inspection.review import compact_surface
from model.pixel_three import retention as r

ROOT = Path(__file__).resolve().parents[2]


def record(parts, path):
    data = {}
    for key,part in parts.items():
        body = part.val()
        assert body.isValid() and len(body.Solids())==1, key
        data[key] = compact_surface(body,tolerance=.016,angular=.14)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,separators=(",",":"))+"\n")


if __name__=="__main__":
    shell,metal = r.case(),r.hardware()
    record({**shell,**metal},ROOT/"docs/objects/glide-r3.json")
    # Only the still illustration needs this crop. Keep its input local.
    record({**r.coupon(shell),**{k:v for k,v in metal.items() if k.endswith("_tr")}},
           ROOT/".execution/glide-r3-corner.json")
