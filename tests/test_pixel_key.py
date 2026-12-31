"""The new geometry gets the same review. Contradictory evidence must deny."""
from dataclasses import replace
import json

import cadquery as cq
import pytest

from model.pixel_arc import verification as pixel
from model.pixel_key import checks, key, records, seat
from product_verification import Evidence, Status
from product_verification.acceptance import assess, denials, reviewed


def reasons(plan):
    return assess(pixel.ROOT,plan,variant='key',claim='print')[1]


def test_key_review_fixtures_and_all_requirements_survive_an_architecture_change():
    plan = pixel.make_plan('key')
    expected, candidate, fixtures = reviewed(pixel.ROOT,'key')
    for older in ('arc','bridge','roll'):
        before, _, earlier = reviewed(pixel.ROOT,older)
        assert plan.requirements == before.requirements
        assert plan.questions == before.questions and fixtures == earlier
    assert 'model/pixel_key/key_full.step' in candidate['inputs']
    assert 'model/pixel_key/key_rim.step' in candidate['inputs']
    assert {q.id for q in expected.questions if q.mode!='physical'}=={c.id for c in plan.checks}
    assert len(plan.checks)==13 and len(expected.questions)==20


def test_real_flat_face_control_then_shrink_remove_or_contradict():
    plan, _, fixtures = reviewed(pixel.ROOT,'key')
    body = {'plate':cq.Workplane('XY').box(82,156,2).val()}
    cases = fixtures['pixel.seat/bank']['cases']
    bank = pixel.bank_evidence(body,pixel.rectangles(),plan.scope,cases)
    rest = tuple(Evidence(q.id,((q.requirement_id,q.id),),Status.PASS,
                          'Synthetic isolation control',__file__,plan.scope)
                 for q in plan.questions if q.id!='bank' and q.mode!='physical')
    p = replace(plan,retained=(bank,*rest))
    assert not reasons(p)
    puck = cq.Face.makeFromWires(cq.Workplane('XY').circle(28).val())
    small = pixel.bank_evidence(body,[puck],plan.scope,cases)
    assert small.status!=Status.PASS and reasons(replace(p,retained=(small,*rest)))
    for i,row in enumerate(p.retained):
        missing = reasons(replace(p,retained=p.retained[:i]+p.retained[i+1:]))
        assert any(r.startswith('/'.join(row.targets[0])+':') for r in missing)
    good, = [r for r in rest if r.id=='transfer']
    stale = replace(good,id='old',scope=dict(plan.scope,inputs='old button'))
    assert reasons(replace(p,retained=(*p.retained,stale)))
    for status in (Status.UNKNOWN,Status.INCONCLUSIVE,Status.FAIL):
        conflict = replace(good,id='opposed',status=status)
        assert reasons(replace(p,retained=(*p.retained,conflict)))
    with pytest.raises(ValueError,match='non-applicability'):
        reasons(replace(p,non_applicable={'pixel.pickup':'different mechanism'}))


def test_ridge_on_the_real_surface_is_a_failure_even_after_bank_passes():
    parts = {name:p.val() for name,p in key.installed().items()}
    plan, _, fixtures = reviewed(pixel.ROOT,'key')
    nominal = pixel.bank_evidence(parts,pixel.rectangles(),plan.scope,fixtures['pixel.seat/bank']['cases'])
    assert nominal.status == Status.PASS
    actual = seat.rock(parts)
    assert not actual['passes']
    assert actual['end_mm'] < actual['needed_end_mm']
    assert actual['spread_cap']['D40_mm'] < actual['spread_cap']['bank_mm'] < actual['spread_mm']
    assert actual['cases']['camera']['rise_mm'] > .68
    assert actual['cases']['D40']['tilt_deg'] > .57
    for name in ('USB','camera'):
        case = actual['cases'][name]
        assert case['further_001_mm3'] > 0 and 0 < case['outer_load_fraction'] < 1


def test_failed_hand_paths_and_printed_roof_deny_separately():
    hold, result = checks.hold()
    assert checks.approach()[0] == hold == Status.FAIL
    pitch = result['pitch']
    assert pitch['weight_pitch_Nmm']==pytest.approx(17.658)
    assert pitch['best_index_to_site_mm']>0.001 and pitch['skin_travel_among_clear_mm']>0.001
    for side, trial in pitch['signed'].items():
        assert min(trial['minimum_Nmm_per_N'].values())>0
        for solution in trial['with_hypothetical_extra_contact'].values():
            assert len(solution['contact_N'])==5 and solution['contact_N'][-1]>0
        assert result['loads'][side]['solutions']['0.50_None']=='impossible'
        assert len(result['loads'][side]['sites'])==4
    status, result = checks.transfer(key.ring().val())
    assert status==Status.FAIL and result['unsupported'] > 0
    assert result['attempts']['reverse']['rejected'] > 0
    assert result['attempts']['0']['phases']['lift']['samples']==37
    status,data = checks.sliced()
    assert status==Status.FAIL and not data['checks']['roof']
    assert not data['checks']['loaded_cam_clearance_mm']


def test_changed_or_missing_hand_receipt_cannot_inherit_a_pass(tmp_path,monkeypatch):
    actual = pixel.make_plan('key')
    check, = [c for c in actual.checks if c.id=='transfer']
    payload = json.loads((records.NOTES/'handling.json').read_text())
    plan, _, fixtures = reviewed(pixel.ROOT,'key')
    body = {'slab':cq.Workplane('XY').box(82,156,2).val()}
    bank = pixel.bank_evidence(body,pixel.rectangles(),plan.scope,fixtures['pixel.seat/bank']['cases'])
    others = tuple(Evidence(q.id,((q.requirement_id,q.id),),Status.PASS,
                            'Synthetic isolation control',__file__,plan.scope)
                   for q in plan.questions if q.id not in ('bank','transfer') and q.mode!='physical')
    partial = replace(plan,checks=(check,),retained=(bank,*others))
    monkeypatch.setattr(records,'NOTES',tmp_path)
    assert reasons(partial)==['pixel.pickup/transfer: INCONCLUSIVE']
    payload['data']['reverse']['reach']['rejected'] = 0
    (tmp_path/'handling.json').write_text(json.dumps(payload))
    assert reasons(partial)==['pixel.pickup/transfer: INCONCLUSIVE']


def test_both_stored_denials_are_current_and_include_every_applicable_gate():
    plan, entry, fixtures = reviewed(pixel.ROOT,'key')
    for name,claim in [('digital','print'),('product','product')]:
        run = json.loads((records.NOTES/(name+'.json')).read_text())
        assert run['error'] is None and run['exit_reason']=='criterion_failed'
        report = run['report']
        outcome = denials(plan,entry,fixtures,report,claim=claim)
        assert run['acceptance']==dict(claim=claim,decision='DENY',reasons=outcome)
        assert len(report['evidence'])==13
        for target in ('seat/balance','pickup/approach','pickup/transfer','pickup/hold','make/slice'):
            assert 'pixel.'+target+': FAIL' in outcome
        assert 'pixel.motion/retention: INCONCLUSIVE' in outcome
        assert 'pixel.fit/stack: INCONCLUSIVE' in outcome
        assert sum('missing evidence provider' in reason for reason in outcome)==(7 if claim=='product' else 0)


def test_view_accepts_only_the_other_diagonal_of_the_same_flat_patch():
    points = [0,0,0, 100,0,0, 100,100,0, 0,100,0]
    a,b = [0,1,2,0,2,3], [0,1,3,1,2,3]
    checks.same_ring([points,a],[points,b])
    bent = points[:-1]+[.01]
    for left,right in [
        ([points,a],[points,b[:3]]), ([points,a],[points,b[::-1]]),
        ([points,a],[bent,a]), ([bent,a],[bent,b]), ([points,a],[points,a+a])
    ]:
        with pytest.raises(AssertionError):
            checks.same_ring(left,right)
