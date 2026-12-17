"""Keep user goals separate from CAD screens and physical trials."""
from functools import partial
from pathlib import Path
from product_verification import (Plan, Question, UserRequirement, UserSource,
                                  assertion_check, cli, protect_recorded_intent)
from model.pixel_11_pro_xl_case import check_fit as checks, check_supported as supported, shell

INTENT = (
    ("fit", "Grip the phone more securely in TPU while keeping it removable."),
    ("access", "Keep ports accessible and buttons protected."),
    ("camera", "Protect the camera on a table and leave the optics usable."),
    ("mount", "Capture the ring by an inside flange and remove it as one unit for magnetic access."),
    ("bearing", "Make the connection area of the ring and case much bigger."),
    ("motion", "Print a PETG finger ring that unfolds and spins around the module centre."),
)
REQ = tuple(UserRequirement(k, t, UserSource("README.md#owner-brief", t)) for k, t in INTENT)


def make_plan(variant):
    if variant not in ("V4", "V4S"):
        raise ValueError(variant)
    protect_recorded_intent(Path(__file__).parent, REQ)
    scope = dict(design=variant, configuration="Nominal STEP and prescribed local passage envelopes")
    runs, questions = [], []
    groups = (
        ("fit", checks.seating, "Assembled clearance, rim and four local stops", "Corner recovery and retention"),
        ("access", checks.controls, "Aligned end gauges and covered key locations", "Roof sag, plug access, key force and return"),
        ("camera", checks.optics, "Tilt screen and nominal parked cone", "Guard seating, table clearance, flash and wide angle"),
        ("mount", checks.mounting, "Flange contacts and upright removal", "Peel, pocket handling and magnetic fit"),
        ("bearing", checks.bearing, "Larger flat contact and sector stops under tilt", "Off-axis retention and wear"),
        ("motion", checks.motion, "Pin capture, folding and swivel clearance", "Assembly, play, torque and wear"),
    )
    body = supported.body if variant == "V4S" else checks.body
    bore = supported.ports.BORE if variant == "V4S" else shell.fit.BORE
    if variant == "V4S":
        groups += (
            ("bearing", supported.limits, "Threading limits, finger gauge and area gain", "Finger fit, snagging and peel"),
            ("access", supported.release, "Clip points, outward escape, trial and baseline match", "Clip access, fusion and sag"),
            ("access", supported.actuation, "Separate contact lands, gaps and matched coupons", "Click, release and crosstalk"),
        )
    for key, run, criterion, trial in groups:
        if run == checks.controls:
            check = partial(run, body, supported.ports.SKIN if variant == "V4S" else shell.SKIN)
        elif run == checks.mounting:
            check = partial(run, body, bore, 16.4 if variant == "V4S" else 17.5)
        elif run == checks.bearing:
            check = partial(run, body, bore)
        elif run in (supported.release, supported.actuation, supported.limits):
            check = run
        else:
            check = partial(run, body)
        questions.append(Question(run.__name__, key, criterion, mode="CAD"))
        runs.append(assertion_check(variant.lower()+"."+run.__name__, ((key,run.__name__),), check, run.__module__.split(".")[-1]+".py", scope))
        questions.append(Question(run.__name__+"_trial" if check is run else "trial", key, trial, mode="physical"))
    return Plan(variant, REQ, scope, tuple(runs), questions=tuple(questions))


if __name__ == "__main__":
    raise SystemExit(cli(make_plan, ("V4", "V4S")))
