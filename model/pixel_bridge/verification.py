"""Iteration report for the Pixel family. Use release.py for a release decision."""
from functools import cache
from hashlib import sha256
import json

from product_verification import Check, Evidence, Plan, Status, cli, protect_recorded_intent
from model.pixel_bridge.contract import EDITION, HERE, ROOT, reviewed

VARIANTS = ('arc',)


def current_scope(variant):
    if variant not in VARIANTS:
        raise ValueError(f'Unknown Pixel variant {variant}')
    paths = [ROOT / 'model/pixel_arc/arc.py', ROOT / 'model/pixel_pocket/pivot.py',
             ROOT / 'model/pixel_11_pro_xl/pixel_11_pro_xl.py',
             ROOT / 'model/pixel_11_pro_xl_case/shell.py',
             ROOT / 'model/pixel_11_pro_xl_case/port_support.py',
             HERE / 'seating.py', HERE / 'verification.py', HERE / 'release.py',
             ROOT / 'product_verification/contract.py']
    sources = {str(f.relative_to(ROOT)): sha256(f.read_bytes()).hexdigest() for f in paths}
    return dict(variant=variant, contract=EDITION, materials='PETG, TPU 95A',
                design=sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest())


def make_plan(variant):
    scope = current_scope(variant)
    contract = reviewed()
    protect_recorded_intent(HERE, contract.requirements)
    checks = []

    @cache
    def fitted():
        from model.pixel_arc import arc as design
        return design, {k: v.val() for k, v in design.installed().items()}

    @cache
    def seating():
        from model.pixel_bridge.seating import survey
        model, parts = fitted()
        return survey(parts, bearing=model.Y, play={'rotor': .1, 'ring': .35})

    def add(parent, key, check, source):
        target = ((parent, key),)
        name = parent + '.' + key

        def run():
            passed, measurement = check()
            summary = json.dumps(measurement, sort_keys=True, allow_nan=False)
            yield Evidence(name, target, Status.PASS if passed else Status.FAIL, summary, source, scope)
        checks.append(Check(name, target, run))

    def test_face(key):
        from model.pixel_bridge.seating import judge
        study = seating()
        if key in ('bank', 'discs'):
            detail = dict(**study['groups'][key], plane_mm=study['plane_mm'],
                          gaps_mm=study['nominal_gap_mm'], interference_mm3=study['witness_mm3'])
        elif key == 'balance':
            detail = study.get('first_contact', study['groups'])
        else:
            detail = dict(extremes=study['height'], gaps_mm=study['worst_gap_mm'], play_mm=study['play_mm'])
        return judge(study)[key], detail

    for key in ('bank', 'discs', 'balance', 'height'):
        add('pixel.seat', key, lambda k=key: test_face(k), 'model/pixel_bridge/seating.py')
    return Plan(variant, contract.requirements, scope, checks=tuple(checks), questions=contract.questions)


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
