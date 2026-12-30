"""Match the exterior used for checking and handling to each shipped part.

Run ./execute.py model/sunglasses_slide/fit.py from the repository root.
"""
import json
from hashlib import sha256
from pathlib import Path
from execution.print_mesh import artifact_bytes

import cadquery as cq
from OCP.BRepClass3d import BRepClass3d

from cad_inspection.review import compact_surface
from model.sunglasses_slide import slide as s, cushion as c

HERE = Path(__file__).resolve().parent
ZERO = (0, 0, 0)
X = (1, 0, 0)
Y = (0, 1, 0)


def parts(folder, stem):
    """The delivered parts, in increasing print Y. Fill enclosed air only."""
    row, = [r for r in json.loads((folder/'beds.json').read_text()) if r['name']==stem]
    for ext in ('stl', 'step'):
        file = folder/(stem+'.'+ext)
        assert sha256(artifact_bytes(file)).hexdigest()==row[ext+'_sha256']
    items = cq.importers.importStep(str(file)).solids().vals()
    assert len(items)==row['solids']
    for p in sorted(items, key=lambda a: a.Center().y):
        assert p.isValid()
        outer = cq.Shell(BRepClass3d.OuterShell_s(p.wrapped))
        yield cq.Solid.makeSolid(outer)


def overlap(a, b):
    return sum(k.Volume() for k in a.intersect(b).Solids())


def match(expected, actual):
    # Subtract both ways. Integrating a whole filleted solid before
    # and after STEP trimming can obscure sub-mm³ differences.
    d = sum(k.Volume() for p,q in ((expected, actual), (actual, expected))
            for k in p.cut(q).Solids())
    if d>.02:
        raise ValueError(f'Exterior differs by {d} cubic mm')
    return d


def clear(a, b):
    v = overlap(a, b)
    if v>1.e-5:
        raise ValueError(f'Interference of {v} cubic mm')


def gauge():
    # Entire occupied space of the accepted lined case, including corners.
    return cq.Workplane('XY').add(s.wire(77.2,-37.2,37.2,5.2,4.8)).toPending().extrude(59.4).val()


def save(name, shapes):
    location = HERE.parents[1]/'docs'/'objects'/('sunglasses-'+name+'.json')
    meshes = {n:compact_surface(p, tolerance=.024, angular=.18) for n,p in shapes.items()}
    location.write_text(json.dumps(meshes, separators=(',',':'))+'\n')


def check_stops(base, roof, travel):
    for t in (0., travel/2, travel):
        clear(base, roof.translate((0,t,0)))
    # Continuing past either shoulder, or lifting the free edge vertically,
    # requires interference. Test the especially short overlap at full opening.
    for t,z in ((-.6,0), (travel+.6,0), (travel/2,1.2), (travel,1.2)):
        v = base.intersect(roof.translate((0,t,z))).Solids()
        assert {k.Center().x>0 for k in v if k.Volume()>.01}=={True, False}
        print('Two ends blocked', round(t,2),z,round(sum(k.Volume() for k in v),3))


def run():
    base, lid = parts(HERE, 'sunglasses_slide')
    cover = lid.translate((0,-110,-s.TOP)).rotate(ZERO,X,180)
    lower, upper = sorted(parts(HERE,'slide_lining'), key=lambda p:p.Center().y)
    lower = lower.translate((0,0,c.SEAT))
    upper = upper.translate((0,-99,-c.PAD-2)).rotate(ZERO,Y,180)
    a, b = parts(HERE,'runner_trial')
    a = a.translate((0,0,s.CROP))
    b = b.translate((0,-110+s.SHORTEN,-s.TOP)).rotate(ZERO,X,180)
    references = (s.body(), s.cover(), c.cup(hollow=False), c.roof(hollow=False), *s.sample_parts())
    placed = (base,cover,lower,upper,a,b)
    delta = [match(p.val(),q) for p,q in zip(references, placed, strict=True)]
    print('Exterior differences, cubic mm', delta, flush=True)
    for p in placed[:4]:
        clear(p,gauge())
    for p,q in ((base,lower),(cover,upper)):
        assert abs(p.distance(q)-.2)<1.e-4
    check_stops(base, cover, s.TRAVEL)
    check_stops(a,b,s.TRAVEL-s.SHORTEN)
    for t in (0,2,4,8,45,82,86,89.4):
        for p,q in ((lower,upper),(lower,cover),(base,upper),(gauge(),upper)):
            clear(p,q.translate((0,t,0)))
    assert s.LEAD+s.TRAVEL>37.2
    print('Clear opening and nominal guide overlap', s.LEAD+s.TRAVEL, s.TRAIL-.55-s.LEAD-s.TRAVEL)
    save('slide', dict(well=s.body().val(),cap=s.cover().val(),cup=references[2].val(),pad=references[3].val()))


if __name__=='__main__':
    run()
