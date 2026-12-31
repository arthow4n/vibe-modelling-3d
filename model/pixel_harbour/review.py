"""Pack only the fitted shapes actually checked and complete accessory faces."""
from hashlib import sha256
import json
from pathlib import Path

from model.pixel_bridge.seating import Face, land
from model.pixel_roll.review import contacts, mesh
from model.pixel_harbour import harbour as h


def record():
    gauges={str(w):mesh(Face(w,l,0,0,0).gauge(0))
            for w,l in [(40,0),(56,0),(60,95),(65,100),(70,110)]}
    return dict(model=sha256(Path(h.__file__).read_bytes()).hexdigest(),
                meshes={name:contacts(part) for name,part in h.fitted().items()},
                colors=h.COLOURS, bearing=h.Y, pivot=h.AXIS, plane=h.TOP,
                gauges=gauges,sites=land(h.back(),h.TOP).tolist())


if __name__=="__main__":
    path=Path("docs/objects/pixel-harbour.json")
    path.write_text(json.dumps(record(),separators=(',',':'),allow_nan=False)+"\n")
