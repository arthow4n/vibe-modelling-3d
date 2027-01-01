"""One decision for a fresh plan and for the exact report staged for Pages.

Only the live command runs product code. Publication uses the standard library
and the Git index, including in the sparse Pages checkout.
"""
from collections import defaultdict
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from product_verification import (Plan, Question, protect_recorded_intent,
                                  recorded_requirements, report_outcome)


def _git(repo, *args):
    return subprocess.check_output(['git', *args], cwd=repo, text=True)


def _read(repo, path, staged):
    return json.loads(_git(repo, 'show', ':' + path) if staged else (repo / path).read_text())


def reviewed(root: Path, variant: str, *, staged=False):
    """Build the expected plan independently of the candidate's providers."""
    repo = root.parents[1]
    owner = root.relative_to(repo).as_posix()
    path = owner + '/notes/verification_sources.json'
    record = _read(repo, path, staged)
    candidates = record.get('candidates', [])
    names = [c['variant'] for c in candidates]
    if variant not in names or len(set(names)) != len(names):
        raise ValueError(f'Unregistered or duplicate candidate {variant!r} in {path}')
    candidate = candidates[names.index(variant)]
    requirements = recorded_requirements(record)
    digital = tuple(Question(key, parent, text, mode) for parent, key, mode, text in record['digital'])
    physical = tuple(Question(key, parent, text, 'physical') for parent, key, text in record['physical'])
    if (not requirements or {r.id for r in requirements} != {q.requirement_id for q in digital}
            or any(q.mode == 'physical' for q in digital)):
        raise ValueError('Every recorded requirement needs a digital obligation')
    fixtures = record.get('fixtures', {})
    targets = {f'{q.requirement_id}/{q.id}' for q in digital}
    for key, fixture in fixtures.items():
        if key not in targets or not fixture['cases']:
            raise ValueError(f'Missing or unlinked fixture for {key}')

    # Bind both sides of the comparison, including the verifier and the files
    # offered to print. Git computes the same blob IDs on disk and in the index.
    files = [path, owner + '/verification.py', 'product_verification/__init__.py',
             'product_verification/acceptance.py', 'uv.lock', 'pyproject.toml',
             *candidate['inputs'], *(fixture['source'] for fixture in fixtures.values())]
    folder = 'model/' + candidate['model'] + '/'
    if not any(f.startswith(folder) and f.endswith('.py') for f in candidate['inputs']):
        raise ValueError(f'Missing candidate source in {folder}')
    if any(Path(f).is_absolute() or '..' in Path(f).parts for f in files):
        raise ValueError('Verification inputs must be repository paths')
    if staged:
        hashes = _git(repo, 'rev-parse', *(':' + f for f in files))
    else:
        for f in files:
            if not (repo / f).is_file():
                raise ValueError(f'Missing verification input or fixture {f}')
        hashes = _git(repo, 'hash-object', '--', *files)
    scope = dict(variant=variant, model=candidate['model'], owner=root.name,
                 inputs=sha256(hashes.encode()).hexdigest())
    plan = Plan(variant, requirements, scope, questions=digital + physical)
    plan.validate()
    return plan, candidate, fixtures


def _unique(items):
    result = {x['id']: x for x in items}
    if len(result) != len(items):
        raise ValueError('Duplicate IDs in verification report')
    return result


def denials(expected, candidate, fixtures, report, *, claim):
    """Read the actual answers. Never take a PASS label or process exit as proof."""
    if claim not in ('print', 'product'):
        raise ValueError('Unknown acceptance claim')
    if report['variant'] != expected.variant or report['scope'] != expected.scope:
        raise ValueError('Wrong variant or stale verification inputs')
    if report['focused'] is not False:
        raise ValueError('Focused diagnostics cannot support acceptance')
    reasons = []
    if candidate.get('declined'):
        reasons.append(candidate['declined'])
    if not any(f.endswith('.step') and f.startswith('model/' + candidate['model'] + '/')
               for f in candidate['inputs']):
        reasons.append('No matching STEP in the reviewed inputs')
    if claim == 'product' and not any(q.mode == 'physical' for q in expected.questions):
        reasons.append('No physical qualification defined')
    rows = _unique(report['requirements'])
    answers = defaultdict(list)
    for e in _unique(report['evidence']).values():
        if not e['id'] or not e['targets']:
            raise ValueError('Unlinked evidence')
        for target in e['targets']:
            answers[tuple(target)].append(e)
    reviewed_ids = {r.id for r in expected.requirements}
    for r in expected.requirements:
        row = rows.get(r.id)
        if (not row or row['kind'] != 'user' or row['non_applicable'] is not None
                or row['text'] != r.text or row['provenance'] != asdict(r.source)
                or tuple(row['acceptance_criteria']) != r.acceptance_criteria):
            raise ValueError(f'{r.id}: missing or changed user requirement')
    required = {(q.requirement_id, q.id): q for q in expected.questions}
    for rid, row in rows.items():
        if row['kind'] == 'user' and rid not in reviewed_ids:
            reasons.append(f'{rid}: unrecorded user requirement')
        excluded = row['non_applicable'] and row['kind'] == 'derived'
        if not row['questions'] and not excluded:
            reasons.append(f'{rid}: no obligations')
        for qid, q in _unique(row['questions']).items():
            related = answers.pop((rid, qid), [])
            if excluded:
                continue
            key = f'{rid}/{qid}'
            want = required.pop((rid, qid), None)
            if want and (want.criterion != q['criterion']
                         or (want.mode == 'physical') != (q['mode'] == 'physical')):
                reasons.append(f'{key}: changed criterion or mode')
            if (q['out_of_scope'] or sorted(q['evidence']) != sorted(e['id'] for e in related)
                    or q['coverage'] != ('evidence' if related else 'uncovered')
                    or any(e['scope'] != expected.scope or not e['summary'] or not e['reference']
                           for e in related)):
                reasons.append(f'{key}: stale or inconsistent evidence links')
                continue
            # Unknown physical use need not block the first print. A known
            # failure in this candidate still matters.
            if (claim == 'print' and q['mode'] == 'physical' and q['status'] == 'UNKNOWN'
                    and all(e['status'] == 'UNKNOWN' and not e.get('observations') for e in related)):
                continue
            if (not related or q['status'] != 'PASS'
                    or any(e['status'] != 'PASS'
                           or any(o['status'] != 'PASS' for o in e.get('observations', ()))
                           for e in related)):
                detail = q['status'] if q['status'] != 'PASS' else 'stale, contradictory or incomplete evidence'
                if not related and not q['strategies']:
                    detail = 'missing evidence provider'
                reasons.append(f'{key}: {detail}')
            if key in fixtures:
                observed = [o['fixture'] for e in related for o in e.get('observations', ())]
                for case in fixtures[key]['cases']:
                    if case not in observed:
                        reasons.append(f'{key}: missing measured fixture {case}')
    reasons.extend(f'{r}/{q}: missing obligation' for r, q in required)
    if answers:
        reasons.append(f'Undeclared evidence targets {list(answers)}')
    return reasons


def assess_claims(root, plan, *, variant, claims):
    """Run the full plan once. Each claim gets its own decision on that observation."""
    claims = tuple(claims)
    requested = set(claims)
    if not requested or requested - {'print', 'product'} or len(requested) != len(claims):
        raise ValueError('Choose at least one valid acceptance claim and request each only once')
    protect_recorded_intent(root, plan.requirements)
    expected, candidate, fixtures = reviewed(root, variant)
    if plan.variant != variant or plan.scope != expected.scope:
        raise ValueError('Wrong variant or stale plan')
    report = plan.evaluate()
    if reviewed(root, variant)[0].scope != expected.scope:
        raise ValueError('Verification inputs changed during the run')
    return report, {claim: denials(expected, candidate, fixtures, report, claim=claim)
                    for claim in claims}


def assess(root, plan, *, variant, claim):
    report, reasons = assess_claims(root, plan, variant=variant, claims=(claim,))
    return report, reasons[claim]


def check_publication(owner, model, variant, claim):
    repo = Path.cwd()
    path = f'model/{model}/notes/acceptance.json'
    saved = _read(repo, path, True)
    if (saved['schema_version'] != 1 or saved['variant'] != variant or variant not in saved['available_variants']
            or saved['selected_checks'] is not None or saved['error'] is not None
            or saved['exit_reason'] not in ('verification_complete', 'unresolved_evidence')
            or saved['exit_reason'] != report_outcome(saved['report'])
            or saved['acceptance'] != dict(claim=claim, decision='PASS', reasons=[])):
        raise ValueError(f'{model}: missing full {claim} acceptance for {variant}')
    report = saved['report']
    if report['scope']['owner'] != owner or report['scope']['model'] != model:
        raise ValueError('Wrong product for the staged acceptance')
    expected = reviewed(repo / 'model' / owner, variant, staged=True)
    reasons = denials(*expected, report, claim=claim)
    if reasons:
        raise ValueError(', '.join(reasons))


if __name__ == '__main__':
    check_publication(*sys.argv[1:])
