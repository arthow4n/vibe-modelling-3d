"""Keep user goals separate from CAD screens and physical trials."""
from pathlib import Path
from product_verification import (Plan, Question, UserRequirement, UserSource,
                                  assertion_check, cli, protect_recorded_intent)
from model.pixel_11_pro_xl_case import check_fit as checks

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
    if variant != "V4":
        raise ValueError(variant)
    protect_recorded_intent(Path(__file__).parent, REQ)
    scope = dict(design=variant, configuration="Nominal STEP and prescribed local passage envelopes")
    runs, questions = [], []
    for key, run, criterion, trial in (
        ("fit", checks.seating, "Assembled clearance, rim and four local stops", "Corner recovery and retention"),
        ("access", checks.controls, "Aligned end gauges and covered key locations", "Roof sag, plug access, key force and return"),
        ("camera", checks.optics, "Tilt screen and nominal parked cone", "Guard seating, table clearance, flash and wide angle"),
        ("mount", checks.mounting, "Flange contacts and upright removal", "Peel, pocket handling and magnetic fit"),
        ("bearing", checks.bearing, "Larger flat contact and sector stops under tilt", "Off-axis retention and wear"),
        ("motion", checks.motion, "Pin capture, folding and swivel clearance", "Assembly, play, torque and wear"),
    ):
        questions.append(Question(run.__name__, key, criterion, mode="CAD"))
        runs.append(assertion_check("v4."+run.__name__, ((key,run.__name__),), run, "check_fit.py", scope))
        questions.append(Question("trial", key, trial, mode="physical"))
    return Plan(variant, REQ, scope, tuple(runs), questions=tuple(questions))


if __name__ == "__main__":
    raise SystemExit(cli(make_plan, ("V4",)))
