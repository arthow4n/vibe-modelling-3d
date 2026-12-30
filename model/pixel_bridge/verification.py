"""Iteration report for the Pixel family. Use release.py for a release decision."""
from functools import cache
from hashlib import sha256
import json
import traceback

from product_verification import Check, Evidence, Plan, Status, cli, protect_recorded_intent
from model.pixel_bridge.contract import EDITION, HERE, ROOT, reviewed
from model.pixel_bridge.receipts import A, B, BASE, SOURCES, StaleReceipt

VARIANTS = ('arc', 'bridge')


def current_scope(variant):
    if variant not in VARIANTS:
        raise ValueError(f'Unknown Pixel variant {variant}')
    paths = {*BASE, B+'seating.py', B+'verification.py', B+'release.py', B+'contract.py',
             'product_verification/contract.py', 'product_verification/__init__.py'}
    if variant == 'bridge':
        paths.update([B+'bridge.py', B+'fit.py', A+'fit.py', A+'loads.py',
                      'model/pixel_grip/camera.py', 'model/pixel_grip/jacket.py',
                      'model/pixel_three/steel_load.py', 'cad_inspection/read-sketch.mjs',
                      'docs/portable-review.mjs', 'docs/objects/view-link.mjs',
                      B+'assessments.py', B+'receipts.py', B+'notes/pad-trial.json',
                      'tests/test_pixel_contract.py', 'tests/bridge-browser.test.mjs',
                      'tests/pixel-bridge.test.mjs','docs/reviews/pixel-arc.html'])
        for key, sources in SOURCES.items():
            paths.update(sources)
            paths.add(B+'notes/'+key+'.json')
    sources = {p:sha256((ROOT/p).read_bytes()).hexdigest() if (ROOT/p).is_file() else 'missing'
               for p in paths}
    return dict(variant=variant, contract=EDITION, materials='PETG, TPU 95A',
                design=sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest())


def make_plan(variant):
    if not __debug__:
        raise RuntimeError('Pixel CAD checks require assertions')
    scope = current_scope(variant)
    contract = reviewed()
    protect_recorded_intent(HERE, contract.requirements)
    checks = []

    @cache
    def fitted():
        if variant == 'arc':
            from model.pixel_arc import arc as design
        else:
            from model.pixel_bridge import bridge as design
        return design, {k: v.val() for k, v in design.installed().items()}

    @cache
    def loose():
        return fitted()[0].sleeve().val()

    @cache
    def capture():
        from model.pixel_bridge import fit
        return fit.capture(fitted()[1])

    @cache
    def seating():
        from model.pixel_bridge import fit
        from model.pixel_bridge.seating import survey
        model, parts = fitted()
        play = ({'rotor': .1, 'ring': .35} if variant == 'arc'
                else fit.folded_play(parts, capture()))
        return survey(parts, bearing=model.Y, play=play)

    def add(parent, key, check, source):
        target = ((parent, key),)
        name = parent + '.' + key

        def run():
            try:
                status, measurement = check()
                if not isinstance(status, Status):
                    raise ValueError(f'No explicit evidence status from {name}')
                summary = json.dumps(measurement, sort_keys=True, allow_nan=False)
            except AssertionError as exc:
                frame = traceback.extract_tb(exc.__traceback__)[-1]
                status = Status.FAIL
                summary = f'{frame.name} line {frame.lineno} {frame.line} {exc}'
            except FileNotFoundError as exc:
                status, summary = Status.UNKNOWN, str(exc)
            except StaleReceipt as exc:
                status, summary = Status.INCONCLUSIVE, str(exc)
            yield Evidence(name, target, status, summary, source, scope)
        checks.append(Check(name, target, run))

    def test_face(key):
        from model.pixel_bridge.seating import arc_tip, judge
        study = seating()
        if key in ('bank', 'discs'):
            detail = dict(**study['groups'][key], plane_mm=study['plane_mm'],
                          gaps_mm=study['nominal_gap_mm'], interference_mm3=study['witness_mm3'])
        elif key == 'balance':
            detail = study.get('first_contact', study['groups'])
            if variant == 'arc':
                detail = dict(**detail, tilt=arc_tip(fitted()[1]))
            else:
                detail = dict(**detail, continuous=study['continuous'])
        else:
            detail = dict(cases=study['height_cases'], grid_cases=study['grid_cases'],
                          off_grid=study['off_grid'], patches=study['patches'],
                          extremes=study['height'], gaps_mm=study['worst_gap_mm'], play_mm=study['play_mm'])
        return (Status.PASS if judge(study)[key] else Status.FAIL), detail

    for key in ('bank', 'discs', 'balance', 'height'):
        add('pixel.seat', key, lambda k=key: test_face(k), B+'seating.py')
    if variant == 'bridge':
        from model.pixel_bridge import assessments as tests, fit

        def sweep():
            from model.pixel_bridge.receipts import read
            free = read('handling')['reach']['free']
            assert free['bound'] > 0 and free['margin'] > 0
            return dict(**fit.sweep(fitted()[1]), supported_turn=free)

        for parent, key, test in (
                ('motion','sweep',sweep), ('motion','capture',capture),
                ('motion','sections',lambda:fit.sections(fitted()[1])),
                ('profile','bulk',lambda:fit.bulk(fitted()[1])),
                ('fit','stack',lambda:fit.stack(fitted()[1],loose())),
                ('protect','faces',lambda:fit.faces(fitted()[1])),
                ('protect','controls',lambda:fit.controls(fitted()[1])),
                ('make','kit',lambda:fit.kit(fitted()[1],loose()))):
            add('pixel.'+parent, key, lambda t=test:(Status.PASS,t()), B+'fit.py')
        # A completed motion study can contain both a valid skin contact
        # and a failed independent pose check. Preserve its own verdict.
        for key, test in (('approach',tests.approach), ('transfer',tests.transfer),
                          ('hold',tests.hold)):
            add('pixel.pickup', key, test, B+'assessments.py')
        for parent, key, test in (
                ('fit','build',tests.build), ('make','slice',tests.slice_check), ('review','use',tests.use),
                ('review','regression',tests.regression)):
            add('pixel.'+parent, key, lambda t=test:(Status.PASS,t()), B+'assessments.py')
    return Plan(variant, contract.requirements, scope, checks=tuple(checks), questions=contract.questions)


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
