"""Two straight-use cycles on each pinned closure. No file generation or fitting."""
from dataclasses import asdict, dataclass, replace
from functools import cache
import json
from math import ceil, isfinite

import cadquery as cq

from assembly_geometry import ContactSurface, PairRequirement, check_pair, first_touch_offset
from contact import Contacts, RADIUS, tab_out
import samples

# Numerical checks, not print allowances. Confirm actual contact by 0.02 mm overdrive.
EPS, VOL, PROBE = 1e-5, 1e-6, .02
UP = (0, 0, 1)


class Blocked(Exception):
    """The named condition failed, distinct from a missing or invalid calculation."""


def volume(a, b):
    common = a.intersect(b)
    v = sum(s.Volume() for s in common.Solids())
    if not common.isValid() or not isfinite(v) or v < 0:
        raise ArithmeticError("Invalid intersection")
    return v


def clear(a, b, where):
    v = volume(a, b)
    if v > VOL:
        raise Blocked(f"{where} overlap {v:.6g} mm³")


def touch(a, b, beyond, where):
    answer = check_pair(a, b, PairRequirement(where, max_gap_mm=EPS, max_overlap_mm3=VOL))
    if answer.status == "inconclusive":
        raise ArithmeticError(answer.error)
    v = volume(beyond, b)
    if answer.status != "passed" or v <= VOL:
        raise Blocked(f"{where} gap {answer.gap_mm}, overlap {answer.overlap_mm3}, beyond {v}")
    return dict(point_mm=answer.closest_points_mm[0], beyond_mm3=v)


def offset(a, z):
    return a.translate((0, 0, z))


def approach(a, b, direction, limit, where):
    """Advance by at most the unsigned gap to the first contact, inside the assembly."""
    h = 0.
    while h < limit:
        gap = offset(a, direction*h).distance(b)
        if not isfinite(gap):
            raise ArithmeticError("Invalid distance")
        if gap <= EPS:
            return h
        h += gap
    raise Blocked(f"{where} missing before {limit} mm separation")


@dataclass(frozen=True)
class State:
    lift: float  # lid relative to base
    q: float     # user-controlled stroke from LOCK
    play: float  # control relative to its carrier, retained until contact moves it


PHASES = ("seat", "lock", "tug", "unload", "unlock", "withdraw")


def complete(events, initial):
    """Never infer repeatability from independent poses or even two fresh trials."""
    order = [(n, p) for n in (1, 2) for p in PHASES]
    if len(events) != len(order):
        return False
    previous = initial
    for (cycle, phase), event in zip(order, events):
        if (cycle, phase, previous) != (event["cycle"], event["phase"], event["start"]):
            return False
        end = event["end"]
        if phase == "tug":
            if not (end.lift > 0 and end.q == 0 and "keeper" in event and "bearing" in event):
                return False
            if end.play < previous.play-EPS or abs(
                    end.lift-event["first_catch_mm"]-(end.play-previous.play)) > EPS:
                return False
        else:
            if end.lift != (initial.lift if phase == "withdraw" else 0):
                return False
            if end.q != (initial.q if phase in ("seat", "unlock", "withdraw") else 0):
                return False
            if end.play != previous.play and not (phase == "unload" and "pushback" in event):
                return False
        previous = end
    return True


def run(s):
    contact = Contacts(s)
    sign = -1 if s.carried else 1
    free = s.body.BoundingBox().zmax + 1
    initial = state = State(free, s.stroke, 0.)
    events = []
    report = dict(sample=s.name, events=events, gauge_radius_mm=RADIUS)

    def pose(q, w, part=s.control):
        out = tab_out(q, w) if s.name == "tab" else 0.
        return s.pose(part, q, w, out)

    @cache
    def actuator(q, w):
        moved = pose(q, w)
        tag = f"q={q:g}, play={w:g}"
        clear(pose(q, w, contact.hard), contact.carrier, f"control/carrier {tag}")
        if s.axle:
            clear(moved, s.axle, f"control/axle {tag}")
        return contact.flex(q, w, moved)

    @cache
    def seat_path(q, w):
        # Mesh search from a completely free lid. Audit the original solids
        # at the measured transition, along the guide and at full separation.
        control = pose(q, w)
        pairs = [(s.lid, s.body, "lid/base"),
                 (control, s.body, "yoke/lugs") if s.carried else (s.lid, control, "lid/control")]
        if s.axle:
            pairs.append((s.lid, s.axle, "lid/axle"))
        first = {}
        for moving, fixed, name in pairs:
            onset = first_touch_offset(moving, fixed, from_side=UP)
            first[name] = onset
            heights = {0., .5, s.guide/2, s.guide, free}
            if onset is not None and onset > 0:
                heights.update([onset, max(0., onset-PROBE)])
            for h in sorted(heights, reverse=True):
                clear(offset(moving, h), fixed, f"{name} lift={h:g}")
        actuator(q, w)
        return dict(first_touch_mm=first, seat=touch(s.lid, s.body, offset(s.lid, -PROBE), "seat"))

    @cache
    def stroke(q, target, w):
        n = ceil(s.stroke/(3 if s.pivot else .5))
        values = [s.stroke*i/n for i in range(n+1)]
        if target < q:
            values.reverse()
        flex = []
        for u in values:
            clear(pose(u, w), contact.catch, f"control/keeper q={u:g}, play={w:g}")
            flex.append(actuator(u, w))
        if s.name != "tab" and max(flex) <= max(flex[0], flex[-1]) + EPS:
            raise Blocked("No detent barrier between rests")
        margin = contact.gauge(w)
        return dict(samples=len(values), flex_mm=[flex[0], max(flex), flex[-1]],
                    peak_at=values[flex.index(max(flex))], gauge_margin_mm=margin,
                    gauge_path="blocked" if margin < -EPS else "clear")

    @cache
    def tug(q, w):
        # Close only the actual lash. Then the keeper carries the control
        # along with the lid until the guide roof, rail or journal takes load.
        shoe = pose(q, w)
        h = approach(contact.catch, shoe, sign, s.guide, "keeper")
        support = s.axle if s.axle else contact.carrier
        start = pose(q, 0, contact.hard)
        travel = approach(start, support, sign, s.guide, "bearing")
        if travel < w-EPS or h+travel-w >= s.guide:
            raise Blocked("Bearing lost before retention")
        loaded = h+travel-w
        for t in (0., .5, 1.):
            play = w+t*(travel-w)
            lift = h+play-w
            actuator(q, play)
            clear(offset(s.lid, lift), s.body, f"tug lid/base lift={lift:g}")
            clear(offset(contact.catch, sign*lift), pose(q, play), "tug keeper/control")
        lock = pose(q, travel)
        keeper = touch(offset(contact.catch, sign*loaded), lock,
                       offset(contact.catch, sign*(loaded+PROBE)), "keeper/control")
        # A jam elsewhere cannot stand in for the keeper, even at the same lift.
        for xyz in contact.bearing_points(travel):
            point = cq.Vertex.makeVertex(*xyz)
            if max(point.distance(lock), point.distance(offset(contact.catch, sign*loaded))) > EPS:
                raise Blocked(f"Intended keeper missing at {xyz}")
        hard = pose(q, travel, contact.hard)
        bearing = touch(hard, support, offset(hard, sign*PROBE), "control/support")
        return State(loaded, q, travel), dict(first_catch_mm=h, keeper=keeper, bearing=bearing,
                    tab_out_mm=tab_out(q, travel) if s.name == "tab" else None)

    @cache
    def unload(q, w):
        # A two-sided receiver can push the control back as the cap comes down.
        # Otherwise retain the taken-up play. No gravity or spontaneous centring.
        target = w
        data = {}
        if volume(contact.catch, pose(q, w)) > VOL:
            target = approach(contact.catch, pose(q, 0), -sign, w+PROBE, "opposite face")
            data["pushback"] = touch(contact.catch, pose(q, target),
                                     offset(contact.catch, -sign*PROBE), "opposite face")
        actuator(q, target)
        clear(contact.catch, pose(q, target), f"reseat at play={target:g}")
        return State(0., q, target), data

    try:
        for cycle in (1, 2):
            for phase in PHASES:
                start = state
                data = {}
                if phase in ("seat", "withdraw"):
                    data = seat_path(state.q, state.play)
                    state = replace(state, lift=0. if phase == "seat" else free)
                elif phase in ("lock", "unlock"):
                    target = 0. if phase == "lock" else s.stroke
                    data = stroke(state.q, target, state.play)
                    state = replace(state, q=target)
                elif phase == "tug":
                    state, data = tug(state.q, state.play)
                else:
                    state, data = unload(state.q, state.play)
                events.append(dict(cycle=cycle, phase=phase, start=start, end=state, **data))
    except Blocked as error:
        report["blocked"] = dict(cycle=cycle, phase=phase, state=state, detail=str(error))
    report["complete_conditional_path"] = complete(events, initial)
    report["gauge"] = next((dict(cycle=e["cycle"], phase=e["phase"], margin_mm=e["gauge_margin_mm"])
                            for e in events if e.get("gauge_path") == "blocked"),
                           "clear" if report["complete_conditional_path"] else "incomplete")
    if s.name != "tab":
        report["spring_rest"] = next((
            dict(cycle=e["cycle"], phase=e["phase"], residual_mm=e["flex_mm"][-1],
                 status="full return unresolved") for e in events
            if "flex_mm" in e and e["flex_mm"][-1] > EPS),
            "relaxed shape fits" if report["complete_conditional_path"] else "incomplete")
    if s.name == "mini":
        start = contact.mini_start(initial.q, initial.play, RADIUS)
        rim = ContactSurface(s.body).touch(start, radius_mm=RADIUS, from_side=(0, 1, 0))[0]
        report["first_grip"] = dict(target_mm=start.toTuple(), rim_mm=rim.point_mm,
                                    rim_before_groove_mm=rim.offset_mm)
        report["gauge_sensitivity_mm"] = [
            dict(radius=r, depth=y, margin=contact.gauge(0., r, y))
            for r in (5., RADIUS, 8.) for y in (-.25, 0., .25)]
    if report["complete_conditional_path"]:
        # Two individually complete fresh trials are not one continuous trial.
        first = events[:len(PHASES)]
        reset = first + [dict(e, cycle=2) for e in first]
        if any(complete(trace, initial) for trace in (first, events[:-1], reset)):
            raise AssertionError(f"{s.name} accepted partial or reset evidence")
    return report


if __name__ == "__main__":
    for sample in (samples.mini(), samples.tab(), samples.wheel("short"),
                   samples.wheel("tall"), samples.yoke()):
        print(json.dumps(run(sample), default=asdict, allow_nan=False), flush=True)
    # Remove just the inward projection in memory. All the control travel
    # and seating can still succeed, but a tug must no longer find a keeper.
    tab = samples.tab()
    flat = tab.control.cut(cq.Solid.makeBox(12, 4, 8, (-6, -27, 17)))
    negative = run(replace(tab, control=flat))
    if negative.get("blocked", {}).get("phase") != "tug":
        raise AssertionError("Swivel tab without a nose did not fail the tug")
    print(json.dumps(dict(no_nose=negative["blocked"]), default=asdict, allow_nan=False))
