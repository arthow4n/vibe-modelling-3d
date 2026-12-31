"""Use the identical fitted triangles for contact, motion and display."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from model.pixel_arc import arc
from model.pixel_bridge import seating
from model.pixel_roll.review import contacts, mesh
from model.pixel_key import key as k


def record(parts):
    gauges = {str(f.width):mesh(f.gauge(0)) for f in seating.fixtures()
              if (f.x, f.y, f.yaw) == (0,0,0)}
    return dict(model=sha256(Path(k.__file__).read_bytes()).hexdigest(),
                meshes={name:contacts(part) for name,part in parts.items()},
                colors=k.COLORS, bearing=k.Y, pivot=[0.,k.AXIS,k.HEIGHT],
                plane=k.LAND, stroke=k.stroke(k.ACTIVE), gauges=gauges,
                sites=seating.land(parts['plate'], k.LAND).tolist(),
                failedSites=seating.land(arc.rotor().val(),arc.CROWN).tolist())


if __name__ == '__main__':
    target = Path(sys.argv[1])
    assert target.name == 'pixel-key.json'
    parts = {name:p.val() for name,p in k.installed().items()}
    target.write_text(json.dumps(record(parts),separators=(',',':'))+'\n')
