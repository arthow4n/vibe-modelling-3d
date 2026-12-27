"""Integrated witnesses for the transverse lock. All poses use assembly mm."""
from functools import cache

import inset_design as d
from light_slide_checks import clear, liner_envelopes, overlap
from rotary_refinement_design import seating_stops


def fit():
    body, lid = d.shells()
    lower, upper = liner_envelopes()
    clear(lower, body)
    clear(upper, lid)
    for envelope in (lower, upper):
        clear(envelope, d.bolt())
    clear(body, lid)
    for stop in seating_stops(d.CASE):
        assert overlap(lid.translate((0, 0, -.2)), stop) > .1, 'Missed seating land'
    for lift in (0, .4, 2, 6, 12, 21, 28, 35, 90, 110):
        delta = (0, 0, lift)
        moving = lid.translate(delta)
        clear(lower, moving)
        clear(lower, upper.translate(delta))
        clear(body, upper.translate(delta))
        clear(body, moving)
        clear(d.bolt().translate((-d.TRAVEL+1.52, d.GAP, 0)), moving)


@cache
def displaced(delta):
    """Prescribed spring envelope only. Keep the actual spine, root and nose."""
    if not delta:
        return d.bolt()
    left = d.DOG-d.DOG_WIDTH/2
    right = left+d.DOG_WIDTH
    root = d.ROOT-1
    # Hold the last two mm parallel. Smoothly bend the straight portion to
    # the specified tip offset. The beam screen separately considers rotation.
    blank = d.bolt().cut(d.block(left-1, root, d.TIP-1, 32.54, d.Z-8, d.Z+8))

    def y(x):
        t = (root-x)/(root-right)
        return d.BACK+delta*t*t*(3-t)/2

    edge = [(right+(root-right)*i/16, y(right+(root-right)*i/16)) for i in range(17)]
    outline = [(left, d.TIP+delta), (right, d.TIP+delta)] + edge
    outline += [(x, h+d.LEAF) for x, h in reversed(edge)] + [(left, y(right)+d.LEAF)]
    assert y(right)+d.LEAF < 32.55, 'Leaf bottoms against the spine'
    return blank.union(d.profile(outline, d.Z-d.HEIGHT/2, d.HEIGHT))


def stroke():
    return [*range(int(d.TRAVEL)+1), d.TRAVEL]


def motion():
    body, lid = d.shells()
    # Full entry through the side with lid removed. The sloping mouth
    # compresses the dog as it goes through the restriction.
    for travel, bend in ((62, 0), (42, 0), (25, 0), (24, 0), (23, .3),
                         (22, 1.3), (21, 1.75), (19, 1.75), (17, 1.75), (d.TRAVEL, 1.75), (d.TRAVEL, 0)):
        clear(displaced(bend).translate((-travel, 0, 0)), body)
    for travel in stroke():
        moved = displaced(0 if travel in (0, d.TRAVEL) else 1.15).translate((-travel, 0, 0))
        clear(moved, body)
        clear(moved, lid)
    for travel in (0, d.TRAVEL):
        parked = d.bolt().translate((-travel, 0, 0))
        clear(parked, body)
        for shift in (-1., 1.):
            assert overlap(parked.translate((shift, 0, 0)), body) > .1, 'No ramp approach'
        for shift in (-1.9, 1.9):
            assert overlap(parked.translate((shift, 0, 0)), body) > 1, 'Missing park or stop'
        for delta in ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            assert overlap(parked.translate(delta), body) > 1, 'Lid-off escape'
    # Pull toward the assembly port at the outward limit of the rail.
    assert overlap(d.bolt().translate((-d.TRAVEL-1, d.GAP, 0)), body) > 5


def retention():
    body, lid = d.shells()
    pin = d.bolt()
    # Early lift is lash. At full upward bolt float the eye must still be
    # blocked, including tilts around the other side and an offset cap.
    clear(lid.translate((0, 0, .4)), pin)
    axis = (0, 0, d.CASE.rim)
    for sign in (-1, 1):
        for direction in ((1, 0, d.CASE.rim), (0, 1, d.CASE.rim)):
            rocked = lid.rotate(axis, direction, .8*sign).translate((sign*.2, 0, 1.6))
            for shift in (0, .6, 1.52):
                assert overlap(rocked, pin.translate((-shift, 0, d.GAP))) > 5, 'Lost eye'
    assert overlap(body, pin.translate((0, 0, .5))) > 10, 'Missing guide roof'
    # Witness actual uninterrupted land on both sides, excluding the lead chamfer.
    for a, b in ((7.2, 9.4), (18.6, 21.6)):
        slab = d.block(a, b, d.BACK+d.GAP, d.FRONT+d.GAP, d.Z-d.HEIGHT/2, d.Z+d.HEIGHT/2)
        assert abs(overlap(pin.translate((-1.52, d.GAP, 0)), slab)-slab.val().Volume()) < .001
        assert overlap(body, slab.translate((0, 0, .5))) > 2
    clear(lid.translate((0, 0, 1.6)), pin.translate((-d.TRAVEL, 0, 0)))


def weight():
    from rotary_case_design import case
    old = case()
    reference = sum(old[k].val().Volume() for k in ('body', 'cap'))
    rigid = sum(s.val().Volume() for s in (*d.shells(), d.bolt()))
    assert rigid < .8*reference, (rigid, reference)
    return rigid, reference


# Middle scenario for the comparisons and inspection. No material calibration.
MIDDLE_BEAM = (2300., d.LAND-d.TIP, 20., .2)


def spring_stiffness(modulus, length):
    return modulus*d.HEIGHT*d.LEAF**3/(4*length**3)


def screen():
    """Conditional beam and ramp-contact comparisons, not a pull-off rating."""
    # At .3 per side worn guide play, allow rotation across the remaining
    # bearing span, then consume .2 more for local eye position error.
    rocking = .6/25
    slope = (d.LAND-d.POCKET)/d.RAMP
    # Free run includes the uncompressed part of each ramp. Allow .25
    # axial error and .45 extra radial gap (guide float + local error).
    retreat = d.PARK+.25+(d.TIP-d.POCKET+.45)/slope
    eye_motion = .3 + (d.CASE.rim-d.Z)*rocking+.2
    nose = d.NOSE-d.LEAD-retreat
    far = nose-(d.EYE[1]+d.SIDE)
    assert far > 3 and nose > d.EYE[1]+eye_motion
    assert d.NOSE-d.TRAVEL+retreat < d.EYE[0]-eye_motion
    # Allow loss of one reaction. Take the load over just the final
    # 2.2 mm of the near guide or 3 mm of the far guide.
    load = 20.
    depth = d.FRONT-d.BACK
    roof = d.CASE.seam-(d.Z+d.HEIGHT/2+d.GAP)
    guide = 1.5*load*(d.BORE[1]-d.BORE[0])/(2.2*roof**2)
    foot = 4.5-d.GAP-.2
    eye = 1.5*load*(d.BORE[1]-d.BORE[0]+.4)/((d.EYE[1]-d.EYE[0])*foot**2)
    bolt = 6*load*13/(depth*d.HEIGHT**2)  # one-sided cantilever
    assert max(eye, guide) < 8 and bolt < 15
    results = []
    for modulus, delta, length, friction in (
            (1600., .60, 21., 0.), MIDDLE_BEAM, (3000., 1.30, 19., .35)):
        k = spring_stiffness(modulus, length)
        strain = 1.5*d.LEAF*delta/length**2
        drive = k*delta*((slope+friction)/(1-friction*slope)+friction)
        energy = k*delta**2/2
        # Compare with work of sustained 2g acceleration through the
        # entire approach and ramp (3.2 g moving mass assumed).
        assert energy > .0032*2*9.81*(d.PARK+.25+d.RAMP)
        assert strain < .009 and drive < 10
        results.append((k, strain, drive, energy))
    assert 1.5*d.LEAF*2/19**2 < .013  # single assembly, uncalibrated
    return far, eye_motion, guide, eye, bolt, results


def window_trim():
    body, _ = d.shells()
    printed = d.print_body()
    assert len(printed.val().Solids()) == 1, 'Disconnected bridge web'
    # Clip straight through each waist from outside, stopping at the
    # channel face. The entire remaining body must match the working CAD.
    trimmed = printed
    for x in d.WEB_CENTERS:
        cut = d.block(x-1.1, x+1.1, d.BORE[1], d.FACE+1,
                      d.Z-d.WINDOW_HALF, d.Z+d.WINDOW_HALF)
        assert overlap(printed, cut) > 10, 'Missing web'
        clear(d.bolt().translate((0, d.GAP, 0)), cut)
        trimmed = trimmed.cut(cut)
    for a, b in ((body, trimmed), (trimmed, body)):
        assert sum(s.Volume() for s in a.cut(b).val().Solids()) < .001, 'Trim changed shell'


def grip():
    body, lid = d.shells()
    # Historical 1 x 5 mm witness. Establishes exposure at samples only.
    for travel in stroke():
        probe = d.block(1-travel, 2-travel, d.FRONT, d.FACE+6, d.Z-2.5, d.Z+2.5)
        clear(probe, body)
        clear(probe, lid)
        moved = d.bolt().translate((-travel, 0, 0))
        assert overlap(probe.translate((0, -.2, 0)), moved) > .6, 'Grip out of reach'
        clear(moved, d.block(-40, 40, d.FACE-1, d.FACE+2, d.Z-7, d.Z+7))


# Radius of MyoHand distal_thumb_coll_r, myo-sim 0.2.3. See notes/inset_mini.md.
RADIUS = 6.5


def round_contact(body, *, radius=RADIUS, front=d.FRONT):
    """Best-centred constant contact on a fictitious plane across the ridges."""
    import cadquery as cq
    from assembly_geometry import PairRequirement, check_pair

    x = (sum(d.SLOT) + d.TRAVEL)/2
    path = cq.Edge.makeLine((x, front+radius, d.Z), (x-d.TRAVEL, front+radius, d.Z))
    return check_pair(path, body, PairRequirement('Round gauge clears the body for the whole stroke',
                      min_gap_mm=radius), first='gauge centre path', second='trimmed body')


def handling(shells, scope):
    from product_verification import Check, DesignDecision, Evidence, Question, Status, engineering_evidence

    record = 'notes/inset_mini.md#physical-feedback'
    hand = ('closure.handling', 'hand')
    gauge = ('closure.handling', 'round-contact')
    trial = Evidence('mini.print', (hand,), Status.FAIL,
                     'Owner confirmed correct drawing and print. Lock unusable by hand. Mini identified by context.',
                     record, {'design': 'inset-mini'})
    hold = DesignDecision('inset.hold', 'Hand operation failed on the test piece. Hold both prints.', record)

    def measure():
        return (engineering_evidence(gauge[1], (gauge,), round_contact(shells()[0]),
                                     'inset_checks.py#round_contact', scope),)

    return ([Question(hand[1], hand[0], 'Operate the lock by hand', 'physical'),
             Question(gauge[1], gauge[0], f'Carry a rigid R{RADIUS:g} mm gauge across the crest plane',
                      'CAD', 'Single fixed contact, centred guide. No skin compliance, regrip or drive force.')],
            [Check(gauge[1], (gauge,), measure)], (trial,), (hold,))


def make_plan(variant, baseline):
    from product_verification import Plan, Question, assertion_check
    from recessed_closure_study import make_plan as study

    if variant != 'inset-pla':
        raise ValueError(variant)
    requirements = study('recessed-slider-study', baseline).requirements
    scope = {'design': variant, 'material': 'PLA', 'liner': 'uniform L20'}
    questions, checks, retained, decisions = handling(d.shells, scope)
    questions.extend(Question('use', r.id, 'Actual use with both cups and contents', 'physical')
                     for r in requirements)
    for run, req, criterion in (
            (fit, 'closure.short-overlap', 'L20 envelopes clear four-land seating and sampled OPEN lift'),
            (motion, 'closure.captive', 'Prescribed entry and slide, indexed parks and lid-off stops'),
            (retention, 'lined.lid-lift', 'Bilateral bolt support and obstruction under prescribed rocking'),
            (window_trim, 'closure.handling', 'Clipping both print webs restores the exact operating shell'),
            (grip, 'closure.handling', 'A 1 × 5 mm strip reaches a ridge at sampled slide positions'),
            (screen, 'research.force', 'Provisional load, ramp work and flexure screens in stated scenarios'),
            (weight, 'lined.shell-weight', 'Reduce rigid CAD volume at least 20% including slide')):
        key = 'inset.'+run.__name__
        questions.append(Question(key, req, criterion, 'analytical' if run is screen else 'CAD'))
        checks.append(assertion_check(key, ((req, key),), run, 'inset_checks.py#'+run.__name__, scope))
    return Plan(variant, requirements, scope, questions=tuple(questions), checks=tuple(checks),
                retained=retained, decisions=decisions)
