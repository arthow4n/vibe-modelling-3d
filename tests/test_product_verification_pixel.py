"""Preserve the behaviour, including the first contact which ruled out Arc."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess

import cadquery as cq
import pytest

from model.pixel_arc import verification as arc
from product_verification import Check, Status
from product_verification.acceptance import assess, reviewed

ROOT = Path(__file__).resolve().parents[1]


def test_arc_real_command_rejects_instability_even_with_unresolved_questions():
    run = subprocess.run(['./execute.py', '--threads', '1', 'model/pixel_arc/verification.py',
                          '--variant', 'arc', '--accept', 'print'], cwd=ROOT, capture_output=True, text=True)
    data = json.loads(run.stdout)
    assert run.returncode == 1 and data['error'] is None, run.stderr
    assert data['exit_reason'] == 'criterion_failed'
    assert data['acceptance']['decision'] == 'DENY'
    assert 'pixel.seat/bank: FAIL' in data['acceptance']['reasons']
    rows = {r['id']: r for r in data['report']['requirements']}
    assert rows['pixel.pickup']['coverage'] == 'uncovered'
    evidence = {e['id']: e for e in data['report']['evidence']}
    assert evidence['disc']['status'] == 'PASS'
    assert evidence['bank']['status'] == 'FAIL'
    observations = evidence['bank']['observations']
    assert [o['fixture']['y_mm'] for o in observations] == [0, -15]
    for o, margin in zip(observations, [-24.89, -9.89], strict=True):
        assert o['fixture']['area_mm2'] == 6500 and o['fixture']['swivel_deg'] == 0
        assert o['first_mm'] == pytest.approx(7.50)
        assert o['parts'] == ['rotor'] and o['lands'] == 2
        assert o['margin_mm'] == pytest.approx(margin, abs=.01)
        assert o['support_y_bound_mm'] < o['fixture']['y_mm']
        assert o['status'] == 'FAIL'


def test_flat_reference_passes_only_the_bank_question():
    plan, _, fixtures = reviewed(arc.ROOT, 'arc')
    flat = {'slab': cq.Workplane('XY').box(80, 150, 2).val()}
    result = arc.bank_evidence(flat, arc.rectangles(), plan.scope, fixtures['pixel.seat/bank']['cases'])
    assert result.status == Status.PASS
    assert all(o['margin_mm'] > 0 and o['first_mm'] == 1 for o in result.observations)
    # A stable bank cannot qualify a grip. Bridge's independent hand check
    # failed approach and transfer even with passing support evidence.
    targets = (('pixel.pickup', 'approach'), ('pixel.pickup', 'transfer'))
    hand = replace(result, id='hand', targets=targets, status=Status.FAIL,
                   summary='Alternate fingers cross the case', observations=())
    plan = replace(plan, retained=(result, hand))
    _, reasons = assess(arc.ROOT, plan, variant='arc', claim='print')
    assert not any('pixel.seat/bank' in r for r in reasons)
    assert {'pixel.pickup/approach: FAIL', 'pixel.pickup/transfer: FAIL'} <= set(reasons)


@pytest.mark.parametrize('bad_face', ['disc', 'one-pose', 'same-bounds-with-hole'])
def test_measured_footprints_override_a_full_face_label_and_pass(bad_face):
    plan, _, fixtures = reviewed(arc.ROOT, 'arc')
    slab = {'slab': cq.Workplane('XY').box(80, 150, 2).val()}
    faces = list(arc.rectangles())
    if bad_face == 'disc':
        faces = [cq.Face.makeFromWires(cq.Workplane('XY').circle(28).val())]
    if bad_face == 'one-pose':
        faces.pop()
    if bad_face == 'same-bounds-with-hole':
        hole = cq.Workplane('XY').circle(10).val()
        faces[0] = cq.Face.makeFromWires(faces[0].outerWire(), [hole])
    measured = arc.bank_evidence(slab, faces, plan.scope, fixtures['pixel.seat/bank']['cases'])
    assert measured.status == Status.INCONCLUSIVE
    wrong = replace(measured, summary='Full 65 × 100 face in both placements', status=Status.PASS)
    plan = replace(plan, checks=(Check('full-face', arc.BANK, lambda: (wrong,)),))
    _, reasons = assess(arc.ROOT, plan, variant='arc', claim='print')
    assert any(r.startswith('pixel.seat/bank: missing measured fixture') for r in reasons)
