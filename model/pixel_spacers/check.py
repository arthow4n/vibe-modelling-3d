"""Publish singles and review meshes from the checked plate STEP."""
import json
from pathlib import Path

import cadquery as cq
from model.pixel_spacers.pixel_spacers import BACK_Y, THICKNESSES, block, phone, position

HERE = Path(__file__).parent


def read(path):
    part = cq.importers.importStep(str(path)).val()
    assert part.isValid()
    return part


def mesh(part):
    points, faces = part.tessellate(.03, .15)
    return dict(points=[[round(v, 4) for v in p.toTuple()] for p in points], faces=faces)


def check():
    parts = sorted(read(HERE / 'pixel_spacers.step').Solids(), key=lambda s: s.BoundingBox().zlen)
    assert len(parts) == len(THICKNESSES)
    back = max(phone.result.faces('+Z').vals(), key=lambda f: f.Area())
    assert abs(back.Center().z - phone.D) < 1e-6
    samples = []
    for i, (part, t) in enumerate(zip(parts, THICKNESSES)):
        offset = position(i)
        bounds = part.BoundingBox()
        assert min(bounds.xmin, bounds.ymin) >= -135 and max(bounds.xmax, bounds.ymax) <= 135
        assert all(part.distance(other) >= 11.999 for other in parts[:i])
        path = HERE / f'spacer_{t}mm.step'
        part.translate(tuple(-v for v in offset)).exportStep(str(path))
        single = read(path)
        assert len(single.Solids()) == 1
        exact = block(t)
        for a, b in ((single, exact), (single.translate(offset), part)):
            assert a.cut(b).Volume() < 1e-5 and b.cut(a).Volume() < 1e-5
        placed = single.translate((0, BACK_Y, phone.D))
        low, high = sorted(placed.Faces(), key=lambda f: -f.Area())[:2]
        low, high = sorted((low, high), key=lambda f: f.Center().z)
        assert low.geomType() == high.geomType() == 'PLANE'
        assert abs(low.Area() - high.Area()) < 1e-5
        assert abs(low.intersect(back).Area() - low.Area()) < 1e-5
        for lift in (0, 11, 22):
            assert placed.translate((0, 0, lift)).intersect(phone.result.val()).Volume() < 1e-5
        print(path.name, round(low.Area(), 2), 'mm²')
        samples.append(dict(t=t, offset=offset, mesh=mesh(single)))
    data = dict(phone=mesh(phone.result.val()), y=BACK_Y, z=phone.D, samples=samples)
    (HERE.parents[1] / 'docs/objects/pixel-spacers.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    check()
