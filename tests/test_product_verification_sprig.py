"""Sprig's digital screens cannot authorise the two real plates by themselves."""
from copy import deepcopy
from runpy import run_path

import pytest

from model.squirrel_sprig import verification
from product_verification.acceptance import denials, reviewed


@pytest.fixture(scope='module')
def evaluation():
    plan = verification.make_plan('sprig')
    return reviewed(verification.ROOT, 'sprig'), plan.evaluate()


def test_full_tail_and_viewer_pass_in_scope_while_the_print_is_denied(evaluation):
    registration, report = evaluation
    found = {row['id']: row['status'] for row in report['evidence']}
    assert all(found[key] == 'PASS' for key in ('form', 'beds', 'stance', 'travel', 'gravity', 'path', 'viewer'))
    assert found['hands'] == 'FAIL'
    reasons = denials(*registration, report, claim='print')
    assert set(reasons) == {
        'squirrel.motion/recovery: INCONCLUSIVE', 'squirrel.capture/settled: INCONCLUSIVE',
        'squirrel.release/hands: FAIL', 'squirrel.print/support: INCONCLUSIVE',
        'squirrel.print/passage: INCONCLUSIVE'}
    assert set(reasons) < set(denials(*registration, report, claim='product'))


def test_removing_the_brush_result_does_not_leave_a_passing_pair(evaluation):
    registration, original = evaluation
    report = deepcopy(original)
    beds = next(row for row in report['evidence'] if row['id'] == 'beds')
    assert {v['fixture']['file'] for v in beds['observations']} == {'body.step', 'tail.step'}
    beds['observations'] = [v for v in beds['observations'] if v['fixture']['file'] == 'body.step']
    assert any('missing measured fixture' in reason and 'tail.step' in reason
               for reason in denials(*registration, report, claim='print'))


def test_conflicting_gravity_observation_denies_a_nominal_pass(evaluation):
    registration, original = evaluation
    report = deepcopy(original)
    load = next(row for row in report['evidence'] if row['id'] == 'gravity')
    assert load['status'] == 'PASS'
    load['observations'][0]['status'] = 'FAIL'
    assert any(reason.startswith('squirrel.capture/gravity:')
               for reason in denials(*registration, report, claim='print'))


@pytest.mark.parametrize('path', ['model/squirrel_sprig/tail.step', 'model/squirrel_sprig/profiles/seat.json',
                                  'docs/objects/view-link.mjs', 'docs/sketch/selection.js',
                                  'execution/coordinator.py'])
def test_change_to_a_checked_input_invalidates_retained_evidence(path, monkeypatch):
    digest = verification.digest
    changed = verification.REPO/path
    monkeypatch.setattr(verification, 'digest', lambda p: '0'*64 if p == changed else digest(p))
    plan = verification.make_plan('sprig')
    report = plan.evaluate({'viewer', 'gravity', 'beds'})
    assert len(report['evidence']) == 3
    assert {row['status'] for row in report['evidence']} == {'INCONCLUSIVE'}


def test_translation_of_deposited_sections_keeps_bending_strain_about_their_centroids(monkeypatch):
    import numpy as np

    monkeypatch.syspath_prepend(str(verification.ROOT))
    bend = run_path(str(verification.ROOT/'bending.py'))
    u = np.repeat(np.arange(26.5, 40., 1.), 3)
    line = bend['ROOT'] + u[:, None] * bend['DIRECTION']
    relative = np.tile([-1., 0., 1.], 14)

    def section(shift):
        centres = line + (relative + shift)[:, None] * bend['N']
        sample = bend['section_data']
        monkeypatch.setitem(sample.__globals__, 'split', lambda *_: (centres, np.ones(len(centres))))
        return sample(None, None, 1.)

    centred, displaced = section(0.), section(1.5)
    assert displaced['neutral_offset'] == pytest.approx(np.full(14, 1.5))
    assert displaced['extreme'] == pytest.approx(np.ones(14))
    assert displaced['inertia'] == pytest.approx(centred['inertia'])
    first, second = [bend['flex'](s, 'open') for s in (centred, displaced)]
    assert second['peak_strain'] == pytest.approx(first['peak_strain'])
    assert second['datum_peak_strain'] == pytest.approx(2.5 * first['peak_strain'])
