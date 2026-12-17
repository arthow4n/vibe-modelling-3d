"""P3 rigid geometry, including negative controls for released and locked states."""
from functools import cache
from itertools import combinations
from math import hypot, isclose
from pathlib import Path

import cadquery as cq
from assembly_geometry import Configuration
from product_verification import (Plan, Question, UserRequirement, UserSource,
                                  assertion_check, cli, protect_recorded_intent)

import mechanism as m

ROOT = Path(__file__).parent
INTENT = (
    ('mount', 'Detachable keyed inside flange on 163 × 77 × 3 test plate, leaving Ø60 open'),
    ('motion', 'Captured Ø38 continuous swivel and double-supported Ø6 hinge folding 0–180° with nail access, Ø25 opening and 4–5 mm band'),
    ('kit', 'All printed, positive retainers, replaceable friction, separate print bodies'),
)
REQ = tuple(UserRequirement(key, text, UserSource('README.md#brief', text)) for key,text in INTENT)


@cache
def model():
    return m.parts()


def common(a, b):
    return a.val().intersect(b.val()).Volume()


def clear(a, b):
    assert common(a,b) < 1e-6, 'Rigid interference over 1e-6 mm³'


def blocked(a, b):
    assert common(a,b) > .01, 'No measurable obstruction (>0.01 mm³) at attempted escape'


def exports():
    for stem, builder in [('phone_ring', m.rigid_plate), ('friction', m.friction_plate)]:
        layout = Configuration.explicit(builder(), name=stem, kind='print')
        solids = cq.importers.importStep(str(ROOT/(stem+'.step'))).solids().vals()
        assert len(solids) == len(layout.names) == 9
        for name in layout.names:
            ref = layout.shape(name)
            found = min(solids, key=lambda s: (s.Center()-ref.Center()).Length)
            assert found.isValid() and (found.Center()-ref.Center()).Length < .001, name
            assert isclose(found.Volume(), ref.Volume(), rel_tol=1e-5), name
            solids.remove(found)


def mounting():
    p = model()
    assert m.PLATE == (77,163,3) and m.WINDOW == 60
    clear(p['frame'], m.disk(60,-1,5))
    for dz in (0, .2, 2, 3, 6, 10, 14):
        back = p['flange'].translate((0,0,-dz))
        front = p['bezel'].translate((0,0,dz))
        clear(back,p['frame'])
        clear(back,p['bezel'])
        clear(front,p['frame'])
        clear(front,p['flange'])
        clear(p['swivel'].translate((0,0,-dz)),p['bezel'])
    blocked(p['frame'],p['flange'].translate((0,0,.5)))
    blocked(p['frame'],p['bezel'].rotate(m.O,m.Z,2))
    blocked(p['flange'],p['bezel'].rotate(m.O,m.Z,2))
    for y,key in [(-m.KEY_Y,'south'),(m.KEY_Y,'north')]:
        clip = p[key]
        for dx in range(-20,1):
            sliding = m.rear_clip(y,.45).translate((dx,0,0))
            clear(sliding,p['bezel'])
            clear(sliding,p['flange'])
        for dx in (-1,1):
            blocked(clip.translate((dx,0,0)),p['bezel'])
        blocked(clip.translate((0,0,.5)),p['flange'])
        blocked(p['bezel'].translate((0,0,1)),clip)


def joint():
    p = model()
    for a,b in combinations(p,2):
        assert common(p[a],p[b]) < 1e-6, (a,b)
    for z in (0, 2, 6, 12, 16):
        for item in ('ring','left','right'):
            clear(p[item].translate((0,0,z)),p['swivel'])
    for x in range(-40,1,2):
        for item in ('ring','swivel','left','right','bezel'):
            clear(p['axle'].translate((x,0,0)),p[item])
    for y in range(-12,1):
        for item in ('axle','swivel','ring','bezel'):
            clear(m.lock_clip(.45).translate((0,y,0)),p[item])
    for dy in (-2,2):
        blocked(p['latch'].translate((0,dy,0)),p['axle'])
    blocked(p['axle'].translate((1,0,0)),p['swivel'])
    blocked(p['axle'].translate((-1,0,0)),p['latch'])
    blocked(p['latch'].translate((-1,0,0)),p['swivel'])
    blocked(p['ring'].translate((0,0,1)),p['axle'])
    blocked(p['swivel'].translate((0,0,.5)),p['bezel'])
    blocked(p['swivel'].translate((0,0,-1)),p['flange'])


def motion():
    p = model()
    assert (m.JOURNAL,m.PIN,m.EYE) == (38,6,25) and 4 <= m.BAND <= 5 and 4 <= m.GAUGE <= 5
    clear(p['ring'],m.disk(25,0,40).translate((0,m.OFFSET,0)))
    # The axle latch can spin, including its head corners.
    assert hypot(6.3,3.4) < m.AXIS-m.DECK
    assert hypot(5.4,3.4) < m.AXIS-m.DECK
    assert hypot(m.ROOT,6) < m.JOURNAL/2
    for fold in range(0,181,5):
        q = m.pose(p,fold,0)
        for target in ('swivel','axle','latch','left','right'):
            clear(q['ring'],p[target])
        assert q['ring'].val().BoundingBox().zmin > m.DECK+1
    for spin in range(0,360,15):
        q = m.pose(p,spin//2,spin)
        for target in ('bezel','pad','flange','frame'):
            clear(q['swivel'],p[target])
        clear(q['ring'],p['bezel'])


def make_plan(variant):
    if variant != 'P3':
        raise ValueError(variant)
    protect_recorded_intent(ROOT,REQ)
    scope = dict(design=variant, configuration='centred, nominal washers, rigid except clip clearance proxy')
    checks, questions = [], []
    for key,run,criterion in (
        ('kit', exports, 'Reimport nine distinct bodies per plate at their designed positions'),
        ('mount', mounting, 'Clear extraction, anti-rotation and rear clip stops'),
        ('motion', joint, 'Joint insertion and positive stops in both directions'),
        ('motion', motion, 'Nominal fold and spin sweep, opening and clearance')):
        questions.append(Question(run.__name__, key, criterion, mode='CAD'))
        checks.append(assertion_check('p3.'+run.__name__, ((key,run.__name__),), run, 'verification.py',scope))
    for key, criterion in [('kit','Friction selection and print quality'), ('mount','Clip effort and repeated removal'),
                           ('motion','Loaded retention, handling, comfort and wear')]:
        questions.append(Question('bench',key,criterion,mode='physical'))
    return Plan(variant,REQ,scope,tuple(checks),questions=tuple(questions))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan,('P3',)))
