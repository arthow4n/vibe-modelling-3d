"""A small synthetic replacement takes the real command and Pages paths."""
from dataclasses import replace
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

from product_verification import Check, Evidence, Plan, Status, assertion_check, cli
from product_verification.acceptance import assess, assess_claims, denials, reviewed

ROOT = Path(__file__).resolve().parents[1]
NAME = 'new-rails'
TARGET = (('rest', 'balance'),)
ARGS = ['--variant', NAME, '--accept', 'print']
BOTH = [*ARGS[:-1], 'both']


@pytest.fixture
def family(tmp_path):
    """The record stays put when the implementation and folder both change."""
    root = tmp_path / 'model/original'
    (root / 'notes').mkdir(parents=True)
    (tmp_path / 'model/replacement/notes').mkdir(parents=True)
    (tmp_path / 'product_verification').mkdir()
    for path in ('product_verification/__init__.py', 'product_verification/acceptance.py'):
        (tmp_path / path).write_bytes((ROOT / path).read_bytes())
    for name in ('pyproject.toml', 'uv.lock', 'model/replacement/rails.py',
                 'model/replacement/kit.step', 'model/original/README.md', 'model/replacement/README.md'):
        (tmp_path / name).write_text('Synthetic fixture')
    inventory = dict(
        user_requirements=[dict(id='rest', text='Support the load', source=dict(
            reference='README.md', statement='Keep the load level'), acceptance_criteria=[])],
        digital=[['rest', 'balance', 'statics', 'Centre load balances between supports']],
        physical=[['rest', 'feel', 'Printed sample stays steady']],
        candidates=[dict(variant=NAME, model='replacement',
                         inputs=['model/replacement/rails.py', 'model/replacement/kit.step'])])
    (root / 'notes/verification_sources.json').write_text(json.dumps(inventory))
    (root / 'verification.py').write_text('''
from dataclasses import replace
from pathlib import Path
from product_verification import cli, assertion_check
from product_verification.acceptance import reviewed

def make_plan(variant):
    plan, _, _ = reviewed(Path(__file__).parent, variant)
    def rails():
        left, right = -10, 20
        assert left < 0 < right
    check = assertion_check("rails", (("rest","balance"),), rails, "verification.py", plan.scope)
    return replace(plan, checks=(check,))

if __name__ == "__main__":
    raise SystemExit(cli(make_plan, ("new-rails",)))
''')
    return root


def factory(root):
    return runpy.run_path(str(root / 'verification.py'))['make_plan']


def approve(root, plan, claim='print'):
    return assess(root, plan, variant=NAME, claim=claim)[1]


def test_replacement_and_alternate_calculation_no_old_joint_or_physical_prerequisite(family):
    plan = factory(family)(NAME)
    assert approve(family, plan) == []
    assert approve(family, plan, 'product') == ['rest/feel: missing evidence provider']

    def reactions():
        left, right = -10, 20
        load = 3
        a = load*right/(right-left)
        b = load-a
        assert min(a, b) > 0 and a*left + b*right == 0

    other = assertion_check('moment', TARGET, reactions, 'fixture', plan.scope)
    balance, physical = plan.questions
    alternate = replace(balance, mode='analytical', rationale='Solve for reactions instead of span')
    assert approve(family, replace(plan, checks=(other,), questions=(alternate, physical))) == []
    feel = Evidence('trial', (('rest', 'feel'),), Status.PASS, 'Synthetic result', 'fixture', plan.scope)
    assert approve(family, replace(plan, retained=(feel,)), 'product') == []
    assert approve(family, replace(plan, retained=(replace(feel, status=Status.FAIL),))) == ['rest/feel: FAIL']


def test_mutations_cannot_approve(family):
    plan = factory(family)(NAME)
    question, feel = plan.questions
    with pytest.raises(ValueError, match='user instruction'):
        approve(family, Plan(NAME, (), plan.scope))
    with pytest.raises(ValueError, match='user instruction'):
        approve(family, replace(plan, requirements=(replace(plan.requirements[0], text='Anything'),)))
    with pytest.raises(ValueError, match='cannot exclude user intent'):
        approve(family, replace(plan, non_applicable={'rest': 'different mechanism'}))
    with pytest.raises(ValueError, match='Wrong variant'):
        approve(family, replace(plan, variant='other'))
    with pytest.raises(ValueError, match='Wrong variant'):
        approve(family, replace(plan, scope={**plan.scope, 'inputs': 'old'}))
    with pytest.raises(ValueError, match='Unregistered'):
        reviewed(family, 'another-name')
    extra = replace(plan.requirements[0], id='extra')
    incomplete = replace(plan, requirements=plan.requirements + (extra,),
                         questions=plan.questions + (replace(feel, requirement_id='extra'),))
    assert approve(family, incomplete) == ['extra: unrecorded user requirement']
    for change in (dict(criterion='Centred disc only'), dict(mode='physical')):
        reasons = approve(family, replace(plan, questions=(replace(question, **change), feel)))
        assert 'rest/balance: changed criterion or mode' in reasons
    assert 'rest/balance: missing obligation' in approve(family, replace(plan, questions=(feel,), checks=()))
    assert 'rest/balance: missing evidence provider' in approve(family, replace(plan, checks=()))
    empty = Check('nothing', TARGET, lambda: ())
    assert approve(family, replace(plan, checks=(empty,))) == ['rest/balance: UNKNOWN']
    focused = plan.evaluate(['rails'])
    with pytest.raises(ValueError, match='Focused'):
        denials(*reviewed(family, NAME), focused, claim='print')


@pytest.mark.parametrize('error', ['old', 'partial', 'contradiction', 'inconclusive', 'unknown'])
def test_bad_companion_cannot_hide_behind_good_evidence(family, error):
    plan = factory(family)(NAME)
    scope = {'variant': NAME} if error == 'partial' else dict(plan.scope)
    if error == 'old':
        scope['inputs'] = 'outdated'
    status = dict(contradiction=Status.FAIL, inconclusive=Status.INCONCLUSIVE,
                  unknown=Status.UNKNOWN).get(error, Status.PASS)
    other = Evidence('other', TARGET, status, 'Second opinion', 'fixture', scope)
    assert approve(family, replace(plan, retained=(other,)))[0].startswith('rest/balance:')


@pytest.mark.parametrize('mutation', ['duplicate', 'orphan', 'unlinked', 'missing-fixture', 'no-entry'])
def test_inventory_is_independent_of_candidate(family, mutation):
    path = family / 'notes/verification_sources.json'
    data = json.loads(path.read_text())
    if mutation == 'duplicate':
        data['user_requirements'] *= 2
    if mutation == 'orphan':
        data['digital'][0][0] = 'mistyped'
    if mutation == 'unlinked':
        data['digital'] = []
    if mutation == 'missing-fixture':
        data['fixtures'] = {'rest/balance': dict(source='missing.py', cases=[dict(y=0)])}
    if mutation == 'no-entry':
        (family / 'verification.py').rename(family / 'other.py')
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match='unique|obligation|input|fixture'):
        reviewed(family, NAME)


def test_acceptance_cli_refuses_focus_and_preserves_run_status(family, capsys):
    make = factory(family)
    for extra in (['--check', 'rails'], ['--help']):
        assert cli(make, (NAME,), argv=ARGS + extra) == 1
        result = json.loads(capsys.readouterr().out)
        assert result['exit_reason'] == 'argument_error' and result['acceptance']['decision'] == 'DENY'
    assert cli(make, (NAME,), argv=ARGS) == 0
    result = json.loads(capsys.readouterr().out)
    assert result['exit_reason'] == 'unresolved_evidence'  # unreported physical trial
    assert result['acceptance'] == dict(claim='print', decision='PASS', reasons=[])


@pytest.mark.parametrize(('physical', 'codes'), [
    (None, (0, 1)), (Status.UNKNOWN, (0, 1)), (Status.PASS, (0, 0)),
    (Status.INCONCLUSIVE, (1, 1)), (Status.FAIL, (1, 1)),
])
def test_two_decisions_share_one_full_evaluation(family, monkeypatch, capsys, physical, codes):
    make = factory(family)
    evaluate = Plan.evaluate
    calls = []

    def observe(plan, selected=None):
        calls.append((plan.variant, selected))
        if physical is not None:
            trial = Evidence('trial', (('rest', 'feel'),), physical, 'Trial status', 'fixture', plan.scope)
            plan = replace(plan, retained=(trial,))
        return evaluate(plan, selected)

    monkeypatch.setattr(Plan, 'evaluate', observe)
    assert cli(make, (NAME,), argv=BOTH) == max(codes)
    pair = json.loads(capsys.readouterr().out)
    assert calls == [(NAME, None)]
    assert set(pair) == {'print', 'product'}
    for claim, code in zip(('print', 'product'), codes, strict=True):
        assert cli(make, (NAME,), argv=[*ARGS[:-1], claim]) == code
        assert pair[claim] == json.loads(capsys.readouterr().out)
        assert pair[claim]['acceptance']['decision'] == ('DENY' if code else 'PASS')
    assert calls == [(NAME, None)] * 3


@pytest.mark.parametrize('extra', [['--check', 'rails'], ['--help'], ['--accept', 'print']])
def test_paired_request_cannot_be_narrowed(family, capsys, extra):
    assert cli(factory(family), (NAME,), argv=BOTH + extra) == 1
    pair = json.loads(capsys.readouterr().out)
    for claim in ('print', 'product'):
        assert pair[claim]['exit_reason'] == 'argument_error'
        assert pair[claim]['acceptance']['decision'] == 'DENY'


@pytest.mark.parametrize('claims', [(), ('print', 'print'), ('print', 'unregistered')])
def test_invalid_claims_stop_before_measurement(family, monkeypatch, claims):
    plan = factory(family)(NAME)
    monkeypatch.setattr(Plan, 'evaluate', lambda self: pytest.fail('Ran a check for invalid claims'))
    with pytest.raises(ValueError, match='claim'):
        assess_claims(family, plan, variant=NAME, claims=claims)


@pytest.mark.parametrize(('defect', 'outcome'), [
    ('registration', 'execution_error'), ('changed-step', 'execution_error'),
    ('changed-criterion', 'execution_error'), ('wrong-scope', 'execution_error'),
    ('interrupted', 'interrupted'), ('nan', 'report_error'),
])
def test_no_partial_success_on_paired_error(family, capsys, monkeypatch, defect, outcome):
    evaluate = Plan.evaluate
    path = family / 'notes/verification_sources.json'

    def broken(plan, selected=None):
        result = evaluate(plan, selected)
        if defect == 'changed-step':
            (family.parent / 'replacement/kit.step').write_text('different print')
        elif defect == 'changed-criterion':
            current = json.loads(path.read_text())
            current['digital'][0][3] = 'There are two supports'
            path.write_text(json.dumps(current))
        elif defect == 'wrong-scope':
            result['scope'] = {**result['scope'], 'inputs': 'stale'}
        elif defect == 'interrupted':
            raise KeyboardInterrupt
        elif defect == 'nan':
            result['measurement'] = float('nan')
        return result

    if defect == 'registration':
        path.write_text(json.dumps({**json.loads(path.read_text()), 'candidates': []}))
    monkeypatch.setattr(Plan, 'evaluate', broken)
    assert cli(factory(family), (NAME,), argv=BOTH) == 1
    pair = json.loads(capsys.readouterr().out)
    for claim in ('print', 'product'):
        receipt = pair[claim]
        assert receipt['exit_reason'] == outcome and receipt['report'] is None
        assert receipt['acceptance'] == dict(claim=claim, decision='DENY',
                                              reasons=[receipt['error']['message']])


@pytest.mark.parametrize(('defect', 'reason', 'outcome'), [
    ('return replace(plan, requirements=(), questions=())', 'user instruction', 'execution_error'),
    ('return replace(plan, non_applicable={"rest": "new mechanism"})', 'cannot exclude', 'execution_error'),
    ('return plan', 'missing evidence provider', 'unresolved_evidence'),
    ('return False', 'callback returned bool', 'execution_error'),
    ('assert False', 'rest/balance: FAIL', 'criterion_failed'),
])
def test_real_command_denies_dropped_or_broken_checks(family, defect, reason, outcome):
    entry = family / 'verification.py'
    old = ('return replace(plan, checks=(check,))' if defect.startswith(('return replace', 'return plan'))
           else 'assert left < 0 < right')
    entry.write_text(entry.read_text().replace(old, defect))
    run = subprocess.run([sys.executable, entry, *ARGS], cwd=family.parents[1],
                         text=True, capture_output=True)
    result = json.loads(run.stdout)
    assert run.returncode == 1 and result['acceptance']['decision'] == 'DENY'
    assert result['exit_reason'] == outcome, run.stderr
    assert reason in ' '.join(result['acceptance']['reasons'])
    paired = subprocess.run([sys.executable, entry, *BOTH], cwd=family.parents[1],
                            text=True, capture_output=True)
    pair = json.loads(paired.stdout)
    assert paired.returncode == 1 and pair['print'] == result
    assert pair['product']['acceptance']['decision'] == 'DENY'
    assert reason in ' '.join(pair['product']['acceptance']['reasons'])


def test_inputs_must_stay_current_throughout_evaluation(family):
    plan = factory(family)(NAME)

    def changes_file():
        (family.parent / 'replacement/kit.step').write_text('different print')

    check = assertion_check('moving-target', TARGET, changes_file, 'fixture', plan.scope)
    with pytest.raises(ValueError, match='changed during'):
        approve(family, replace(plan, checks=(check,)))


def test_print_claim_checks_staged_evidence_and_offered_files(family):
    repo = family.parents[1]
    run = lambda *args: subprocess.run(args, cwd=repo, capture_output=True, text=True, check=True)
    run('git', 'init', '-q')
    (repo / 'docs/reviews').mkdir(parents=True)
    (repo / 'docs/images').mkdir()
    for name in ('index.html', 'filter.js', 'workshop.svg'):
        (repo / 'docs' / name).write_bytes((ROOT / 'docs' / name).read_bytes())
    (repo / 'docs/images/fixture.png').write_text('test')
    (repo / 'docs/reviews/fixture.html').write_text('<title>Support</title><h1>Support</h1>')
    catalog = """# Workshop

## On the bench

### Open 3D reviews from a link

| [Support](https://arthow4n.github.io/vibe-modelling-3d/reviews/fixture.html) | Test | See the rails | [View](docs/images/fixture.png) |

## Models

### Prototypes

| [Old](model/original/README.md) | No sample | Archive | Previous method | [Files](model/original/README.md) |
| [New](model/replacement/README.md)<br>**Print-ready · new-rails**<br>Try the rails.<br>[STEP](model/replacement/kit.step) · [Evidence](model/replacement/notes/acceptance.json) |

### How to interpret the records
"""
    index = repo / 'README.md'
    index.write_text(catalog)
    receipt = repo / 'model/replacement/notes/acceptance.json'

    def build(*args):
        return subprocess.run(['node', ROOT / 'docs/build-index.mjs', *args], cwd=repo,
                              capture_output=True, text=True)

    def rejected(message):
        run('git', 'add', '.')
        result = build('--check')
        assert result.returncode != 0 and message in result.stderr, result.stderr

    rejected('acceptance.json')
    # A real, successful exploration cannot be relabelled as evidence for
    # a renamed replacement. No variant or affirmative claim is inferred.
    exploration = run(sys.executable, ROOT / 'evaluate_model.py',
                      ROOT / 'examples/experiments/level.py', '--summary').stdout
    assert json.loads(exploration)['experiment']['choice']
    receipt.write_text(exploration)
    rejected('schema_version')
    passed = run(sys.executable, family / 'verification.py', *ARGS).stdout
    assert json.loads(passed)['acceptance'] == dict(claim='print', decision='PASS', reasons=[])
    paired = subprocess.run([sys.executable, family / 'verification.py', *BOTH], cwd=repo,
                            text=True, capture_output=True)
    pair = json.loads(paired.stdout)
    assert paired.returncode == 1 and pair['print'] == json.loads(passed)
    assert pair['product']['acceptance']['decision'] == 'DENY'
    receipt.write_text(paired.stdout)
    rejected('schema_version')
    receipt.write_text(json.dumps(pair['print']))
    run('git', 'add', '.')
    assert build('--check').returncode == 0
    assert build().returncode == 0
    assert 'Print-ready · new-rails' in (repo / 'docs/index.html').read_text()
    index.write_text(catalog.replace('Try the rails.', 'Print the complete kit.'))
    run('git', 'add', '.')
    assert build('--check').returncode == 0
    index.write_text(catalog.replace('Try the rails.', 'Product verified'))
    rejected('requires physical evidence')
    index.write_text(catalog.replace('Print-ready · new-rails', 'Product verified · new-rails'))
    rejected('missing full product acceptance')
    index.write_text(catalog)
    for defect in ('missing', 'conflict', 'focused', 'wrong', 'failed', 'stale', 'edited', 'weakened',
                   'unlinked-trial', 'inconsistent-outcome'):
        data = json.loads(passed)
        report = data['report']
        if defect == 'missing':
            report['evidence'].clear()
        if defect == 'conflict':
            report['evidence'].append(dict(report['evidence'][0], id='contrary', status='FAIL'))
        if defect == 'focused':
            report['focused'] = True
        if defect == 'wrong':
            data['variant'] = 'other'
        if defect == 'failed':
            report['requirements'][0]['questions'][0]['status'] = 'FAIL'
        if defect == 'stale':
            report['evidence'][0]['scope']['inputs'] = 'old'
        if defect == 'edited':
            report['requirements'][0]['non_applicable'] = 'different mechanism'
        if defect == 'weakened':
            report['requirements'][0]['questions'][0]['criterion'] = 'The rails exist'
        if defect == 'unlinked-trial':
            report['requirements'][0]['questions'][1]['evidence'] = ['missing-trial']
        if defect == 'inconsistent-outcome':
            data['exit_reason'] = 'verification_complete'
        receipt.write_text(json.dumps(data))
        rejected('ValueError')
    receipt.write_text(passed)
    index.write_text(catalog.replace('kit.step', 'other.step'))
    (repo / 'model/replacement/other.step').write_text('other')
    rejected('checked STEP')
    index.write_text(catalog)
    (repo / 'model/replacement/kit.step').write_text('changed')
    rejected('stale verification inputs')
    assert build().returncode != 0
    index.write_text(catalog.replace('Print-ready · new-rails', 'Ready to print'))
    rejected('Unverified print recommendation')
    index.write_text(catalog.replace('Print-ready · new-rails', 'Print-ready · different-name'))
    rejected('Unregistered print candidate')
    trial = catalog.replace('Print-ready · new-rails', 'Trial only')
    index.write_text(trial.replace('Try the rails.', 'Print the full case now.'))
    rejected('Unverified print recommendation')
    index.write_text(trial.replace('## On the bench', '## On the bench\n\nReady to print'))
    rejected('checked print recommendation')
    index.write_text(trial)
    record = repo / 'model/replacement/README.md'
    record.write_text('# New rails\n\nPrint-ready')
    rejected('Unverified print recommendation')
    record.write_text('# New rails\n\nDo not print the full case. Try one rail only.')
    for status in ('Rejected in review', 'Trial only · Check one rail', 'Study only'):
        index.write_text(catalog.replace('Print-ready · new-rails', status))
        run('git', 'add', '.')
        assert build('--check').returncode == 0
