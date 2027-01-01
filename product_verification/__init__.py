"""Small declared-intent reports above existing engineering operations.

Ordinary reports remain diagnostic. Explicit promotion uses acceptance.py.
"""
from dataclasses import asdict, dataclass
from contextlib import redirect_stdout
from enum import StrEnum
import argparse
import json
from pathlib import Path
import sys
import traceback
from typing import Callable, Iterable


class Status(StrEnum):
    PASS = 'PASS'
    FAIL = 'FAIL'
    UNKNOWN = 'UNKNOWN'
    INCONCLUSIVE = 'INCONCLUSIVE'


@dataclass(frozen=True)
class UserSource:
    reference: str
    statement: str  # explicit instruction/acceptance, not an agent's rationale

    def __post_init__(self):
        if not self.reference or not self.statement:
            raise ValueError('User provenance needs a reference and established instruction')


@dataclass(frozen=True)
class Question:
    """Challengeable engineering obligation supporting one declared requirement."""
    id: str
    requirement_id: str
    criterion: str
    mode: str
    rationale: str = ''

    def __post_init__(self):
        if not isinstance(self.mode, str) or not self.mode.strip():
            raise ValueError('Question needs an explicit nonempty evidence category')


@dataclass(frozen=True)
class UserRequirement:
    """Protected externally established intent, independent of how it is verified."""
    id: str
    text: str
    source: UserSource
    acceptance_criteria: tuple[str, ...] = ()

    def __post_init__(self):
        if not isinstance(self.source, UserSource):
            raise TypeError('UserRequirement needs explicit UserSource; decisions are not provenance')
        if (not isinstance(self.acceptance_criteria, tuple) or
                any(not isinstance(c, str) or not c.strip() for c in self.acceptance_criteria)):
            raise ValueError('User acceptance criteria must be explicit nonempty strings')


@dataclass(frozen=True)
class DerivedRequirement:
    """Engineering consequence that may retire with its originating architecture."""
    id: str
    text: str
    parents: tuple[str, ...]
    rationale: str


@dataclass(frozen=True)
class DesignDecision:
    id: str
    text: str
    reference: str


@dataclass(frozen=True)
class Hypothesis:
    id: str
    text: str
    reference: str


@dataclass(frozen=True)
class Directive:
    id: str
    text: str
    source: UserSource


@dataclass(frozen=True)
class Evidence:
    id: str
    targets: tuple[tuple[str, str], ...]  # (requirement ID, question ID)
    status: Status
    summary: str
    reference: str
    scope: dict[str, str]
    observations: tuple[dict, ...] = ()  # measured fixture and result, when required


@dataclass(frozen=True)
class Check:
    id: str
    targets: tuple[tuple[str, str], ...]
    run: Callable[[], Iterable[Evidence]]


class CalculationInconclusive(Exception):
    """An attempted calculation cannot answer its declared criterion."""


def assertion_check(id: str, targets: tuple[tuple[str, str], ...],
                    run: Callable[[], None | dict | list | tuple],
                    reference: str, scope: dict[str, str]) -> Check:
    """Adapt a consequential existing assertion group, without copying it.

    Invalid calculations must raise CalculationInconclusive. Assembly's existing
    require_passed dictionaries preserve failed versus inconclusive status.
    Legacy groups may also return collections of measurements. A predicate
    or a native answer needs an explicit adapter, not an ignored return.
    Unexpected programming exceptions are deliberately NOT swallowed.
    """
    def evaluate():
        try:
            if not __debug__:
                raise RuntimeError(f'{id}: assertions disabled')
            result = run()
            if result is not None and type(result) not in (dict, list, tuple):
                raise TypeError(f'{id}: assertion callback returned {type(result).__name__}. '
                                'Assert the criterion or return explicit Evidence from a Check')
            items = result if isinstance(result, (list, tuple)) else (result,)
            if any(isinstance(item, bool) or isinstance(item, dict)
                   and 'status' in item and item['status'] not in ('PASS', 'passed')
                   for item in items):
                raise TypeError(f'{id}: use a Check for returned verdicts')
            status, message = Status.PASS, 'Existing assertion group passed; see linked criteria/limits'
        except CalculationInconclusive as exc:
            status, message = Status.INCONCLUSIVE, str(exc)
        except AssertionError as exc:
            native = exc.args[0] if exc.args else None
            status = (Status.INCONCLUSIVE if isinstance(native, dict) and
                      native.get('status') == 'inconclusive' else Status.FAIL)
            # Native failed motion dictionaries can be enormous. Keep the native
            # operation status/intent/error, not a second sampled trace.
            message = (str({k: native[k] for k in ('status', 'requirement', 'first', 'second', 'configuration',
                            'overlap_mm3', 'gap_mm', 'parameter', 'units', 'first_failure', 'error') if k in native})
                       if isinstance(native, dict) else str(exc))
            if not message:
                message = f'{id}: assertion failed without a diagnostic message'
        return (Evidence(id, targets, status, message, reference, scope),)
    return Check(id, targets, evaluate)


def engineering_evidence(id, targets, answer, reference, scope):
    """Keep the useful measurement or failed pose without copying a motion trace."""
    statuses = {'passed': Status.PASS, 'failed': Status.FAIL, 'inconclusive': Status.INCONCLUSIVE}
    if answer.status not in statuses:
        raise ValueError(f'Unsupported engineering status: {answer.status}')
    parts = [answer.status]
    if hasattr(answer, 'results'):
        parts.append(f'{len(answer.samples)} sampled poses')
        # A failed pose can follow an inconclusive one. Show the reason for
        # the reported status, never an arbitrary pose from a successful path.
        if answer.status != 'passed':
            t, pair = next((t, p) for t, p in zip(answer.samples, answer.results)
                           if p.status == answer.status)
            parts.append(f'{answer.parameter} {t:g} {answer.units}')
            answer = pair
    if hasattr(answer, 'requirement'):
        parts.append(answer.requirement.intent)
        if answer.error:
            parts.append(answer.error)
        for field, unit in (('gap_mm', 'mm'), ('overlap_mm3', 'mm³')):
            value = getattr(answer, field)
            if value is not None:
                limits = ', '.join(f'{name} {limit:g}' for name in ('min', 'max')
                                   if (limit := getattr(answer.requirement, name+'_'+field)) is not None)
                parts.append(f'{field.split("_")[0]} {value:.6g} {unit} ({limits})')
    return Evidence(id, targets, statuses[answer.status], ' · '.join(parts), reference, scope)


def protect_user_requirements(previous, current, *, changes=None):
    """Review-time comparison: user IDs, meaning, provenance and criteria are protected.

    Explicit later user instructions authorize supersession/removal. Text is the
    protected meaning; engineering questions are outside this audit. This is an
    audit helper, not security against editing Python.
    """
    changes = changes or {}
    previous, current = tuple(previous), tuple(current)
    if any(len({r.id for r in rows}) != len(rows) for rows in (previous, current)):
        raise ValueError('Duplicate requirement IDs in intent comparison')
    now = {r.id: r for r in current}
    for old in previous:
        if not isinstance(old, UserRequirement):
            continue
        new = now.get(old.id)
        if (not isinstance(new, UserRequirement) or
                new.source != old.source or new.text != old.text or
                new.acceptance_criteria != old.acceptance_criteria):
            if not isinstance(changes.get(old.id), UserSource):
                raise ValueError(f'{old.id}: user instruction required to change/remove/reclassify intent')


@dataclass(frozen=True)
class Plan:
    variant: str
    requirements: tuple[UserRequirement | DerivedRequirement, ...]
    scope: dict[str, str]
    checks: tuple[Check, ...] = ()
    retained: tuple[Evidence, ...] = ()
    non_applicable: dict[str, str] | None = None
    decisions: tuple[DesignDecision, ...] = ()
    hypotheses: tuple[Hypothesis, ...] = ()
    directives: tuple[Directive, ...] = ()
    questions: tuple[Question, ...] = ()

    def validate(self):
        if not self.variant or not self.scope:
            raise ValueError('Candidate needs an explicit variant and scope')
        for group,kind in ((self.decisions,DesignDecision),(self.hypotheses,Hypothesis),(self.directives,Directive)):
            if any(type(x) is not kind for x in group):
                raise TypeError(f'Expected distinct {kind.__name__} records')
        if any(not isinstance(d.source,UserSource) for d in self.directives):
            raise TypeError('Directive needs explicit user provenance')
        records = (*self.requirements, *self.decisions, *self.hypotheses, *self.directives)
        ids = [r.id for r in records]
        if any(not r.id or not r.text for r in records):
            raise ValueError('Record IDs and wording must be nonempty')
        if len(set(ids)) != len(ids):
            raise ValueError('IDs must be unique; a decision cannot also be a requirement')
        reqs = {r.id: r for r in self.requirements}
        for r in self.requirements:
            if type(r) not in (UserRequirement, DerivedRequirement):
                raise TypeError('Requirements must carry user or derived provenance')
            if isinstance(r, DerivedRequirement):
                if not r.parents or r.id in r.parents or not r.rationale or any(p not in {*ids, *(e.id for e in self.retained)} for p in r.parents):
                    raise ValueError(f'{r.id}: derivation needs declared parents and rationale')
                if any(isinstance(x, (DesignDecision, Hypothesis, Directive)) and x.id in r.parents for x in records):
                    raise ValueError('A decision, hypothesis or directive is not a requirement/evidence parent')
        targets = [(q.requirement_id, q.id) for q in self.questions]
        if len(set(targets)) != len(targets):
            raise ValueError('Question IDs must be unique within their parent requirement')
        for q in self.questions:
            if not q.id or not q.criterion or q.requirement_id not in reqs:
                raise ValueError('Question needs a nonempty ID, criterion and declared parent requirement')
        visiting, checked = set(), set()
        def visit(rid):
            if rid in visiting:
                raise ValueError(f'{rid}: circular requirement derivation')
            if rid in checked:
                return
            visiting.add(rid)
            requirement=reqs[rid]
            if isinstance(requirement,DerivedRequirement):
                for parent in requirement.parents:
                    if parent in reqs:
                        visit(parent)
            visiting.remove(rid)
            checked.add(rid)
        for rid in reqs:
            visit(rid)
        for rid, reason in (self.non_applicable or {}).items():
            if rid not in reqs or not reason:
                raise ValueError('Non-applicability needs a declared requirement and a reason')
            if isinstance(reqs[rid], UserRequirement):
                raise ValueError(f'{rid}: variant non-applicability cannot exclude user intent; explicit user supersession required')
        check_ids = [c.id for c in self.checks]
        if any(not id for id in check_ids) or len(set(check_ids)) != len(check_ids):
            raise ValueError('Duplicate check IDs')
        for item in (*self.checks, *self.retained):
            self.validate_targets(item.targets)
        for e in self.retained:
            self.validate_evidence(e)

    def validate_targets(self, targets):
        known = {(q.requirement_id, q.id) for q in self.questions}
        if not targets or any(t not in known for t in targets):
            raise ValueError(f'Undeclared/empty evidence targets: {targets}')

    def validate_evidence(self, e):
        if not e.id or not isinstance(e.status, Status) or not e.summary or not e.reference or not e.scope:
            raise ValueError('Evidence needs typed status, summary, reference and explicit scope')
        self.validate_targets(e.targets)

    def evaluate(self, selected=None):
        self.validate()
        if selected is not None and set(selected) - {c.id for c in self.checks}:
            raise ValueError('Unknown focused check ID')
        evidence = list(self.retained)
        for c in self.checks:
            if selected is not None and c.id not in selected:
                continue
            produced = c.run()
            for e in produced:
                self.validate_evidence(e)
                if any(t not in c.targets for t in e.targets):
                    raise ValueError(f'{c.id}: returned undeclared targets')
                evidence.append(e)
        if len({e.id for e in evidence}) != len(evidence):
            raise ValueError('Duplicate evidence IDs')
        rows = []
        for r in self.requirements:
            reason = (self.non_applicable or {}).get(r.id)
            questions = []
            for q in self.questions:
                if q.requirement_id != r.id:
                    continue
                target = (r.id, q.id)
                related = [e for e in evidence if target in e.targets]
                applicable = [e for e in related if all(k in self.scope and self.scope[k] == v for k, v in e.scope.items())]
                statuses = {e.status for e in applicable}
                # Each question is one obligation; multiple evidence sources
                # coexist. Contradiction/failure cannot be overwritten by PASS.
                status = next((s for s in (Status.FAIL, Status.INCONCLUSIVE, Status.UNKNOWN, Status.PASS)
                               if s in statuses), Status.UNKNOWN)
                questions.append(dict(id=q.id, criterion=q.criterion, mode=q.mode, rationale=q.rationale,
                    status=None if reason else status.value,
                    coverage=('non_applicable' if reason else 'evidence' if applicable else 'uncovered'),
                    strategies=[c.id for c in self.checks if target in c.targets],
                    evidence=[e.id for e in applicable],
                    out_of_scope=[e.id for e in related if e not in applicable]))
            rows.append(dict(id=r.id, text=r.text,
                kind='user' if isinstance(r, UserRequirement) else 'derived',
                provenance=asdict(r.source) if isinstance(r, UserRequirement) else
                    dict(parents=r.parents, rationale=r.rationale),
                non_applicable=reason, questions=questions,
                acceptance_criteria=r.acceptance_criteria if isinstance(r, UserRequirement) else (),
                coverage=('non_applicable' if reason else 'evidence' if questions and
                          all(q['coverage'] == 'evidence' for q in questions) else 'uncovered')))
        return dict(variant=self.variant, scope=self.scope, focused=selected is not None,
                    directives=[asdict(x) for x in self.directives],
                    decisions=[asdict(x) for x in self.decisions],
                    requirements=rows, evidence=[{k: v for k, v in asdict(e).items()
                        if k != 'observations' or v} for e in evidence],
                    hypotheses=[asdict(x) for x in self.hypotheses])


def human_report(report):
    lines = [f"Verification: {report['variant']}" + (' (focused; omitted checks remain uncovered)' if report['focused'] else '')]
    for key, title in (('directives', 'PROJECT DIRECTIVES / STATE'), ('decisions', 'CURRENT DESIGN DECISIONS')):
        if report[key]:
            lines.append(title)
            lines.extend(f"  INFO {x['id']}: {x['text']}" for x in report[key])
    for kind, title in (('user', 'USER REQUIREMENTS'), ('derived', 'DERIVED REQUIREMENTS')):
        lines.append(title)
        for r in report['requirements']:
            if r['kind'] != kind:
                continue
            origin = (r['provenance']['reference'] if kind == 'user' else
                      ', '.join(r['provenance']['parents']))
            lines.append(f"  {r['id']}: {r['text']} ({'source' if kind == 'user' else 'derived from'}: {origin})")
            if r['non_applicable']:
                lines.append(f"  N/A {r['id']}: {r['non_applicable']}")
            else:
                if not r['questions']:
                    lines.append(f"  UNKNOWN {r['id']} [uncovered]: no engineering obligations declared")
                for q in r['questions']:
                    lines.append(f"  {q['status']} {r['id']}/{q['id']} [{q['mode']}, {q['coverage']}]: {q['criterion']}")
                    if q['out_of_scope']:
                        lines.append('    Out of scope: '+', '.join(q['out_of_scope']))
    if report['hypotheses']:
        lines.append('ASSUMPTIONS / HYPOTHESES')
        lines.extend(f"  OPEN {x['id']}: {x['text']}" for x in report['hypotheses'])
    lines.append('EVIDENCE (including retained physical/history; never a new physical trial)')
    used={id for r in report['requirements'] if not r['non_applicable']
          for q in r['questions'] for id in q['evidence']}
    lines.extend(f"  {'' if e['id'] in used else 'OUT OF SCOPE '}{e['status']} {e['id']}: "
                 f"{e['summary']} ({e['reference']}; scope={e['scope']})" for e in report['evidence'])
    return '\n'.join(lines)


class _CLIArgumentError(ValueError):
    pass


class _JSONArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's normal error/help exits would bypass the JSON protocol.
        raise _CLIArgumentError(message)


class _AcceptOnce(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if namespace.accept:
            raise _CLIArgumentError('Use --accept once. Choose both for the two decisions.')
        namespace.accept = ('print', 'product') if values == 'both' else (values,)


def _check_depth(obj, depth=0, max_depth=50):
    if depth > max_depth:
        raise RecursionError(f'Report exceeds maximum allowed nesting depth of {max_depth}')
    if isinstance(obj, dict):
        for v in obj.values():
            _check_depth(v, depth + 1, max_depth)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            _check_depth(v, depth + 1, max_depth)


def _encode_cli(result, claims, reasons):
    """Keep each decision a complete, independently publishable v1 envelope."""
    if claims:
        receipts = {}
        for claim in claims:
            messages = [result['error']['message']] if result['error'] else reasons[claim]
            decision = dict(claim=claim, decision='DENY' if messages else 'PASS', reasons=messages)
            receipts[claim] = dict(result, acceptance=decision)
            _check_depth(receipts[claim])
        result = receipts if len(claims) > 1 else receipts[claims[0]]
    else:
        _check_depth(result)
    return json.dumps(result, indent=2, allow_nan=False)+'\n'


def report_outcome(report):
    """Keep the live and published run summaries consistent with their questions."""
    rows = report['requirements']
    statuses = {q['status'] for r in rows for q in r['questions'] if q['status']}
    if not statuses or any(not r['non_applicable'] and not r['questions'] for r in rows):
        statuses.add('UNKNOWN')
    if 'FAIL' in statuses:
        return 'criterion_failed'
    return 'unresolved_evidence' if statuses & {'UNKNOWN', 'INCONCLUSIVE'} else 'verification_complete'


def cli(make_plan, variants, *, argv=None):
    """Mandatory command adapter for object-owned verification.py entry points.

    One JSON envelope on stdout, or a pair keyed by claim for --accept both.
    Completed diagnostics or help exit 0.
    Command failures and explicit acceptance denials exit 1.

    Fatal runner errors remain errors, never synthetic requirement outcomes.
    Python progress/debug prints go to stderr. Variant selection is explicit;
    help lists declared choices without executing their checks.
    """
    args = argparse.Namespace(variant=None, check=None, help=False, accept=None)
    result = dict(schema_version=1, variant=args.variant, selected_checks=None,
                  exit_reason=None, error=None, report=None, help=None,
                  available_variants=[], available_checks=None)
    reasons = {}
    stage = 'arguments'
    try:
        variants = tuple(variants)
        if (not variants or any(not isinstance(v,str) or not v.strip() for v in variants)
                or len(set(variants)) != len(variants)):
            raise ValueError('Declared variant names must be unique nonempty strings')
        result['available_variants'] = list(variants)
        parser = _JSONArgumentParser(add_help=False, allow_abbrev=False,
            usage='%(prog)s --variant VARIANT [--check ID | --accept {print,product,both}] | --help',
            description='Declared product verification; JSON stdout, no global product score')
        parser.add_argument('--variant', metavar='{' + ','.join(variants) + '}',
                            help='Required candidate variant; listed in available_variants')
        parser.add_argument('--check', action='append', help='Focus a check ID; all requirements remain visible')
        parser.add_argument('--accept', choices=('print', 'product', 'both'), action=_AcceptOnce,
                            help='Require one full run. Choose both for two decisions. Any denial exits 1.')
        parser.add_argument('-h', '--help', action='store_true', help='Return usage in the JSON help field')
        with redirect_stdout(sys.stderr):
            parser.parse_args(argv, namespace=args)
            if args.accept and (args.check or args.help):
                raise _CLIArgumentError('Acceptance requires a full run without --check or --help')
            plan = None
            if args.variant is not None:
                if args.variant not in variants:
                    raise _CLIArgumentError(f'Unknown variant {args.variant!r}; choose from {variants}')
                stage = 'planning'
                plan = make_plan(args.variant)
                if isinstance(plan, Plan) and plan.variant != args.variant:
                    raise ValueError(f'Factory returned {plan.variant!r} for {args.variant!r}')
                checks = [c.id for c in plan.checks]
                if any(not isinstance(id,str) or not id for id in checks):
                    raise ValueError('Declared check IDs must be nonempty strings')
                result['available_checks'] = checks
            if args.help:
                if plan is not None:
                    plan.validate()
                result['help'] = parser.format_help()
                result['exit_reason'] = 'help_requested'
            else:
                if plan is None:
                    raise _CLIArgumentError('--variant is required; choose from available_variants')
                stage = 'selection'
                unknown = set(args.check or ()) - set(result['available_checks'])
                if unknown:
                    raise _CLIArgumentError(f'Unknown check IDs {sorted(unknown)}; choose from available_checks')
                stage = 'verification'
                if args.accept:
                    from inspect import getfile
                    from product_verification.acceptance import assess_claims
                    root = Path(getfile(make_plan)).resolve().parent
                    report, reasons = assess_claims(root, plan, variant=args.variant, claims=args.accept)
                else:
                    report = plan.evaluate(args.check)
                result['exit_reason'] = report_outcome(report)
                result['report'] = report
    except (Exception, KeyboardInterrupt, SystemExit) as exc:
        result['exit_reason'] = ('argument_error' if isinstance(exc, _CLIArgumentError) else
                                'interrupted' if isinstance(exc, KeyboardInterrupt) else 'execution_error')
        result['error'] = dict(type=type(exc).__name__, message=str(exc), stage=stage)
        if not isinstance(exc, (_CLIArgumentError, KeyboardInterrupt)):
            traceback.print_exc(file=sys.stderr)
    result['variant'], result['selected_checks'] = args.variant, args.check
    try:
        encoded = _encode_cli(result, args.accept, reasons)
    except (TypeError, ValueError, RecursionError) as exc:
        # An invalid report cannot be represented as trustworthy JSON evidence.
        result.update(exit_reason='report_error', report=None,
                      error=dict(type=type(exc).__name__, message=str(exc), stage='serialization'))
        encoded = _encode_cli(result, args.accept, reasons)
    print(encoded, end='')
    if args.accept:
        return int(result['error'] is not None or any(reasons.values()))
    # A completed, serializable report is command success, regardless of its
    # engineering outcomes. Inspect the JSON for product evidence and coverage.
    return 0 if result['exit_reason'] in ('verification_complete', 'criterion_failed',
        'unresolved_evidence', 'help_requested') else 1


def recorded_design_scope(root, inventory='notes/verification_sources.json'):
    """Conservative applicability guard using execution's existing file digests.

    Object-reviewed source inventories associate reported designs, not unknown
    printed artifact bytes. No cache, alternate geometry or execution identity.
    Missing/changed files invalidate transfer; read the retained human limits.
    """
    from execution.identity import digest
    record = json.loads((root/inventory).read_text())
    matches = bool(record['source_sha256']) and all((root/name).is_file() and digest(root/name) == value
                  for name, value in record['source_sha256'].items())
    return 'migration-reviewed' if matches else 'modified-or-missing-source'


def recorded_requirements(record):
    return tuple(UserRequirement(x['id'], x['text'], UserSource(**x['source']),
        tuple(x['acceptance_criteria'])) for x in record['user_requirements'])


def protect_recorded_intent(root, current, *, changes=None):
    """Compare the product's reviewed user-intent snapshot before any run.

    Object-owned inventory is an audit baseline, not a global registry. Later
    user supersession is explicit UserSource in changes; retain the old record.
    """
    record = json.loads((root/'notes/verification_sources.json').read_text())
    protect_user_requirements(recorded_requirements(record), current, changes=changes)
