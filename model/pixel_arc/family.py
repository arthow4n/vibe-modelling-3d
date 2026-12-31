"""Compare the fitted replacements under the shared Pixel obligations.

Retain the two original 0-degree bank faces as an independent check.
Survey all placements and play separately. Each obligation has a single
provider so that losing a component cannot leave another PASS in its place.
"""
from dataclasses import replace
from functools import cache
import json
import traceback

from product_verification import Check, Evidence, Status
from model.pixel_arc.verification import BANK, bank_evidence, rectangles
from model.pixel_bridge import assessments as tests
from model.pixel_bridge import receipts as old


def provide(plan, cases):
    if not __debug__:
        raise RuntimeError('Pixel CAD checks require assertions')
    if plan.variant == 'roll':
        from model.pixel_roll import assessments, fit, records, roll as design
    elif plan.variant == 'bridge':
        from model.pixel_bridge import bridge as design, fit
        assessments, records = tests, old
    else:
        raise ValueError(plan.variant)

    from model.pixel_bridge import fit as common
    from model.pixel_bridge.seating import survey, judge
    base = 'model/'+plan.scope['model']+'/'
    checks = []

    @cache
    def fitted():
        return {key: part.val() for key, part in design.installed().items()}

    @cache
    def loose():
        return design.sleeve().val()

    @cache
    def capture():
        return fit.capture(fitted())

    @cache
    def faces():
        parts = fitted()
        study = survey(parts, bearing=design.Y, play=fit.folded_play(parts, capture()))
        return study, judge(study)

    def alignment():
        study, verdict = faces()
        status = Status.PASS if verdict['bank'] and verdict['discs'] else Status.FAIL
        return status, dict(groups=study['groups'], poses=study['poses'],
                            support_plane_mm=study['plane_mm'], gaps_mm=study['nominal_gap_mm'])

    def balance():
        study, verdict = faces()
        from model.pixel_arc.bias import rock
        ok, ridge = rock(fitted())
        status = Status.PASS if verdict['balance'] and verdict['height'] and ok else Status.FAIL
        detail = {k: study.get(k) for k in ('continuous', 'grid_cases', 'off_grid',
                  'height_cases', 'height', 'patches', 'play_mm', 'worst_gap_mm')}
        return status, dict(**detail, baseline=verdict, short_ridge=ridge)

    def motion():
        if plan.variant == 'roll':
            free = assessments.turn()
        else:
            free = records.read('handling')['reach']['free']
            assert free['bound'] > 0 and free['margin'] > 0
        return Status.PASS, dict(sweep=fit.sweep(fitted()), through=free,
                                 capture=capture(), sections=fit.sections(fitted()))

    @cache
    def assembly():
        if plan.variant == 'bridge':
            return tests.build()
        return tests.build(records.read('assembly'), published=records.ASSEMBLY,
                           configuration='roll_case', angle=-design.INSERT)

    def kit():
        return Status.PASS, dict(parts=fit.kit(fitted(), loose()), assembly=assembly())

    def stack():
        return Status.PASS, dict(fit=common.stack(fitted(), loose()), assembly=assembly())

    def access():
        return Status.PASS, dict(guards=common.faces(fitted()), openings=common.controls(fitted()))

    def make():
        return Status.PASS, tests.slice_check(records.read('beds'), prefix=base+plan.variant)

    def review():
        return Status.PASS, dict(playback=assessments.use(), controls=tests.regression())

    def add(parent, key, test, file):
        target = (('pixel.'+parent, key),)

        def run():
            try:
                status, detail = test()
                summary = json.dumps(detail, sort_keys=True, allow_nan=False)
            except AssertionError as exc:
                frame = traceback.extract_tb(exc.__traceback__)[-1]
                status = Status.FAIL
                summary = f'{frame.name} line {frame.lineno} {frame.line} {exc}'
            except (old.StaleReceipt, FileNotFoundError, KeyError) as exc:
                status, summary = Status.INCONCLUSIVE, f'Incomplete evidence {exc}'
            yield Evidence(key, target, status, summary, file, plan.scope)
        checks.append(Check(key, target, run))

    checks.append(Check('bank', BANK, lambda: (bank_evidence(fitted(), rectangles(), plan.scope, cases),)))
    add('seat', 'alignment', alignment, old.B+'seating.py')
    add('seat', 'balance', balance, old.A+'bias.py')
    for key in ('approach', 'transfer', 'hold'):
        add('pickup', key, getattr(assessments, key), base+'assessments.py')
    add('motion', 'retention', motion, base+'fit.py')
    add('profile', 'bulk', lambda: (Status.PASS, fit.bulk(fitted())), base+'fit.py')
    add('fit', 'stack', stack, old.B+'fit.py')
    add('protect', 'access', access, old.B+'fit.py')
    add('make', 'kit', kit, base+'fit.py')
    add('make', 'slice', make, base+'paths.py')
    add('review', 'use', review, base+'assessments.py')
    return replace(plan, checks=tuple(checks))
