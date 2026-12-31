"""The Pixel family gate must keep the whole face and both hands."""
from dataclasses import replace
import json

import cadquery as cq
import pytest

from model.pixel_arc import verification as pixel
from model.pixel_bridge import assessments as bridge
from model.pixel_roll import assessments as trial, records
from product_verification import Evidence, Status
from product_verification.acceptance import assess, reviewed


def test_registered_replacements_keep_the_reviewed_owner_and_digital_obligations():
    for name in ('bridge','roll'):
        plan = pixel.make_plan(name)
        want, candidate, _ = reviewed(pixel.ROOT,name)
        assert plan.scope == want.scope and plan.requirements == want.requirements
        assert {q.id for q in plan.questions if q.mode != 'physical'} == {c.id for c in plan.checks}
        assert len(plan.checks) == 13 and len(plan.questions) == 20
        assert all(any(path.endswith('_'+job+'.step') for path in candidate['inputs'])
                   for job in ('full','rim'))
    plan, _, _ = reviewed(pixel.ROOT,'arc')
    assert plan.requirements == want.requirements and plan.questions == want.questions


def controlled():
    """Positive control for the gate. Only the slab supplies a real CAD answer."""
    plan, _, fixtures = reviewed(pixel.ROOT,'roll')
    slab = {'slab':cq.Workplane('XY').box(80,150,2).val()}
    bank = pixel.bank_evidence(slab,pixel.rectangles(),plan.scope,fixtures['pixel.seat/bank']['cases'])
    assert bank.status == Status.PASS
    rest = tuple(Evidence(q.id,((q.requirement_id,q.id),),Status.PASS,
                          'Synthetic isolation control',__file__,plan.scope)
                 for q in plan.questions if q.id != 'bank' and q.mode != 'physical')
    return replace(plan,retained=(bank,*rest))


def reasons(plan, claim='print'):
    return assess(pixel.ROOT,plan,variant='roll',claim=claim)[1]


def test_complete_positive_control_then_remove_each_obligation_in_turn():
    p = controlled()
    assert not reasons(p) and len(reasons(p,'product')) == 7
    for i,e in enumerate(p.retained):
        deny = reasons(replace(p,retained=p.retained[:i]+p.retained[i+1:]))
        assert any(key.startswith('/'.join(e.targets[0])+':') for key in deny)
    bank = p.retained[0]
    partial = replace(bank, observations=bank.observations[:1])
    assert 'missing measured fixture' in reasons(replace(p,retained=(partial,*p.retained[1:])))[0]
    with pytest.raises(ValueError,match='non-applicability'):
        reasons(replace(p,non_applicable={'pixel.pickup':'new hinge'}))


def test_missing_conflicting_or_stale_evidence_against_a_passing_neighbour():
    p = controlled()
    ok, = [e for e in p.retained if e.id == 'transfer']
    for update in [{'status':s} for s in (Status.UNKNOWN,Status.INCONCLUSIVE,Status.FAIL)]+[
            {'scope':dict(p.scope,inputs='another cam')}]:
        fault = replace(ok,id='counterexample',**update)
        assert any('pixel.pickup/transfer' in r for r in reasons(
            replace(p,retained=(*p.retained,fault))))


def test_missing_or_edited_record_is_a_real_denial(monkeypatch,tmp_path):
    p = controlled()
    check, = [c for c in pixel.make_plan('roll').checks if c.id=='transfer']
    assembly = records.NOTES/'handling.json'
    monkeypatch.setattr(records,'NOTES',tmp_path)
    guarded = replace(p,checks=(replace(check,id='gate'),),
                      retained=tuple(e for e in p.retained if e.id!='transfer'))
    assert reasons(guarded)==['pixel.pickup/transfer: INCONCLUSIVE']
    data=json.loads(assembly.read_text())
    data['data']['0']['reach']['rejected'] = 99
    (tmp_path/'handling.json').write_text(json.dumps(data))
    assert reasons(guarded)==['pixel.pickup/transfer: INCONCLUSIVE']


def test_rejected_bridge_observation_cannot_be_erased():
    status, approach = bridge.approach()
    assert status == Status.FAIL and approach['conflicts']['first_touch_mm'] < -2.6
    status, hand = bridge.transfer()
    assert status == Status.FAIL and hand['articulated_skin']['crossings'] == 308
    assert bridge.hold()[0] == Status.INCONCLUSIVE


def test_wrong_arm_or_missing_phase_blocks_the_clamped_pose(monkeypatch):
    data = records.read('handling')
    assert trial.hold()[0] == Status.PASS
    assert trial.approach()[0] == Status.FAIL
    assert trial.transfer()[0] == Status.INCONCLUSIVE
    reach = data['0']['reach']
    monkeypatch.setattr(trial,'read',lambda k:data if k=='handling' else records.read(k))
    reach['phases']['lift']['passed'] -= 1
    reach['first'] = [{'phase':'lift','message':'rigid finger crossed'}]
    reach['rejected'] = 1
    assert trial.hold()[0] == Status.INCONCLUSIVE
    assert trial.transfer()[0] == Status.FAIL
    del reach['phases']['return']
    with pytest.raises(AssertionError):
        trial.hold()


def test_real_low_cam_cannot_hide_a_bad_torque_row(monkeypatch):
    resistance = records.read('resistance')
    resistance['rigid']['negative_drive'] += 1
    monkeypatch.setattr(trial,'read',lambda k:resistance if k=='resistance' else records.read(k))
    with pytest.raises(AssertionError):
        trial.transfer()


def test_omitting_a_failed_recovery_or_idealizing_the_bearing_cannot_clear_pickup(monkeypatch):
    drift = records.read('drift')
    resistance = records.read('resistance')
    current = dict(drift=drift,resistance=resistance,handling=records.read('handling'))
    monkeypatch.setattr(trial,'read',current.__getitem__)
    # A summary claiming success cannot erase the actual reversed witness.
    drift.update(straight_misses=0,crossings=0,missed=0,disagreement=0,contact_gaps=[0]*91)
    assert trial.approach()[0] == Status.FAIL
    drift['degrees'].pop()
    with pytest.raises(AssertionError):
        trial.approach()
    # Even an ideal bearing would still lack the closure and interval proofs.
    for part in ('skin','rigid'):
        resistance[part]['worst_yaw']['yaw_per_N_mm'] = 0
        resistance[part]['stalls_with_005_mm'] = 0
    status, result = trial.transfer()
    assert status == Status.INCONCLUSIVE
    assert any('continuous' in reason for reason in result['unresolved'])
    assert any('closing' in reason for reason in result['unresolved'])


def test_published_study_replays_the_actual_family_denials():
    from product_verification.acceptance import denials
    for name, file in [('arc','arc-control'), ('bridge','bridge-control'), ('roll','digital')]:
        run = json.loads((records.NOTES/(file+'.json')).read_text())
        assert run['exit_reason'] == 'criterion_failed' and run['error'] is None
        report = run['report']
        expected = reviewed(pixel.ROOT,name)
        reasons = denials(*expected,report,claim='print')
        assert run['acceptance'] == dict(claim='print',decision='DENY',reasons=reasons)
        if name == 'arc':
            assert 'pixel.seat/bank: FAIL' in reasons
            continue
        evidence = {e['id']:e for e in report['evidence']}
        assert len(evidence) == 13
        assert evidence['bank']['status'] == evidence['alignment']['status'] == 'PASS'
        study = json.loads(evidence['balance']['summary'])
        assert all(study['baseline'].values())
        assert study['short_ridge']['cases']['camera']['rise_mm'] > .77
        assert study['short_ridge']['cases']['D40']['tilt_deg'] > .57
        assert 'pixel.seat/balance: FAIL' in reasons
        assert 'pixel.pickup/approach: FAIL' in reasons
        if name == 'bridge':
            assert 'pixel.pickup/transfer: FAIL' in reasons
            assert 'pixel.pickup/hold: INCONCLUSIVE' in reasons
        else:
            assert 'pixel.pickup/transfer: INCONCLUSIVE' in reasons
            assert len(reasons) == 3
            assert len(denials(*expected,report,claim='product')) == 10
