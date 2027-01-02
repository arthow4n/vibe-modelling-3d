"""Small, object-owned experiments for the model evaluator. No acceptance or persistent cache."""
from collections import Counter
from dataclasses import asdict, dataclass, field
from functools import cache
from itertools import product
from math import isfinite
from numbers import Real
from random import Random
from typing import Callable

from product_verification import CalculationInconclusive, Status


def _number(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


@dataclass(frozen=True)
class Span:
    """Closed interval. Include interior settings even on the first pass."""
    low: float
    high: float
    divisions: int = 2

    def __post_init__(self):
        if not (_number(self.low) and _number(self.high) and self.low < self.high
                and type(self.divisions) is int and self.divisions >= 2):
            raise ValueError('Use increasing finite bounds and at least two subdivisions')

    def grid(self):
        return (self.low, *(self.low + (self.high-self.low)*i/self.divisions
                            for i in range(1, self.divisions)), self.high)


@dataclass(frozen=True)
class Limit:
    """One signed margin, positive inside the requirement."""
    unit: str
    minimum: float | None = None
    maximum: float | None = None
    parts: tuple[str, ...] = ()

    def __post_init__(self):
        bounds = [x for x in (self.minimum, self.maximum) if x is not None]
        if (len(bounds) != 1 or not _number(bounds[0]) or not self.unit.strip()
                or isinstance(self.parts, str) or any(not part.strip() for part in self.parts)):
            raise ValueError('Give one finite minimum or maximum and its units')

    def margin(self, value):
        # A small unsigned instrument count can wrap before conversion.
        margin = (float(value) - float(self.minimum) if self.minimum is not None
                  else float(self.maximum) - float(value))
        if not isfinite(margin):
            raise ValueError('The signed margin must be finite')
        return margin


@dataclass(frozen=True)
class Control:
    source: str
    expected: Status
    design: dict
    at: dict
    criterion: str | None = None


def _grid(axes):
    values = []
    for key, axis in axes.items():
        steps = axis.grid() if isinstance(axis, Span) else axis
        if not (isinstance(steps, tuple) and steps and all(
                _number(x) or type(x) is bool or isinstance(x, str) and x.strip() for x in steps)
                and len(set(steps)) == len(steps)):
            raise ValueError(f'{key} needs a nonempty tuple of distinct choices or a Span')
        values.append(steps)
    return list(product(*values))


def _point(mapping, axes, *, reference=False):
    if mapping.keys() != axes.keys():
        raise ValueError(f'Provide exactly {list(axes)}')
    for k, axis in axes.items():
        x = mapping[k]
        if isinstance(axis, Span):
            valid = _number(x) and (reference or axis.low <= x <= axis.high)
        else:
            valid = any((_number(x) and _number(y) or type(x) is type(y) and isinstance(x, (str, bool)))
                        and (reference or x == y) for y in axis)
        if not valid:
            raise ValueError(f'{k}={x!r} outside the declared range or wrong type')
    return tuple(mapping[k] for k in axes)


def _ranges(axes):
    return {k: asdict(a) if isinstance(a, Span) else a for k, a in axes.items()}


def _outcome(results):
    for status in (Status.FAIL, Status.INCONCLUSIVE, Status.UNKNOWN):
        if status in results:
            return status
    return Status.PASS if results else Status.UNKNOWN


@dataclass(frozen=True, kw_only=True)
class Experiment:
    """measure(build(**design), **conditions) -> quantities in the declared units."""
    question: str
    action: str
    assumptions: str
    mode: str
    measure: Callable
    limits: dict[str, Limit]
    vary: dict
    design: dict = field(default_factory=dict)
    build: Callable = dict
    feasible: Callable = lambda **_: True
    nominal: dict | None = None
    controls: tuple[Control, ...] = ()
    objective: str | None = None
    confirm: tuple[dict, ...] = ()
    refine: int = 2
    seed: int | None = None
    extra: int = 0
    view: str | None = None

    def run(self, *, probe=None):
        if not (self.question.strip() and self.action.strip() and self.assumptions.strip()
                and self.mode in ('calculation', 'CAD', 'simulation', 'measurement')):
            raise ValueError('State the question, action, assumptions and evidence mode')
        if (not self.limits or self.design.keys() & self.vary.keys()
                or any(not isinstance(k, str) or not k.strip() for k in (*self.design, *self.vary, *self.limits))
                or any(not isinstance(v, Limit) for v in self.limits.values())):
            raise ValueError('Provide limits and distinct design and variation names')
        if self.view is not None and (not isinstance(self.view, str) or not self.view.strip()):
            raise ValueError('Name the inspection that could change the decision')
        if self.objective is not None and self.objective not in self.limits:
            raise ValueError('The objective must name a measured margin')
        if any(type(n) is not int or n < 0 for n in (self.refine, self.extra)):
            raise ValueError('Use nonnegative integer refinement and sample counts')
        if (self.extra or self.seed is not None) and type(self.seed) is not int:
            raise ValueError('Extra samples need an integer seed')
        designs, settings = _grid(self.design), _grid(self.vary)
        origin = (_point(self.nominal, self.vary) if self.nominal is not None else
                  tuple((a.low+a.high)/2 if isinstance(a, Span) else a[0] for a in self.vary.values()))
        rng = Random(self.seed)
        extra = [tuple(rng.uniform(a.low, a.high) if isinstance(a, Span) else rng.choice(a)
                       for a in self.vary.values()) for _ in range(self.extra)]
        confirm = [_point(p, self.vary) for p in self.confirm]
        references = [(_point(c.design, self.design, reference=True),
                       _point(c.at, self.vary, reference=True)) for c in self.controls]
        # A known failure inside the domain must challenge every alternative.
        # Calibration can also use references outside the working range.
        cases = [p for _, p in references if all(
            (a.low <= x <= a.high if isinstance(a, Span) else x in a)
            for x, a in zip(p, self.vary.values()))]
        discrete = not any(isinstance(a, Span) for a in self.vary.values())
        if discrete:
            settings = [p for p in settings if p not in confirm]
        conditions = list(dict.fromkeys([origin, *settings, *extra, *cases]))
        known = set(conditions)
        if known.intersection(confirm) or len(set(confirm)) != len(confirm):
            raise ValueError('Confirmation needs previously untested conditions')
        if probe is not None:
            conditions, confirm = [_point(probe, self.vary)], []

        @cache
        def build(design):
            return self.build(**dict(zip(self.design, design)))

        @cache
        def test(design, point):
            spec, at = dict(zip(self.design, design)), dict(zip(self.vary, point))
            possible = self.feasible(**spec, **at)
            if type(possible) is not bool:
                raise TypeError('feasible must return True or False')
            if not possible:
                return None
            try:
                raw = self.measure(build(design), **at)
            except CalculationInconclusive as exc:
                return dict(design=spec, at=at, status=Status.INCONCLUSIVE, reason=str(exc))
            if not isinstance(raw, dict) or raw.keys()-self.limits.keys():
                raise ValueError('Return only named quantities, never a verdict')
            margins, readings = {}, {}
            for name, limit in self.limits.items():
                value = raw.get(name)
                if value is not None:
                    if not _number(value):
                        raise ValueError(f'{name} must be a finite number or None')
                    readings[name] = float(value)
                    margins[name] = limit.margin(value)
            failed = [k for k, v in margins.items() if v < 0]
            missing = [k for k in self.limits if k not in margins]
            status = Status.FAIL if failed else Status.UNKNOWN if missing else Status.PASS
            return dict(design=spec, at=at, status=status, values=readings,
                        margins=margins, failed=failed, missing=missing)

        controls = []
        for c, (d, p) in zip(self.controls, references):
            if not c.source.strip() or c.expected not in (Status.PASS, Status.FAIL):
                raise ValueError('Give the control source and expected outcome')
            if c.criterion is not None and (c.criterion not in self.limits or c.expected != Status.FAIL):
                raise ValueError('Name a measured criterion for a failure control')
            row = test(d, p)
            agrees = bool(row and row['status'] == c.expected and not row['missing']
                          and (c.criterion is None or c.criterion in row['failed']))
            controls.append(dict(source=c.source, expected=c.expected, criterion=c.criterion,
                                 measured=row, agrees=agrees))
        disputed = any(not c['agrees'] for c in controls)
        unsupported = self.mode == 'simulation' and not any(c['expected'] == Status.PASS for c in controls)
        rows = {d: {} for d in designs}

        def batch(points):
            # One build per design. Replay each discovered case across all alternatives.
            for d, group in rows.items():
                for p in points:
                    if result := test(d, p):
                        group[p] = result

        batch(conditions)
        for _ in range(self.refine if probe is None else 0):
            additions = _between(rows, origin, tuple(self.vary.values())) - set(conditions)
            if discrete:
                additions.difference_update(confirm)
            if not additions:
                break
            if additions.intersection(confirm):
                raise ValueError('Refinement reached a confirmation point. Reserve another.')
            new = sorted(additions, key=repr)
            batch(new)
            conditions.extend(new)

        # A joint constraint may exclude a condition for *all* designs.
        # Excluding a difficult case for just one design cannot improve it.
        covered = set().union(*rows.values())
        alternatives = []
        for design, group in rows.items():
            if not group:
                continue
            counts = Counter(r['status'] for r in group.values())
            worst = {k: min((r['margins'][k] for r in group.values()
                             if k in r.get('margins', {})), default=None) for k in self.limits}
            status = Status.INCONCLUSIVE if disputed or unsupported else _outcome(counts)
            alternatives.append(dict(design=dict(zip(self.design, design)), tested=len(group),
                                     counts=dict(counts), worst=worst, status=status))
        survivors = [a for a in alternatives if a['status'] == Status.PASS]
        eligible = [a for a in survivors if a['tested'] == len(covered)]
        proposal = None
        if not (disputed or unsupported) and self.objective and eligible:
            proposal = max(eligible, key=lambda a: a['worst'][self.objective])
        held = [test(d, p) or dict(design=dict(zip(self.design, d)), at=dict(zip(self.vary, p)),
                                   status=Status.UNKNOWN, reason='Excluded condition')
                for d in designs if rows[d] for p in confirm]
        reasons = []
        if disputed:
            reasons.append('Control disagrees. Restrict the claim or change the representation.')
        if unsupported:
            reasons.append('Check the simulation against a relevant reference.')
        if not alternatives:
            reasons.append('No feasible observations.')
        elif self.nominal is not None and origin not in covered and probe is None:
            reasons.append('The named nominal condition was excluded.')
        if probe is not None:
            if any(r['status'] == Status.FAIL for group in rows.values() for r in group.values()):
                reasons.append('Keep the failing setting as a Control in the model and rerun the comparison.')
            reasons.append('Focused measurement only. Compare the full set before choosing.')
        elif self.objective:
            if not confirm:
                reasons.append('Reserve a separate condition to check the proposed change.')
            if not eligible:
                reasons.append('No choice met every criterion on the same conditions.')
            if proposal and any(r['status'] != Status.PASS for r in held
                                if r['design'] == proposal['design']):
                reasons.append('Proposed choice did not survive confirmation.')
        details = _contrast(rows, origin, self.vary)
        if probe is None:
            # Offer a real, as yet untested point near the observed change.
            between = _between(rows, None, tuple(self.vary.values())) - known - set(conditions) - set(confirm)
            anchor = tuple(details['counterexample']['at'].values()) if details else origin
            candidates = sorted(between, key=lambda p: (_distance(p, anchor, self.vary), repr(p)))
            if not candidates and not details:
                # All sampled states can agree and still miss an interior problem.
                # Offer one new intermediate value next to a limiting sample.
                if proposal:
                    group = rows[tuple(proposal['design'].values())]
                    anchor = min(group, key=lambda p: group[p]['margins'][self.objective])
                for i, axis in enumerate(self.vary.values()):
                    if not isinstance(axis, Span):
                        continue
                    for x in axis.grid():
                        p = anchor[:i]+((anchor[i]+x)/2,)+anchor[i+1:]
                        if p not in known and p not in confirm and p not in covered:
                            candidates.append(p)
            for point in candidates:
                at = dict(zip(self.vary, point))
                active = [d for d in designs if rows[d]]
                if active and all(self.feasible(**dict(zip(self.design, d)), **at) for d in active):
                    details['try_next'] = at
                    break
        return dict(question=self.question, action=self.action, assumptions=self.assumptions,
                    mode=self.mode, limits={k: asdict(v) for k, v in self.limits.items()},
                    design=_ranges(self.design), vary=_ranges(self.vary), nominal=dict(zip(self.vary, origin)),
                    seed=self.seed, extra=self.extra, refine=self.refine, conditions=len(covered),
                    excluded=len(conditions) - len(covered),
                    controls=controls, alternatives=alternatives, objective=self.objective,
                    choice=proposal['design'] if proposal and not reasons and not self.view else None,
                    calibration='inconclusive' if disputed or unsupported else 'matched' if controls else 'untested',
                    probe=probe,
                    unresolved=reasons, view=self.view, **details,
                    samples=[r for group in rows.values() for r in group.values()], confirmation=held)


def _between(rows, origin, axes):
    """Split *each* observed transition, including either side of an interior failure."""
    additions = set()
    for group in rows.values():
        for i, axis in enumerate(axes):
            lines = {}
            for p, r in group.items():
                if origin is not None and r['status'] == Status.FAIL:
                    # Can we drop one departure from nominal and still reproduce it?
                    additions.add(p[:i] + (origin[i],) + p[i+1:])
                if isinstance(axis, Span):
                    lines.setdefault(p[:i]+p[i+1:], []).append(p)
            for line in lines.values():
                line.sort(key=lambda p: p[i])
                for a, b in zip(line, line[1:]):
                    if group[a]['status'] != group[b]['status']:
                        additions.add(a[:i]+((a[i]+b[i])/2,)+a[i+1:])
    return additions


def _distance(a, b, axes):
    return (sum(x != y for x, y in zip(a, b)),
            sum(abs(x-y)/(axis.high-axis.low) if isinstance(axis, Span) else int(x != y)
                for x, y, axis in zip(a, b, axes.values())))


def _contrast(rows, origin, axes):
    for group in rows.values():
        failed = [p for p, r in group.items() if r['status'] == Status.FAIL]
        if not failed:
            continue
        p = min(failed, key=lambda x: _distance(x, origin, axes))
        row = group[p]
        passing = [q for q, r in group.items() if r['status'] == Status.PASS]
        contrast = dict(counterexample=row, nominal_sample=group.get(origin))
        for alternative in rows.values():
            if p in alternative and alternative[p]['status'] == Status.PASS:
                contrast['same_conditions'] = alternative[p]
                break
        if passing:
            q = min(passing, key=lambda x: _distance(x, p, axes))
            contrast.update(neighbour=group[q], changed=[k for k, a, b in zip(axes, q, p) if a != b])
            i = next(i for i, (x, y) in enumerate(zip(q, p)) if x != y)
            if len(contrast['changed']) == 1 and _number(p[i]) and _number(q[i]):
                contrast['margin_per_input'] = {
                    k: (row['margins'][k]-group[q]['margins'][k])/(p[i]-q[i]) for k in row['failed']}
        return contrast
    return {}
