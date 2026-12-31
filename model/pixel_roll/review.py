"""Generate the actual fitted model, full solid gauges and support sites."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from cad_inspection.review import compact_surface
from model.pixel_arc import arc
from model.pixel_bridge import seating
from model.pixel_roll import roll as b


def mesh(part):
    assert part.isValid() and len(part.Solids()) == 1
    return compact_surface(part,tolerance=.022,angular=.19)


def contacts(part):
    """Keep true cam slopes in the viewer and both hand calculations.

    Rounding the ends of a 0.03 mm facet to hundredths can change
    the sign of its opening torque. Still use hundredths as the unit.
    """
    points, faces = part.copy(mesh=False).tessellate(.022, .19)
    ids, order, triangles = {}, [], []
    for p in points:
        key = tuple(round(v*100, 5) for v in p.toTuple())
        order.append(ids.setdefault(key, len(ids)))
    for face in faces:
        tri = [order[i] for i in face]
        if len(set(tri)) == 3:
            triangles.extend(tri)
    assert triangles
    return [[v for p in ids for v in p],triangles]


def record(parts):
    faces = {str(f.width):mesh(f.gauge(0)) for f in seating.fixtures()
             if (f.x, f.y, f.yaw) == (0,0,0)}
    return dict(model=sha256(Path(b.__file__).read_bytes()).hexdigest(),
                meshes={k:contacts(p) if k in ('ring','sleeve') else mesh(p) for k,p in parts.items()}, colors=b.COLORS,
                bearing=b.Y, pivot=[0.,b.AXIS,b.HEIGHT], plane=b.LAND, gauges=faces,
                sites=seating.land(parts['plate'], b.LAND).tolist(),
                failedSites=seating.land(arc.rotor().val(),arc.CROWN).tolist())


if __name__ == '__main__':
    target = Path(sys.argv[1])
    if target.name != 'pixel-roll.json':
        raise ValueError('Choose pixel-roll.json')
    parts = {k:v.val() for k,v in b.installed().items()}
    target.write_text(json.dumps(record(parts),separators=(',',':'))+'\n')
