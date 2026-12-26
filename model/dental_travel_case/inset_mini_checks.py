"""Geometry checks for the short closed lock demonstration only."""
import inset_design as lock
import inset_mini_design as mini
from inset_checks import displaced, handling, stroke
from light_slide_checks import clear, overlap
from rotary_refinement_design import seating_stops


def same(first, second):
    for a, b in ((first, second), (second, first)):
        assert sum(s.Volume() for s in a.cut(b).val().Solids()) < .001, 'Lost joint geometry'


def crop():
    body, lid = mini.shells()
    zone = lock.block(-45, 45, -45, 45, mini.BOTTOM+mini.END, mini.TOP-mini.END)
    for short, parent in zip((body, lid, mini.print_body()),
                             (*lock.shells(), lock.print_body()), strict=True):
        assert len(short.val().Solids()) == 1, 'Detached end plate'
        same(short.intersect(zone), parent.intersect(zone))
    for shell, z in ((body, mini.BOTTOM+.5), (lid, mini.TOP-.5)):
        # The closed end must span the cavity, including the corners.
        slab = lock.block(-34, 34, -23, 23, z-.1, z+.1)
        assert abs(overlap(slab, shell)-slab.val().Volume()) < .001
    trimmed = mini.print_body()
    for x in lock.WEB_CENTERS:
        trimmed = trimmed.cut(lock.block(x-1.1, x+1.1, lock.BORE[1], lock.FACE+1,
                                         lock.Z-lock.WINDOW_HALF, lock.Z+lock.WINDOW_HALF))
    same(trimmed, body)


def travel():
    body, lid = mini.shells()
    for x, bend in ((62, 0), (42, 0), (25, 0), (24, 0), (23, .3), (22, 1.3),
                    (21, 1.75), (19, 1.75), (17, 1.75), (lock.TRAVEL, 1.75), (lock.TRAVEL, 0)):
        clear(displaced(bend).translate((-x, 0, 0)), body)
    for x in stroke():
        pin = displaced(0 if x in (0, lock.TRAVEL) else 1.15).translate((-x, 0, 0))
        clear(pin, body)
        clear(pin, lid)
    for x in (0, lock.TRAVEL):
        pin = lock.bolt().translate((-x, 0, 0))
        for delta in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            assert overlap(pin.translate(delta), body) > .1, 'Lost stop, detent or guide'
    assert overlap(lock.bolt().translate((-lock.TRAVEL-1, lock.GAP, 0)), body) > 5


def operation():
    body, lid = mini.shells()
    pin = lock.bolt()
    for stop in seating_stops(lock.CASE):
        assert overlap(lid.translate((0, 0, -.2)), stop) > .1
    for lift in (0, .4, 1.6, 6, 12, 21, 27, 35, 52, 60):
        moved = lid.translate((0, 0, lift))
        clear(moved, body)
        clear(moved, pin.translate((-lock.TRAVEL+1.52, lock.GAP, 0)))
    clear(lid.translate((0, 0, .4)), pin)
    for shift in (0, 1.52):
        parked = pin.translate((-shift, 0, lock.GAP))
        assert overlap(lid.translate((0, 0, 1.6)), parked) > 5
        for a, b in ((7.2, 9.4), (18.6, 21.6)):
            block = lock.block(a, b, lock.BACK, lock.FRONT, lock.Z, lock.Z+lock.HEIGHT/2)
            assert overlap(parked, block) > block.val().Volume()-.001
            assert overlap(body, block.translate((0, 0, .5))) > 2


def make_plan(variant, baseline):
    from product_verification import Plan, Question, UserRequirement, UserSource, assertion_check
    from inset_checks import make_plan as full_plan

    if variant != 'inset-mini':
        raise ValueError(variant)
    source = UserSource('notes/inset_mini.md', 'User requested a small working box to understand the lock.')
    requirements = full_plan('inset-pla', baseline).requirements + (
        UserRequirement('closure.demo', 'Demonstrate the production lock on a short working box', source),)
    scope = {'design': variant, 'material': 'PLA', 'purpose': 'unlined lock demonstrator'}
    questions, checks, retained, decisions = handling(mini.shells, scope)
    questions.append(Question('demo', 'closure.demo', 'Actual assembly and operation are understandable', 'physical'))
    for check, req, criterion in (
            (crop, 'closure.demo', 'Closed short shells retain both parent sections and trim to working geometry'),
            (travel, 'closure.captive', 'Prescribed assembly and stroke, lid-off stops and indexing'),
            (operation, 'closure.end-retention', 'Four seats, OPEN lift and LOCK obstruction with both guides')):
        key = 'mini.'+check.__name__
        questions.append(Question(key, req, criterion, 'CAD'))
        checks.append(assertion_check(key, ((req, key),), check, 'inset_mini_checks.py#'+check.__name__, scope))
    return Plan(variant, requirements, scope, questions=tuple(questions), checks=tuple(checks),
                retained=retained, decisions=decisions)
