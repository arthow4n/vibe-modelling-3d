"""User intent and CAD witnesses for the lined transverse-bolt revision."""
from product_verification import (
    Plan, Question, UserRequirement, UserSource, assertion_check, protect_user_requirements,
)

from light_slide_checks import liner_path, lock_motion, material_comparison

VARIANT = 'light-slide-pla'
RECORD = 'notes/light_slide.md'
FEEDBACK = UserSource(
    'notes/matte_rotary.md#user-feedback',
    'User reports excessive combined shell and liner weight and broken matte PLA lock teeth after a lid lift.',
)


def make_plan(variant, baseline):
    if variant != VARIANT:
        raise ValueError(variant)
    from rotary_matte_verification import make_plan as prior_plan

    previous = prior_plan('rotary-matte-pla', baseline).requirements
    revised = {
        'print.material': 'Use a rigid printed shell with separately printed compliant TPU liners',
        'closure.end-retention': 'Retain the cap with a positive one-sided lock after redesigning the teeth',
        'form.cap-comfort': 'Keep comfortable rounded cap contacts around the new lock',
        'form.smooth-exterior': 'Keep aligned rounded shell sides with a compact one-sided lock',
        'rotary.printed': 'Use an all-printed retention mechanism',
        'rotary.index': 'Provide resistance before deliberate lock withdrawal',
        'rotary.printability': 'Orient the separate load-bearing lock member for FDM printing',
    }
    requirements = tuple(
        UserRequirement(req.id, revised[req.id], FEEDBACK) if req.id in revised else req
        for req in previous
    )
    protect_user_requirements(previous, requirements, changes=dict.fromkeys(revised, FEEDBACK))
    requirements += (
        UserRequirement('lined.shell-weight', 'Reduce shell weight with the L20 liners in the intended build', FEEDBACK),
        UserRequirement('lined.lid-lift', 'Prevent lock failure during incidental lifting by the cap', FEEDBACK),
    )

    criteria = (
        ('liner.fit', ('lined.shell-weight', 'closure.short-overlap'),
         'L20 outer liner envelopes fit and clear along the sampled cap withdrawal', liner_path),
        ('lock.motion', ('closure.end-retention', 'rotary.index', 'rotary.storage', 'lined.lid-lift'),
         'Bolt slides clear, captures in both parks and blocks an off-center lid lift in sampled rigid poses',
         lock_motion),
        ('shell.material', ('lined.shell-weight',),
         'Reduce rigid shell material by at least 20% with a nominal 1.25 mm body wall', material_comparison),
    )
    scope = {'design': variant, 'rigid_parts': 'PLA', 'button': 'TPU 95A', 'liner': 'uniform L20'}
    questions = [
        Question('printed-use', req.id, 'The printed lined case satisfies this intent in actual use', 'physical')
        for req in requirements
    ]
    checks = []
    for check_id, requirement_ids, criterion, run in criteria:
        targets = tuple((req_id, check_id) for req_id in requirement_ids)
        questions.extend(Question(check_id, req_id, criterion, 'CAD') for req_id in requirement_ids)
        checks.append(assertion_check(check_id, targets, run, 'light_slide_checks.py#' + run.__name__, scope))
    return Plan(variant, requirements, scope, questions=questions, checks=tuple(checks))
