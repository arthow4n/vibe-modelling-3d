"""Focused clearance, material and lock witnesses for the lined case."""
from functools import cache
from math import isclose

import cadquery as cq

import light_slide_design as design
from model.dental_travel_case_liner import rotary_l20_uniform_design as liner
from m1_design import box
from rotary_case_design import case as rotary_case
from rotary_refinement_design import seating_stops

TOLERANCE = .001


def overlap(first, second):
    return sum(solid.Volume() for solid in first.intersect(second).val().Solids())


def clear(first, second):
    amount = overlap(first, second)
    assert amount < TOLERANCE, f'Unexpected material overlap: {amount:.5f} mm³'


def liner_envelopes():
    body = liner.loft(liner.outer_rows('body')).translate((0, 0, liner.BODY_BOTTOM))
    cap = (liner.loft(liner.outer_rows('cap')).rotate((0, 0, 0), (1, 0, 0), 180)
           .translate((0, 0, liner.CAP_TOP)))
    return body, cap


def liner_path():
    body, cap = design.shells()
    body_liner, cap_liner = liner_envelopes()
    clear(body, body_liner)
    clear(cap, cap_liner)
    for lift in (0, .4, 2, 6, 15, 27, 40, 90):
        delta = (0, 0, lift)
        clear(body, cap_liner.translate(delta))
        clear(body_liner, cap_liner.translate(delta))
        clear(body_liner, cap.translate(delta))


def lock_motion():
    body, cap, pin = design.fit_pose(travel=0, lift=0)
    clear(body, cap)
    # Check the cap still seats positively on each of its four rounded lands.
    cap_below_seat = cap.translate((0, 0, -.2))
    for stop in seating_stops(design.CASE):
        assert overlap(cap_below_seat, stop) > TOLERANCE, 'Missed corner seat'

    for step in range(21):
        moving_pin = pin.translate((-design.TRAVEL * step / 20, 0, 0))
        clear(body, moving_pin)
        clear(cap, moving_pin)

    # Sample maximum nominal vertical lash, positive stop, and the same cap
    # travel with the bolt retracted as the negative control.
    clear(cap.translate((0, 0, .3)), pin)
    for x in (-.15, 0, .15):
        for y in (-.15, 0, .15):
            lifted = cap.translate((x, y, 1.4))
            assert overlap(lifted, pin) > 5, 'Lifted cap must be blocked by locked bolt'
    open_pin = pin.translate((-design.TRAVEL, 0, 0))
    for lift in (0, .4, 1.4, 3, 6, 15, 27, 40, 90):
        lifted = cap.translate((0, 0, lift))
        clear(body, lifted)
        clear(open_pin, lifted)

    # At each end the soft neck is clear of the guide, the barb interferes
    # with the socket lip on removal, and the guide prevents overtravel.
    for travel in (0, -design.TRAVEL):
        button = design.installed_button(travel)
        parked_pin = pin.translate((travel, 0, 0))
        clear(button, body)
        retained_overlap = overlap(button.translate((0, 1, 0)), parked_pin)
        assert retained_overlap > .1, 'Button needs positive pull-out obstruction'
        direction = 1 if travel == 0 else -1
        assert overlap(button.translate((direction, 0, 0)), body) > .1
    mid = design.installed_button(-design.TRAVEL / 2)
    assert overlap(mid, body) > .1, 'Button neck needs a detent barrier'
    assert overlap(mid.translate((0, 0, .4)), body) > .01, 'Guide lash must not bypass the detent'

    # The retaining socket must leave the two load-transfer sections intact.
    for x in (sum((design.LEFT_EYE[1], design.CAP_EYE[0])) / 2,
              sum((design.CAP_EYE[1], design.RIGHT_EYE[0])) / 2):
        width = .02
        section = box(x, design.AXIS_Y, design.AXIS_Z, width, 12, 12)
        area = overlap(pin, section) / width
        assert isclose(area, 2 * design.PIN_RADIUS**2, abs_tol=.05), (x, area)


@cache
def material_comparison():
    body, cap = design.shells()
    # Current user feedback is about weight. Compare the solid material volumes
    # and include the unchanged liner separately in the human-readable result.
    baseline = rotary_case()
    previous = baseline['body'].val().Volume() + baseline['cap'].val().Volume()
    shell = body.val().Volume() + cap.val().Volume()
    complete_pla = shell + design.bolt().val().Volume()
    assert shell < .8 * previous, 'Target at least 20% less rigid shell material'
    assert complete_pla < previous, 'Bolt must not consume the shell savings'
    assert isclose((design.WIDTH-71.8)/2, design.WALL)
    return {
        'old_shell_cm3': round(previous/1000, 2),
        'new_shell_cm3': round(shell/1000, 2),
        'new_shell_and_bolt_cm3': round(complete_pla/1000, 2),
        'shell_reduction_pct': round(100*(1-shell/previous), 1),
    }
