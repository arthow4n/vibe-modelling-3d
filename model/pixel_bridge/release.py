"""Fresh release decision. Reporting CLI success alone never authorizes release."""
import argparse
import json
import sys
from contextlib import redirect_stdout

from model.pixel_bridge.contract import reviewed
from model.pixel_bridge.verification import VARIANTS, current_scope, make_plan


def decide(plan, *, variant, stage):
    if stage not in ('digital', 'product'):
        raise ValueError('Choose a release stage')
    contract = reviewed()
    scope = current_scope(variant)
    report, denied = contract.assess(plan, variant=variant, scope=scope)
    if scope != current_scope(variant):
        raise ValueError('Inputs changed during verification')
    physical = {(q.requirement_id, q.id) for q in contract.questions if q.mode == 'physical'}
    failures = {'/'.join(k): v for k, v in denied.items() if k not in physical}
    unverified = {'/'.join(k): v for k, v in denied.items() if k in physical}
    if variant == 'arc':
        failures['owner'] = 'Declined in design review'
    blocked = bool(failures or (stage == 'product' and unverified))
    return dict(decision='DENY' if blocked else 'PASS', stage=stage, variant=variant,
                digital_denials=failures, physical_denials=unverified,
                product='DENY' if failures or unverified else 'PASS', report=report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant', required=True, choices=VARIANTS)
    parser.add_argument('--stage', required=True, choices=('digital', 'product'))
    args = parser.parse_args()
    try:
        with redirect_stdout(sys.stderr):
            result = decide(make_plan(args.variant), **vars(args))
        print(json.dumps(result, indent=2, allow_nan=False))
        return int(result['decision'] != 'PASS')
    except Exception as exc:
        # Distinguish invalid inputs/checker failure from engineering evidence.
        print(json.dumps(dict(**vars(args), decision='DENY', product='DENY',
                              error=f'{type(exc).__name__}: {exc}')))
        raise


if __name__ == '__main__':
    raise SystemExit(main())
