"""Small mutations of the real release path independent of candidate checks."""
from dataclasses import replace
from itertools import product

import numpy as np
import pytest

from model.pixel_bridge.contract import reviewed
from model.pixel_bridge.release import decide
from model.pixel_bridge.seating import Face, TURN, contact, coverage, fixtures, upper, warp
from model.pixel_bridge.verification import current_scope
from product_verification import Evidence, Plan, Status


def complete():
    baseline = reviewed()
    scope = current_scope('arc')
    retained = tuple(Evidence('fixture.'+str(i), ((q.requirement_id, q.id),), Status.PASS,
                              'Synthetic coverage fixture', __file__, scope)
                     for i, q in enumerate(baseline.questions) if q.mode != 'physical')
    return Plan('arc', baseline.requirements, scope, retained=retained, questions=baseline.questions)


def verdict(plan):
    return decide(plan, variant='arc', stage='digital')


def test_missing_digital_obligation_cannot_hide_behind_green_or_physical():
    p = complete()
    good = verdict(p)
    assert good['digital_denials'] == {'owner': 'Declined in design review'}
    assert good['decision'] == good['product'] == 'DENY'
    assert len(good['physical_denials']) == 7
    omitted = replace(p, retained=p.retained[1:])
    assert verdict(omitted)['digital_denials']['pixel.seat/bank'] == 'UNKNOWN'
    with pytest.raises(ValueError, match='omitted'):
        verdict(replace(omitted, questions=p.questions[1:]))
    with pytest.raises(ValueError, match='exclusion'):
        verdict(replace(p, non_applicable={'pixel.seat': 'new mechanism'}))
    with pytest.raises(ValueError, match='inventory'):
        verdict(replace(p, requirements=p.requirements[1:]))
    with pytest.raises(ValueError, match='Changed'):
        verdict(replace(p, questions=(replace(p.questions[0], criterion='One little disc'),
                                      *p.questions[1:])))


@pytest.mark.parametrize('bad', [
    {'status': Status.FAIL}, {'status': Status.INCONCLUSIVE}, {'status': Status.UNKNOWN},
    {'scope': {'variant': 'arc'}}, {'scope': {'design': 'yesterday'}}])
def test_one_bad_or_stale_answer_denies_even_alongside_pass(bad):
    p = complete()
    extra = replace(p.retained[0], id='also', **bad)
    assert 'pixel.seat/bank' in verdict(replace(p, retained=(*p.retained, extra)))['digital_denials']
    with pytest.raises(ValueError, match='scope'):
        verdict(replace(p, scope={'variant': 'arc'}))


def test_small_disc_cannot_substitute_for_bank_even_at_same_count():
    cases = list(product(fixtures(), TURN))
    assert len(cases) == 12960 and len(TURN) == 72
    coverage(cases)
    assert all((f, 355) in cases for f in (Face(65, 100, 0, -15, 0), Face(65, 100, 0, 0, 0),
                                         Face(40, 0, 0, 0, 0), Face(56, 0, 0, -5, 0)))
    with pytest.raises(ValueError, match='Incomplete'):
        coverage([(Face(56, 0, 0, 0, 0) if f.width == 65 else f, a) for f, a in cases])
    with pytest.raises(ValueError, match='Incomplete'):
        coverage(cases[:-1])


def test_rocking_even_when_a_flat_face_has_no_collision():
    f = Face(65, 100, 0, 0, 0)
    narrow = np.array([[-25., -1], [25., -1], [25., 1], [-25., 1]])
    _, c = contact(narrow, f)
    assert c['centre_mm'] == 1 and c['residual_mm'] == -7
    broad = narrow * [1, 25]
    assert contact(broad, f)[1]['residual_mm'] > 2
    # High diagonal pair. At the centre both slopes can balance. Either
    # off-centre load tips onto a different third corner.
    planes = upper(broad, [.6, 0, .6, 0], f)
    assert len(planes) == 2 and f.span(planes[:, :2]).min() > .65
    # Artificially rescaling one layer to each footprint can reject even
    # a continuous plate. Keep this explicit sensitivity separate.
    x, y = np.mgrid[-34.:34.5:1., -50.:34.5:1.]
    plate = np.column_stack((x.ravel(), y.ravel()))
    small = Face(40, 0, 0, 0, 0)
    sites, _ = contact(plate, small)
    assert max(r['tilt_deg'] for r in warp(sites, small, whole=sites)) > .5
    assert max(r['tilt_deg'] for r in warp(sites, small, whole=plate)) < .5


def test_real_candidate_gate_denies_missing_even_with_every_other_answer_green():
    # Keep the owner rejection of Arc from masking the decision itself.
    p = complete()
    scope = current_scope('bridge')
    answers = tuple(replace(e, scope=scope) for e in p.retained)
    candidate = replace(p, scope=scope, variant='bridge', retained=answers)
    def run(plan, stage='digital'):
        return decide(plan, variant='bridge', stage=stage)
    assert run(candidate)['decision'] == 'PASS'
    assert run(candidate, 'product')['decision'] == 'DENY'
    for i, answer in enumerate(answers):
        name = '/'.join(answer.targets[0])
        verdict = run(replace(candidate, retained=answers[:i]+answers[i+1:]))
        assert verdict['decision'] == 'DENY' and verdict['digital_denials'] == {name:'UNKNOWN'}
    for update in ({'scope': {'variant':'bridge'}}, {'scope': dict(scope, design='previous')},
                   {'status': Status.FAIL}, {'status': Status.INCONCLUSIVE}, {'status': Status.UNKNOWN}):
        fault = replace(answers[0], id='extra', **update)
        assert run(replace(candidate, retained=(*answers, fault)))['decision'] == 'DENY'


def test_right_label_on_a_too_small_solid(monkeypatch):
    from model.pixel_bridge.seating import measure
    f = Face(65, 100, -5, -15, 5)
    assert measure(f, 7.6) == 6500
    original = Face.gauge
    monkeypatch.setattr(Face, 'gauge', lambda self,z: original(replace(self,width=56,length=0),z))
    with pytest.raises(ValueError, match='tool'):
        measure(f, 7.6)


def test_twelve_pad_candidate_tips_on_a_pair_one_layer_high():
    import json
    from model.pixel_bridge.contract import HERE
    from model.pixel_bridge.seating import patches
    data = json.loads((HERE/'notes/pad-trial.json').read_text())
    xy = np.array([(x, y) for x, runs in data['columns'] for a,b in runs
                   for y in np.arange(a,b+.01,data['step'])])
    groups = patches(xy)
    assert len(set(groups)) == 12 and len(xy) == 1834
    f = Face(56,0,0,5,0)
    sites, balance = contact(xy, f)
    assert balance['residual_mm'] > 2
    cases = warp(sites, f, whole=xy, separate=groups[f.inside(xy,.5)])
    row, = [r for r in cases if r['profile'] == 'pad 4,9 high']
    assert row['tilt_deg'] > 1.76 and row['reversal_mm'] > .93


def test_release_denies_missing_then_stale_real_assembly_record(tmp_path, monkeypatch):
    """Use actual Bridge check code with green neighbours, including the control."""
    from model.pixel_bridge import receipts
    from model.pixel_bridge.verification import make_plan
    import json
    launch = make_plan('bridge')
    step, = [c for c in launch.checks if c.id == 'pixel.fit.build']
    answers = tuple(replace(e, scope=launch.scope) for e in complete().retained
                    if e.targets != step.targets)
    plan = replace(launch, checks=(step,), retained=answers)
    def run():
        return decide(plan, variant='bridge', stage='digital')
    original = receipts.NOTES/'assembly.json'
    assert run()['decision'] == 'PASS'
    monkeypatch.setattr(receipts, 'NOTES', tmp_path)
    assert run()['digital_denials'] == {'pixel.fit/build':'UNKNOWN'}
    for key in ('sha256','inputs'):
        data = json.loads(original.read_text())
        data[key] = '0'*64
        (tmp_path/'assembly.json').write_text(json.dumps(data))
        result = run()
        assert result['decision'] == 'DENY'
        assert result['digital_denials'] == {'pixel.fit/build':'INCONCLUSIVE'}


def test_truncated_placement_generator_cannot_define_its_own_matrix(monkeypatch):
    from model.pixel_bridge import seating
    subset = [f for f in fixtures() if f.width != 65]
    monkeypatch.setattr(seating,'fixtures',lambda:iter(subset))
    with pytest.raises(ValueError,match='Incomplete'):
        coverage(list(product(seating.fixtures(), TURN)))


def test_intermediate_positions_and_continuous_balance_bound():
    from collections import Counter
    from model.pixel_bridge.seating import continuous, intermediate
    cases = set(intermediate())
    assert len(cases) == 320 and cases.isdisjoint(fixtures())
    assert Counter(f.width for f in cases) == {w:64 for w in (40,56,60,65,70)}
    assert any(-10 < f.y < -5 and 0 < abs(f.yaw) < 5 for f in cases)
    # Two short strips can carry a centred load. Sliding a disc towards
    # an end can leave a single tip or lose the second strip altogether.
    short = np.asarray(list(product((-13., 13.), (-11., 11.))))
    assert contact(short, Face(40,0,0,0,0))[1]['residual_mm'] > 2
    assert continuous(short)['discs']['covered'] < 100
    broad = np.asarray(list(product((-12.,12.), range(-48,31,2))))
    result = continuous(broad)
    assert result['bank']['covered'] == 250 and result['discs']['covered'] == 100
    assert result['bank']['residual_mm'] < 2


def test_missing_diagonal_or_unseen_collision_denies_the_real_pickup(monkeypatch):
    """Isolate a single failure by making every other answer synthetic green."""
    from model.pixel_bridge import assessments, receipts
    from model.pixel_bridge.verification import make_plan
    launch = make_plan('bridge')
    step, = [c for c in launch.checks if c.id == 'pixel.pickup.approach']
    retained = tuple(replace(e, scope=launch.scope) for e in complete().retained
                     if e.targets != step.targets)
    plan = replace(launch, checks=(step,), retained=retained)
    primary = receipts.read('handling')
    reach = primary['reach']
    reach.update(open=.1, strict=None)
    reach['steering']['alternate'] = .1
    original = [dict(row, strict=None) for row in receipts.read('entry')]
    def run(rows):
        records = {'entry': rows, 'handling': primary}
        monkeypatch.setattr(assessments, 'read', lambda k:records[k] if k in records else receipts.read(k))
        return decide(plan, variant='bridge', stage='digital')
    assert run(original)['decision'] == 'PASS'
    assert run(original[:-1])['decision'] == 'DENY'
    for update in ({'nail_mm':0.}, {'bound':-.01}, {'crossings':1}, {'drive':0.},
                   {'strict':'r against plate skin crosses surface'}):
        verdict = run([*original[:-1], {**original[-1], **update}])
        assert verdict['decision'] == 'DENY'
        assert verdict['digital_denials'] == {'pixel.pickup/approach':'FAIL'}


def test_loaded_grip_denied_despite_positive_skin_and_equilibrium_results(monkeypatch):
    """Opposing evidence from the very same pose must deny both stages."""
    import json
    from model.pixel_bridge import assessments, receipts
    from model.pixel_bridge.verification import make_plan
    # Pin the adverse observations from c3bf550f. A future corrected
    # carry must still reject this control without having to collide itself.
    sample = receipts.read('handling')
    sample['reach'].update(count=533, crossings=308, open=-2.6665004859290047,
                           clamped=-3.335870374600784, bound=-3.335870377789096,
                           worst=dict(label='raise 354', key='plate', part='distph3_coll_r'))
    sample['reach']['steering']['alternate'] = -3.0507750936463367
    monkeypatch.setattr(assessments, 'read', lambda k:sample if k == 'handling' else receipts.read(k))
    launch = make_plan('bridge')
    pickup = tuple(c for c in launch.checks if c.id.startswith('pixel.pickup.'))
    assert len(pickup) == 3
    # Give every question an additional PASS in the current scope.
    retained = tuple(replace(e, scope=launch.scope) for e in complete().retained)
    plan = replace(launch, checks=pickup, retained=retained)
    for stage in ('digital','product'):
        verdict = decide(plan, variant='bridge', stage=stage)
        assert verdict['decision'] == verdict['product'] == 'DENY'
        assert verdict['digital_denials'] == {
            'pixel.pickup/approach':'FAIL', 'pixel.pickup/transfer':'FAIL',
            'pixel.pickup/hold':'INCONCLUSIVE'}
        facts = {e['id']:json.loads(e['summary']) for e in verdict['report']['evidence']
                 if e['id'].startswith('pixel.pickup.')}
        approach = facts['pixel.pickup.approach']
        assert approach['conflicts']['first_touch_mm'] < -2.66
        assert approach['conflicts']['swivel_recovery_mm'] < -3
        assert all(r['crossings'] == 0 for r in approach['bent_entries'])
        transfer = facts['pixel.pickup.transfer']['articulated_skin']
        assert transfer['count'] == 533 and transfer['crossings'] == 308
        assert transfer['worst']['key'] == 'plate' and transfer['bound'] < -3.33
        hold = facts['pixel.pickup.hold']
        assert hold['loaded_pose_gap_mm'] < -3.33 and len(hold['backing']) == 2
