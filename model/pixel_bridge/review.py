"""Generate the actual fitted model, full solid gauges and support sites."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cad_inspection.review import compact_surface
from model.pixel_arc import arc
from model.pixel_bridge import bridge as b, seating


def mesh(part):
    assert part.isValid() and len(part.Solids()) == 1
    return compact_surface(part,tolerance=.022,angular=.19)


def record(parts):
    faces = {str(f.width):mesh(f.gauge(0)) for f in seating.fixtures()
             if (f.x, f.y, f.yaw) == (0,0,0)}
    return dict(model=sha256(Path(b.__file__).read_bytes()).hexdigest(),
                meshes={k:mesh(p) for k,p in parts.items()}, colors=b.COLORS,
                bearing=b.Y, pivot=[0.,b.AXIS,b.HEIGHT], plane=b.LAND, gauges=faces,
                sites=seating.land(parts['plate'], b.LAND).tolist(),
                failedSites=seating.land(arc.rotor().val(),arc.CROWN).tolist())


if __name__ == '__main__':
    target = Path(sys.argv[1])
    if target.name != 'pixel-bridge.json':
        raise ValueError('Choose pixel-bridge.json')
    parts = {k:v.val() for k,v in b.installed().items()}
    target.write_text(json.dumps(record(parts),separators=(',',':'))+'\n')
