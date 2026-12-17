"""P5 rigid geometry, including negative controls for released and locked states."""
from functools import cache
from itertools import combinations
from math import hypot, isclose
from pathlib import Path

import cadquery as cq
from assembly_geometry import Configuration
from product_verification import (Plan, Question, UserRequirement, UserSource,
                                  assertion_check, cli, protect_recorded_intent)

from model.phone_ring import mechanism as m

ROOT = Path(__file__).parent
INTENT = (
    ("dust", "Try a print-in-place hinge and protect attached and detached mechanisms from dust without exposed tabs or dirt traps"),
    ("carry", "Mount, remove and pocket the complete ring module as one unit without handling any loose parts"),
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
    for stem, builder, count in [('phone_ring', m.rigid_plate, 4), ('friction', m.friction_plate, 2)]:
        layout = Configuration.explicit(builder(), name=stem, kind='print')
        solids = cq.importers.importStep(str(ROOT/(stem+'.step'))).solids().vals()
        assert len(solids) == len(layout.names) == count
        for name in layout.names:
            ref = layout.shape(name)
            found = min(solids, key=lambda s: (s.Center()-ref.Center()).Length)
            assert found.isValid() and (found.Center()-ref.Center()).Length < .001, name
            assert isclose(found.Volume(), ref.Volume(), rel_tol=1e-5), name
            solids.remove(found)


def mounting():
    p = model()
    assert m.PLATE == (77,163,3) and m.WINDOW == 60
    clear(p['frame'],m.turned([(0,-1),(30,-1),(30,4),(0,4)]))
    # Undeformed plate catches the broad flange and the smaller bead.
    for dz in (.3,-1.5):
        blocked(p['frame'],p['bezel'].translate((0,0,dz)))
    for angle in (-10,10):
        blocked(p['frame'],p['bezel'].rotate(m.O,m.Z,angle))
    for extra in (.5,1,1.5):
        plate = m.frame(extra)
        clear(plate,p['bezel'])
        blocked(plate,p['bezel'].translate((0,0,.5)))
    released = m.removal(p,0)
    plate = released.pop('frame')
    assert set(released) == set(p)-{'frame'}
    blocked(plate,m.pose(p,0,0)['ring'].translate((0,0,-17.5)))
    for name,item in released.items():
        assert item.val().BoundingBox().zmax < 60, name
        for dz in (0,.2,1,2,3,4,5,6,7,8,10,14,18,22,30,40,50,60):
            clear(plate,item.translate((0,0,-dz)))


def carry():
    p = model()
    for a,b in combinations(p,2):
        assert common(p[a],p[b]) < 1e-6, (a,b)
    # The yoke heel bears in the rotor, the rotor bears in the housing.
    # The back plug stops the whole rotating set from dropping out.
    for a,b,dz in [('yoke','swivel',1),('swivel','bezel',1),
                   ('swivel','cap',-1),('yoke','cap',-1),
                   ('cap','bezel',-1),('cap','bezel',1)]:
        blocked(p[a].translate((0,0,dz)),p[b])
    for sign in (-1,1):
        for dx,dy in [(1,0),(0,1)]:
            blocked(p['yoke'].translate((sign*dx,sign*dy,0)),p['swivel'])
            blocked(p['swivel'].translate((sign*dx,sign*dy,0)),p['bezel'])


def assembly():
    p = model()
    for dz in (60,48,36,28,20,16,12,8,6,4,3,2,1,.4,0):
        for name in ('ring','yoke'):
            clear(p[name].translate((0,0,-dz)),p['swivel'])
        for name in ('ring','yoke','swivel'):
            clear(p[name].translate((0,0,-dz)),p['bezel'])
    compressed = m.cap(1.15)
    assert compressed.val().isValid()
    for i in range(15):
        plug = compressed.translate((0,0,-i*.5))
        for name in ('swivel','yoke','bezel'):
            clear(plug,p[name])
    for delta in (.3,.6,.9):
        clear(m.cap(delta),p['bezel'])


def joint():
    p = model()
    assert (m.JOURNAL,m.EYE,m.BAND) == (38,25,4)
    assert isclose(2*(m.PIVOT-m.EAR_GAP),6)
    assert m.PIVOT-.2-m.EAR_GAP > 2*m.EAR_GAP
    gauge = cq.Workplane('XZ',origin=(0,10,m.AXIS+m.OFFSET)).circle(12.5).extrude(20)
    clear(gauge,p['ring'])
    layout = Configuration.explicit(m.rigid_plate(),name='hinge',kind='print')
    fixed,moving = (layout.shape(name) for name in ('yoke','ring'))
    for part in (fixed,moving):
        assert abs(part.BoundingBox().zmin) < 1e-5
    assert fixed.distance(moving) > .45, 'Insufficient normal gap in print position'
    for sign in (-1,1):
        for delta in ((sign,0,0),(0,sign*1.5,0),(0,0,sign*1.5)):
            blocked(p['ring'].translate(delta),p['yoke'])
    for fold in range(0,181,5):
        ring = m.pose(p,fold,0)['ring']
        assert ring.val().distance(p['yoke'].val()) > .45, fold
        assert ring.val().BoundingBox().zmin > m.DECK+1, fold
    for spin in range(0,360,15):
        q = m.pose(p,spin//2,spin)
        for name in ('swivel','yoke'):
            for target in ('bezel','cap','frame'):
                clear(q[name],p[target])


def shielding():
    p = model()
    # Actual back closure blocks the full central opening. At the outer
    # seam a straight axial path runs into the conical rotor shoulder.
    for r,target in [(0,'cap'),(19.15,'swivel'),(25,'bezel')]:
        ray = m.block(.1,.1,-7,9).translate((r,0,0))
        blocked(ray,p[target])
    for side in (-1,1):
        # Blind socket, no hole through the outer ear.
        blocked(m.block(3,1,m.AXIS-.5,m.AXIS+.5).translate((13*side,0,0)),p['yoke'])
    for z in (0,1.8,2,3,4,5,5.5,6,7):
        # Protect the thin rotor corners where the through-slot meets the race.
        radius = max(m.JOURNAL/2,m.FOOT/2-max(0,z-2))
        x = max(m.SLOT,m.HEEL+m.SIDE-max(0,z-m.HEEL_T-.2))
        assert radius-hypot(x,m.HALF+m.SIDE) > 1.15, z


def make_plan(variant):
    if variant != 'P5':
        raise ValueError(variant)
    protect_recorded_intent(ROOT,REQ)
    scope = dict(design=variant, configuration='nominal rigid bodies with prescribed TPU passage envelopes')
    checks, questions = [], []
    for key,run,criterion in (
        ('kit', exports, 'Four PETG solids including paired hinge and two TPU solids'),
        ('mount', mounting, 'Keying, two-sided stops and upright removal through expanded aperture'),
        ('carry', carry, 'Plate-independent capture and assembled clearances'),
        ('kit', assembly, 'Through-slot assembly, shell insertion and skirt travel'),
        ('motion', joint, 'Printed pivot clearance, restraint, nominal fold and spin'),
        ('dust', shielding, 'Rear closure, shoulder overlap and blind hinge ends')):
        questions.append(Question(run.__name__, key, criterion, mode='CAD'))
        checks.append(assertion_check('p5.'+run.__name__, ((key,run.__name__),), run, 'verification.py',scope))
    for key, criterion in [('kit','Thrust drag and print quality'), ('mount','Peel effort and repeated removal'),
                           ('carry','Pocket retention and cap recovery'), ('dust','Lint ingress and hinge break-in'),
                           ('motion','Loaded retention, handling, comfort and wear')]:
        questions.append(Question('bench',key,criterion,mode='physical'))
    return Plan(variant,REQ,scope,tuple(checks),questions=tuple(questions))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan,('P5',)))
