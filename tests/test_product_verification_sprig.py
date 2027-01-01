"""Sprig's digital screens cannot authorise the two real plates by themselves."""
from copy import deepcopy
import json
from runpy import run_path
from shutil import copyfile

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


def test_a_passing_label_cannot_erase_the_failed_grip(evaluation):
    registration, original = evaluation
    report = deepcopy(original)
    grip = next(row for row in report['evidence'] if row['id'] == 'hands')
    left, right, pair = grip['observations']
    assert [row['fixture'] for row in (left, right, pair)] == ['l', 'r', 'paired']
    assert all(row['status'] == 'FAIL' for row in (left, right, pair))
    assert max(left['self_mm'], right['self_mm'], right['tail_mm']) < 0
    assert pair['missed'] == 10

    question = next(q for r in report['requirements'] for q in r['questions'] if q['id'] == 'hands')
    question['status'] = grip['status'] = 'PASS'
    for claim in ('print', 'product'):
        assert any(reason.startswith('squirrel.release/hands: stale, contradictory or incomplete evidence')
                   for reason in denials(*registration, report, claim=claim))


@pytest.fixture
def copied_sprig(evaluation, tmp_path, monkeypatch):
    (_, candidate, _), original = evaluation
    root = tmp_path / 'model/squirrel_sprig'
    for name in candidate['inputs']:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(verification.REPO / name, target)
    inventory = root / 'notes/verification_sources.json'
    copyfile(verification.ROOT / 'notes/verification_sources.json', inventory)
    monkeypatch.setattr(verification, 'ROOT', root)
    monkeypatch.setattr(verification, 'REPO', tmp_path)
    monkeypatch.setattr(verification, 'DOCS', tmp_path / 'docs')
    assert verification.make_plan('sprig').scope == original['scope']
    return root


@pytest.mark.parametrize('change', ['criterion', 'remove requirement', 'remove fixture', 'provenance'])
def test_unchanged_tested_files_cannot_transfer_a_report_to_a_changed_brief(evaluation, copied_sprig, change):
    (_, candidate, _), original = evaluation
    inventory = copied_sprig / 'notes/verification_sources.json'
    record = json.loads(inventory.read_text())
    if change == 'criterion':
        next(q for q in record['digital'] if q[1] == 'hands')[3] = 'Check only one hand.'
    elif change == 'remove requirement':
        record['user_requirements'] = [r for r in record['user_requirements'] if r['id'] != 'squirrel.bed']
        for key in ('digital', 'physical'):
            record[key] = [q for q in record[key] if q[0] != 'squirrel.bed']
    elif change == 'remove fixture':
        record['fixtures']['squirrel.release/hands']['cases'].remove('paired')
    else:
        record['user_requirements'][0]['source']['statement'] = 'Changed source.'
    inventory.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n')
    changed = reviewed(copied_sprig, 'sprig')
    assert changed[1] == candidate
    assert verification.identity(candidate['inputs']) == candidate['tested_sha256']
    for claim in ('print', 'product'):
        with pytest.raises(ValueError, match='stale verification inputs'):
            denials(*changed, original, claim=claim)


def test_missing_dependency_stops_the_plan(copied_sprig):
    (copied_sprig / 'bending.py').unlink()
    with pytest.raises(ValueError, match='Missing verification input or fixture .*bending.py'):
        verification.make_plan('sprig')


def test_removing_the_brush_result_does_not_leave_a_passing_pair(evaluation):
    registration, original = evaluation
    report = deepcopy(original)
    beds = next(row for row in report['evidence'] if row['id'] == 'beds')
    assert {v['fixture']['file'] for v in beds['observations']} == {'body.step', 'tail.step'}
    beds['observations'] = [v for v in beds['observations'] if v['fixture']['file'] == 'body.step']
    for claim in ('print', 'product'):
        assert any('missing measured fixture' in reason and 'tail.step' in reason
                   for reason in denials(*registration, report, claim=claim))


def test_conflicting_gravity_observation_denies_a_nominal_pass(evaluation):
    registration, original = evaluation
    report = deepcopy(original)
    load = next(row for row in report['evidence'] if row['id'] == 'gravity')
    assert load['status'] == 'PASS'
    load['observations'][0]['status'] = 'FAIL'
    assert any(reason.startswith('squirrel.capture/gravity:')
               for reason in denials(*registration, report, claim='print'))


@pytest.mark.parametrize('path', [
    'model/squirrel_sprig/tail.step', 'model/squirrel_sprig/profiles/seat.json', 'model/squirrel_sprig/brush.py',
    'docs/objects/view-link.mjs', 'docs/sketch/selection.js', 'execution/coordinator.py',
    'model/squirrel_sprig/bending.py', 'model/squirrel_sprig/verification.py',
    'model/squirrel_sprig/notes/access.json', 'model/squirrel_sprig/proof.py',
    'model/squirrel_sprig/notes/verification_sources.json',
])
def test_change_to_a_checked_input_invalidates_retained_evidence(copied_sprig, path):
    changed = copied_sprig.parents[1] / path
    if changed.name == 'verification_sources.json':
        record = json.loads(changed.read_text())
        record['candidates'][0]['tested_sha256'] = '0' * 64
        changed.write_text(json.dumps(record))
    elif changed.name == 'bending.py':
        with changed.open('a') as source:
            source.write('\nimport os\nextra = os.environ.get("UNREVIEWED_INPUT")\n')
    elif changed.name == 'access.json':
        grip = json.loads(changed.read_text())
        grip['per_hand'][1]['tail_mm'] = 1
        changed.write_text(json.dumps(grip))
    elif changed.name == 'seat.json':
        profile = json.loads(changed.read_text())
        profile['layer_height'] = '0.3'
        changed.write_text(json.dumps(profile))
    elif changed.name == 'brush.py':
        changed.write_text(changed.read_text().replace('ROOM = .25', 'ROOM = .35'))
    else:
        changed.write_bytes(changed.read_bytes() + b'\n')
    plan = verification.make_plan('sprig')
    focused = plan.evaluate({'viewer', 'gravity', 'beds'})
    assert len(focused['evidence']) == 3
    assert {row['status'] for row in focused['evidence']} == {'INCONCLUSIVE'}
    report = plan.evaluate()
    ids = {row['id'] for row in report['evidence']}
    assert ids == {check.id for check in plan.checks}
    assert 'hands' in ids
    assert {row['status'] for row in report['evidence']} == {'INCONCLUSIVE'}
    assert not any(row.get('observations') for row in report['evidence'])
    registration = reviewed(copied_sprig, 'sprig')
    for claim in ('print', 'product'):
        assert 'squirrel.release/hands: INCONCLUSIVE' in denials(*registration, report, claim=claim)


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
