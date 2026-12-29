"""M1 joint rings only. Require the two historical objects in the local repository."""
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import cadquery as cq
from scipy.optimize import brentq

from assembly_geometry import ContactSurface, first_touch_offset
from contact import RADIUS
from samples import roll
from trial import EPS, PROBE, UP, VOL, Blocked, approach, clear, offset, touch

# Revision, shape source, as-exported plate. Do not mix the two generations.
PINS = (
    ("733b92f88c896f90b3b43bb30fd24d60e351c1e1",
     "53428c1005c69e73e02c9fdbb444ea1ef3624a643a5f54c28d28e74e598f5a68",
     "b8e5064f9d36087a3de232917da09eb2d525967f030b75510b001ced6a70ca7f"),
    ("001b739103ad6678e29acc53c1e6e0cb845441fe",
     "aa0098f781703c712ac61cc70ffc94cdfaf0f6deacd772b8e73c669df77dbfa5",
     "47f1cdb1eea0fb03929bc6a892a29a716bfdf499939677577383a0939a8f06ae"),
)


def original(rev, source, plate):
    with TemporaryDirectory() as tmp:
        for name, digest in (("m1_design.py", source), ("m1_joint_test.step", plate)):
            data = check_output(["git", "show", f"{rev}:model/dental_travel_case/{name}"])
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"{rev} {name} has changed")
            (Path(tmp)/name).write_bytes(data)
        spec = spec_from_file_location("m1_design", Path(tmp)/"m1_design.py")
        model = module_from_spec(spec)
        spec.loader.exec_module(model)
        body, cap = cq.importers.importStep(str(Path(tmp)/"m1_joint_test.step")).solids().vals()
    d = model.D
    return model, offset(body, d.beam_root-12), roll(cap.translate((-112, 0, -d.seam-30)), 180)


def run(pin):
    m, body, cap = original(*pin)
    d = m.D
    root = d.beam_root+1
    a = d.press_z-root
    gain = (3*(d.beam_tip-root)-a)/(2*a)
    press = d.release/gain
    axis, aim = (((0, 1, 0), (d.catch_x, 0, d.press_z)) if hasattr(d, "catch_x")
                 else ((-1, 0, 0), (0, d.catch_y, d.press_z)))

    def region(low, high):
        return m.box(0, 0, (low+high)/2, d.width+2, d.depth+2, high-low).val()

    fixed = m.body_fixed(d).val().intersect(region(d.beam_root-12, d.seam+d.lap))
    span = region(root, d.beam_tip+1)  # exclude only the fixed attachment stub

    @cache
    def leaves(u):
        blade = m.tongue(d, u*gain)
        pair = blade.val(), m.mirrored(blade, -1).val()
        for i, leaf in enumerate(pair):
            clear(leaf.intersect(span), fixed, f"leaf {i}/liner at {u:g}")
            clear(leaf, cap, f"leaf {i}/seated cap at {u:g}")
            # A zero-radius input must still have a straight line to the beam.
            origin, direction = cq.Vector(*aim), cq.Vector(*axis).multiply((-1)**i)
            ray = cq.Edge.makeLine(origin+direction.multiply(d.width),
                                   origin+direction.multiply(d.beam_outer-u-d.beam_thickness/2))
            if ray.distance(leaf) > EPS or min(ray.distance(fixed), ray.distance(cap)) <= EPS:
                raise Blocked(f"No point access to leaf {i} at {u:g}")
        return pair

    rebuilt = fixed.fuse(*leaves(0.))
    if not all(s.isValid() for s in (cap, body, rebuilt)) or max(
            body.cut(rebuilt).Volume(), rebuilt.cut(body).Volume()) > VOL:
        raise ValueError("Relaxed model differs from joint plate")

    # First obstruction along the specified approach, including a seated cap.
    def hit(part, i):
        direction = tuple((-1)**i*x for x in axis)
        return ContactSurface(part).touch(aim, radius_mm=RADIUS, from_side=direction)

    rims = [max(hit(fixed, i)+hit(cap, i), key=lambda h: h.offset_mm) for i in (0, 1)]

    @cache
    def margin(u):
        return min(hit(leaf, i)[0].offset_mm-rims[i].offset_mm
                   for i, leaf in enumerate(leaves(u)))

    @cache
    def catch(i, u):
        leaf = leaves(u)[i]
        h = approach(cap, leaf, 1, d.lap, f"catch {i}")
        clear(offset(cap, h), fixed, "rim/guide on tug")
        witness = touch(offset(cap, h), leaf, offset(cap, h+PROBE), f"pocket/hook {i}")
        if abs(witness["point_mm"][2]-d.hook_bottom) > EPS:
            raise Blocked(f"Unexpected stop away from hook {i} at {h:g}")
        return dict(lift_mm=h, **witness)

    @cache
    def clear_lift(h, u):
        moved = offset(cap, h)
        for part, name in zip((fixed, *leaves(u)), ("guide", "catch 0", "catch 1")):
            clear(moved, part, f"cap/{name} at lift {h:g}, press {u:g}")

    # Only the pinch and straight pull are driven. Relax the springs down
    # the energy gradient, checking the same free path to their neutral shape.
    free = d.lap+1
    h, u = free, 0.
    trace = []
    report = dict(revision=pin[0], events=trace, point_press_mm=press,
                  ideal_N_per_leaf=[E*d.beam_width*d.beam_thickness**3*press/(4*a**3)
                                    for E in (800, 2200)])
    steps = [press*(j/6) for j in range(7)]
    heights = {0., .1, .2, .4, .6, 1., 2., 4., 6., 9., d.lap, free}
    for part in (fixed, *leaves(press)):
        onset = first_touch_offset(cap, part, from_side=UP)
        if onset is not None and 0 < onset < free:
            heights.update((onset, max(0., onset-PROBE)))
    try:
        for n in (1, 2):
            for phase in ("pinch", "seat", "relax", "tug", "unload", "pinch", "withdraw", "relax"):
                event = dict(cycle=n, phase=phase, start_mm=(h, u))
                if phase in ("pinch", "relax"):
                    path = steps if phase == "pinch" else steps[::-1]
                    if u != path[0]:
                        raise AssertionError("Discontinuous pinch")
                    for target in path:
                        clear_lift(h, target)
                        u = target
                elif phase == "tug":
                    event["contacts"] = [catch(i, u) for i in (0, 1)]
                    h = min(c["lift_mm"] for c in event["contacts"])
                    clear_lift(h, u)
                elif phase == "unload":
                    clear_lift(0., u)
                    h = 0.
                else:
                    for z in sorted(heights, reverse=phase == "seat"):
                        clear_lift(z, u)
                        h = z
                    if phase == "seat":
                        event["seat"] = touch(cap, fixed, offset(cap, -PROBE), "cap/body")
                trace.append(dict(event, end_mm=(h, u)))
        # At a one-sided pinch the pressed side must clear and only the
        # omitted side may hold. Interchange them without changing the guide.
        phase = "one-sided release"
        report["omitted_press"] = [catch(i, 0.) for i in (0, 1)]
        for i, stop in enumerate(report["omitted_press"]):
            clear(offset(cap, stop["lift_mm"]+PROBE), leaves(press)[1-i], "pressed hook")
    except Blocked as error:
        report["blocked"] = dict(cycle=n, phase=phase, state_mm=(h, u), detail=str(error))
        return report

    if len(trace) != 16 or (h, u) != (free, 0.) or any(
            prev["end_mm"] != cur["start_mm"] for prev, cur in zip(trace, trace[1:])):
        raise AssertionError("Incomplete joint cycles")

    gaps = [margin(x) for x in steps]
    if any(b >= a for a, b in zip(gaps, gaps[1:])):
        raise ArithmeticError("Recheck approach along non-monotone contact")
    gauge = report["gauge"] = dict(radius_mm=RADIUS, rim_mm=[p.point_mm for p in rims],
                                    axial_margin_mm=gaps)
    if gaps[-1] < -EPS:
        limit = 0. if gaps[0] <= 0 else brentq(margin, 0., press, xtol=1e-6)
        gauge.update(phase="pinch", cycle=1, reachable_press_mm=limit,
                     still_held=[catch(i, limit) for i in (0, 1)])
    return report


if __name__ == "__main__":
    for pin in PINS:
        print(json.dumps(run(pin), allow_nan=False), flush=True)
