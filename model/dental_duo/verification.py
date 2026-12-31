"""Both travel cases use the measured dental family's recorded user requirements."""
from dataclasses import replace
from pathlib import Path

from product_verification import Check, Directive, UserSource, cli, protect_recorded_intent
from product_verification.acceptance import reviewed

ROOT = Path(__file__).resolve().parent
VARIANTS = ('cove', 'rail')


def make_plan(variant):
    if variant not in VARIANTS:
        raise ValueError(f'Unknown travel case {variant!r}')
    plan, _, _ = reviewed(ROOT, variant)
    # The historical CLI has per-variant snapshots and no family acceptance
    # inventory. Guard its exact four common requirements here as well.
    protect_recorded_intent(ROOT.parent/'dental_travel_case', plan.requirements)
    from model.dental_duo.checks import PROVIDERS

    def check(q):
        target = (q.requirement_id, q.id)
        return Check(q.id, (target,), lambda: (PROVIDERS[q.id](plan, target),))

    return replace(plan,
        checks=tuple(check(q) for q in plan.questions if q.mode != 'physical'),
        directives=(
            Directive('floss.optional',
                'Leave out the floss bay. Tissue packing and spare space are acceptable.',
                UserSource('notes/README.md#measured-items-and-user-intent',
                           'User said floss fit does not matter and requested removing its dedicated slot')),
            Directive('appearance.product',
                'Inspect real manufactured cases. Compare two distinct designs carrying the same items.',
                UserSource('notes/choice.md#compare-the-photos',
                           'Owner rejected both earlier exteriors on appearance and requested real references.'))))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
