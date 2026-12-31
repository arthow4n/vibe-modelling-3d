"""Keep user goals separate from CAD screens and physical trials."""
from functools import partial
from pathlib import Path
from product_verification import (Plan, Question, UserRequirement, UserSource,
                                  assertion_check, cli, protect_recorded_intent)
from model.pixel_11_pro_xl_case import check_covered as skirt, check_bayonet as axial, check_quarter as quarter, check_captive as captive, check_key as keyed, check_indexed as indexed, check_slide as slide, check_fit as checks, check_supported as supported, shell

VARIANTS = ("V4", "V4S", "V4C", "V5", "V6", "V7", "V8", "V9", "V10")
INTENT = (
    ("cover", "Cover the opening with a wider stationary removable flange and keep lint out while increasing lug engagement."),
    ("axial", "Use axial insertion and lift with broad opposed captive lugs on an independent rotary control and a passive flat case."),
    ("lug", "Slide a flat rectangular base along passive rails, with one captive rotary lug independent of the finger ring as the only lock."),
    ("effort", "Make unlocking deliberate and shrink and lower the swivel host while retaining independent rotation."),
    ("flat", "Leave a flush accessory contact face under the camera with the whole module removed."),
    ("selector", "Turn a flat-sided base independently of the swivel, then pull along a short track without a button."),
    ("outside", "Remove the complete ring from outside without tools while the phone stays in the case."),
    ("captive", "Keep the hoop mechanically captive at the hinge and the swivel captured in the installed case."),
    ("fit", "Grip the phone more securely in TPU while keeping it removable."),
    ("access", "Keep ports accessible and buttons protected."),
    ("camera", "Protect the camera on a table and leave the optics usable."),
    ("mount", "Capture the ring by an inside flange and remove it as one unit for magnetic access."),
    ("bearing", "Make the connection area of the ring and case much bigger."),
    ("motion", "Print a PETG finger ring that unfolds and spins around the module centre."),
)
REQ = tuple(UserRequirement(k, t, UserSource("README.md#owner-brief", t)) for k, t in INTENT)


def make_plan(variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    protect_recorded_intent(Path(__file__).parent, REQ)
    scope = dict(design=variant, configuration="Nominal STEP and prescribed local passage envelopes")
    runs, questions = [], []
    if variant in ("V5","V6","V7","V8","V9","V10"):
        groups = (
            ("fit", slide.registration, "Stops and loading path", "Corner recovery after scalloping"),
            ("access", slide.controls, "Gauge clearance and retained V4S controls and mic", "Acoustics and key feel"),
            ("camera", slide.camera, "Tighter guard, shifted optical envelope and parked ring", "Bar fit and flare"),
            ("bearing", slide.foundation, "Keyed plate and peel stops", "Local TPU stretch and tear"),
            ("motion", slide.rotation, "Hinge inheritance, race capture and rotation", "Bridge sag and free play"),
            ("captive", slide.locks, "Both gates, lift, yaw and tilt stops", "Single catch hold and snag response"),
            ("mount", slide.outside, "Captured carrier release path", "Reseating, wear and magnetic access"),
            ("outside", slide.outside, "Dual press, slide and lift", "Reach, squeeze force and jamming"),
        )
        if variant in ("V6","V7"):
            keyway = indexed.test if variant == "V7" else keyed.v6
            groups = (
                ("fit", keyway.registration, "Stops, seating path and handset clearance", "Retention and pressure marks"),
                ("access", keyway.controls, "Unchanged ports, buttons and gauges", "Audio and presses"),
                ("camera", keyway.camera, "V5 guard and optical envelope", "Flash, view and fit"),
                ("flat", keyway.marks, "Bare surface and accessory support", "Rocking and charging"),
                ("bearing", keyway.bearing, "Measured contact at both keyed ears", "TPU peel and wear"),
                ("captive", keyway.capture, "Direct and oblique mechanical stops", "Snags and load response"),
                ("motion", keyway.swivel, "Continuous race and inherited hinge", "Swivel drag and folding feel"),
                ("selector", keyway.release, "Independent turn and aligned travel", "Detent effort and selector grip"),
                ("mount", keyway.release, "Inside ears and complete removal", "Magnetic accessory fit"),
                ("outside", keyway.release, "Exterior release with phone seated", "Reach, jamming and reseating"),
            )
        if variant == "V7":
            groups += (("effort", indexed.contacts, "Reduced height and paired engagement with clearance loss", "Unlock effort and inadvertent release"),)
        if variant == "V8":
            # The earlier selector action is superseded. Preserve its provenance.
            groups = (
                ("fit", quarter.registration, "Handset stops, clearance and matching trial", "TPU recovery and phone contact"),
                ("access", quarter.controls, "Ports, microphone and protected keys", "Acoustics and tactile return"),
                ("camera", quarter.camera, "Guard registration and parked cone", "Optics and table tilt"),
                ("flat", quarter.marks, "Planar support patches below camera", "Accessory rocking"),
                ("bearing", quarter.rails, "Independent broad rails, peel and tilt", "Shelf deformation and durability"),
                ("motion", quarter.swivel, "Hoop fold and swivel independent of the dial", "Bearing feel and jamming"),
                ("captive", quarter.rotary, "Dial capture, arc and end stops", "Pinching and unintended dial rotation"),
                ("lug", quarter.lock, "Lug alone obstructs the exit", "Back-driving and ledge wear"),
                ("mount", quarter.release, "Complete cartridge clears opening", "Practical seating and accessory use"),
                ("outside", quarter.release, "Reversible straight slide and lift", "Grip and access"),
                ("effort", quarter.rotary, "Independent deliberate turn without preload", "Ease of dial operation and drift"),
            )
        if variant == "V9":
            # The earlier selector action is superseded. Preserve its provenance.
            groups = (
                ("fit", axial.registration, "Handset stops, clearance and matching trial", "TPU recovery and phone contact"),
                ("access", axial.controls, "Ports, microphone and protected keys", "Acoustics and tactile return"),
                ("camera", axial.camera, "Guard registration and parked cone", "Optics and table tilt"),
                ("flat", axial.flat, "Planar support patches below camera", "Accessory rocking"),
                ("bearing", axial.bearing, "Four seats, peel and tilt", "Shelf deformation and durability"),
                ("motion", axial.swivel, "Hoop fold and swivel independent of the dial", "Bearing feel and jamming"),
                ("captive", axial.rotary, "Dial capture, arc and end stops", "Pinching and unintended dial rotation"),
                ("axial", axial.lock, "Seated stops and partial-turn capture", "Back-driving and ledge wear"),
                ("mount", axial.release, "Complete cartridge clears opening", "Practical seating and accessory use"),
                ("outside", axial.release, "Reversible axial insertion and lift", "Grip and access"),
                ("effort", axial.rotary, "Independent deliberate turn without preload", "Ease of dial operation and drift"),
            )
        if variant == "V10":
            # The earlier selector action is superseded. Preserve its provenance.
            groups = (
                ("cover", skirt.flange, "Continuous lip, collar clearance and shoe removal", "Lint, drag and support release"),
                ("fit", skirt.registration, "Handset stops, clearance and matching trial", "TPU recovery and phone contact"),
                ("access", skirt.controls, "Ports, microphone and protected keys", "Acoustics and tactile return"),
                ("camera", skirt.camera, "Guard registration and parked cone", "Optics and table tilt"),
                ("flat", skirt.flat, "Planar support patches below camera", "Accessory rocking"),
                ("bearing", skirt.bearing, "Four seats, peel and tilt", "Shelf deformation and durability"),
                ("motion", skirt.swivel, "Hoop fold and swivel independent of the dial", "Bearing feel and jamming"),
                ("captive", skirt.rotary, "Dial capture, arc and end stops", "Pinching and unintended dial rotation"),
                ("axial", skirt.lock, "Seated stops and partial-turn capture", "Back-driving and ledge wear"),
                ("mount", skirt.release, "Complete cartridge clears opening", "Practical seating and accessory use"),
                ("outside", skirt.release, "Reversible axial insertion and lift", "Grip and access"),
                ("effort", skirt.rotary, "Independent deliberate turn without preload", "Ease of dial operation and drift"),
            )
        for key, run, criterion, trial in groups:
            questions.append(Question(run.__name__, key, criterion, mode="CAD"))
            questions.append(Question("trial", key, trial, mode="physical"))
        for run in dict.fromkeys(g[1] for g in groups):
            targets = tuple((key,run.__name__) for key,f,_,_ in groups if f == run)
            # V5 returns its checked contact area for the standalone study.
            check = run
            if run is slide.foundation:
                def check():
                    if type(slide.foundation()) is not float:
                        raise TypeError("Expected the V5 contact area in mm²")
            runs.append(assertion_check(variant.lower()+"."+run.__name__, targets, check, run.__module__.split(".")[-1]+".py", scope))
        return Plan(variant, REQ, scope, tuple(runs), questions=tuple(questions))
    pip = variant == "V4C"
    supported_shell = variant != "V4"
    groups = (
        ("fit", checks.seating, "Assembled clearance, rim and four local stops", "Corner recovery and retention"),
        ("access", checks.controls, "Aligned end gauges and covered key locations", "Roof sag, plug access, key force and return"),
        ("camera", checks.optics, "Tilt screen and nominal parked cone", "Guard seating, table clearance, flash and wide angle"),
        ("mount", captive.passage if pip else checks.mounting, "Flange contacts and upright removal", "Peel, pocket handling and magnetic fit"),
        ("bearing", checks.bearing, "Larger flat contact and sector stops under tilt", "Off-axis retention and wear"),
        ("motion", captive.capture if pip else checks.motion, "Hinge capture, folding and swivel clearance", "Assembly, play, torque and wear"),
    )
    body = captive.body if pip else supported.body if supported_shell else checks.body
    bore = supported.ports.BORE if supported_shell else shell.fit.BORE
    if pip:
        groups += (
            ("captive", captive.lock, "Unbroken axle and two closed eyes behind the seated flange",
             "Fracture, pull-through or release under angled pulls"),
        )
    elif supported_shell:
        groups += (("bearing", supported.limits, "Threading limits, finger gauge and area gain", "Finger fit, snagging and peel"),)
    if supported_shell:
        groups += (
            ("access", supported.release, "Clip points, outward escape, trial and baseline match", "Clip access, fusion and sag"),
            ("access", supported.actuation, "Separate contact lands, gaps and matched coupons", "Click, release and crosstalk"),
        )
    for key, run, criterion, trial in groups:
        if run == checks.controls:
            check = partial(run, body, supported.ports.SKIN if supported_shell else shell.SKIN)
        elif run == checks.mounting:
            check = partial(run, body, bore, 16.4 if supported_shell else 17.5)
        elif run == checks.bearing:
            check = partial(run, body, bore)
        elif run in (captive.passage, captive.capture, captive.lock, supported.release, supported.actuation, supported.limits):
            check = run
        else:
            check = partial(run, body)
        questions.append(Question(run.__name__, key, criterion, mode="CAD"))
        runs.append(assertion_check(variant.lower()+"."+run.__name__, ((key,run.__name__),), check, run.__module__.split(".")[-1]+".py", scope))
        questions.append(Question(run.__name__+"_trial" if check is run else "trial", key, trial, mode="physical"))
    return Plan(variant, REQ, scope, tuple(runs), questions=tuple(questions))


if __name__ == "__main__":
    raise SystemExit(cli(make_plan, VARIANTS))
