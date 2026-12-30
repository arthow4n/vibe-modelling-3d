"""Arc first assembly. The tilted insertion and the failed shortcut start outside.

A straight cable envelope, a flat backing, and the inert handset are gauges.
They never go on a print bed. The TPU expansion is a kinematic allowance.
"""
from dataclasses import replace

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_arc import arc as a, prints
from model.pixel_grip.openings import gauge

CONTACT = PairRequirement("Touch allowed, no through material", max_overlap_mm3=1e-5)
COLORS = dict(a.COLORS, cable="#967aba", board="#a69880", dummy="#b6a99a")


def kit(parts, name):
    group = cq.Assembly(name=name)
    for key, part in parts.items():
        group.add(part, name=key, color=cq.Color(COLORS[key]))
    return group


def room():
    """Illustrate clearance with a prescribed 6% and 2.8% opening.

    Stretch the actual uncompressed print in X and Y. This deliberately
    simple envelope does not conserve volume or predict how the lip rolls.
    """
    axes = cq.Matrix([[1.06, 0, 0, 0], [0, 1.028, 0, 0], [0, 0, 1, 0]])
    return cq.Workplane(obj=a.sleeve().val().transformGeometry(axes))


def plug():
    # A virtual housing approaching the nominal socket from USB.
    return a.invert(a.move(cq.Workplane(obj=gauge(0, 8, 14, 8, 1.4)), z=-4))


def feed(angle):
    return Join("ring", "rotor", (
        Move((0, 0, 36), 24),
        Move((0, 0, 0), 20, turn_deg=angle, axis=(1, 0, 0),
             pivot_mm=(0, a.AXIS, a.HEIGHT))))


def plan(parts, *, trial):
    name = "arc_trial" if trial else "arc_case"
    group = kit(parts, name)
    config = Configuration.explicit(group, name=name)

    def look(eye, up=(0, 1, 0)):
        return View(Camera(eye, up=up), colors=tuple((k, COLORS[k]) for k in parts))

    inside = look((.40, -.28, -1))
    outside = look((.49, -.74, 1))
    hold = "Keep the inside up over a gap. Put the finger scoop towards you."
    turn = "Match the two short lines on the outside. Drop the wide flange into its recess."
    start = "Tilt the loop about 65° to the back. Feed the bow through the wide slot towards the scoop."
    finish = "Seat both short ends under the arches. Hold them in while folding the bow towards USB."
    sheets = "Keep the plate level. Lay the smooth face towards the dummy and fit the tongue into the scoop."
    steps = dict(
        wheel=AssemblyStep(
            Join("rotor", "plate", (Move((0, 0, 20), 12),)),
            inside, "Seat the swivel", hold+" "+turn,
            cues=("Inside up over a gap. Drop the disc in from behind. Match the lines on the outside.",)),
        hoop=AssemblyStep(
            feed(a.INSERT), look((.94, -.24, -.55)), "Feed the bow first",
            start+" "+finish, cues=(start, finish), fade="fixed",
            fit_note="Upright blocks the bow. Change the tilt. Do not bend the arms together."),
        cover=AssemblyStep(
            Join("shield", "plate", (Move((0, 0, 17), 10),)),
            inside, "Cover both pivots", sheets+" Press lightly. Stop if it rocks.",
            cues=("Fit the thin tongue in the scoop. Hold the smooth sheet flat over both pivots.",)))
    if trial:
        steps["board"] = AssemblyStep(
            Join("board", "plate", (Move((0, 0, 14), 8),)), inside,
            "Back the test piece", "Press a flat, rigid scrap against the sheet. Hold the frame down throughout. No load.")
        steps = {"trial-"+key: step for key, step in steps.items()}
    else:
        stock = dict(parts, sleeve=room())
        stretched = Configuration.explicit(kit(stock, "stretched"), name="stretched")
        steps["dummy"] = AssemblyStep(
            Join("dummy", "plate", (Move((0, 0, 21), 14),)), inside,
            "Place a dummy", "Keep the stack together over padding. Lower the camera end into the window. No real phone.",
            fade="moving")
        steps["wrap"] = AssemblyStep(
            Join("sleeve", "plate", (Move((0, 0, -32), 20),)), outside,
            "Roll on the soft rim",
            "Hold the dummy against the plate. Match the camera opening. Ease the TPU over the corners one at a time.",
            cues=("Hold the stack. Roll TPU over the corners. The opening is assumed. The force is unknown.",),
            as_inserted=stretched,
            forming="Release the lip all round. Check eight side pads and four front seats. Stop for whitening, gaps or a bent back.")
        steps["port"] = AssemblyStep(
            Join("cable", "plate", (Move((0, 18, 0), 9),)), look((.50, -1, .34), up=(0, 0, 1)),
            "Check USB clearance", "The purple box is a virtual 14 × 8 mm plug housing. Leave the low edge clear. No cable required.")
    note = ("Hold the scrap flat. Lift, turn and fold gently. No weight on the sample."
            if trial else "Support the dummy. Check the screen lip, buttons and camera rim before moving the ring.")
    title = "Arc · "+("PETG test" if trial else "Pixel 11 Pro XL")

    def make(sequence, control=None):
        return assembly_inspections(
            config, sequence, title=title, requirement=CONTACT, trial_of=control,
            overview=("Four PETG prints and flat scrap. Keep the inside up." if trial else
                      "Four PETG prints and one TPU rim. Use an inert dummy over padding."),
            assumptions=("Unprinted. Hold each part until backed. No strength or fit claim. "+
                         ("The grey board is flat scrap." if trial else
                          "TPU opening and compression are assumed. The plug is a virtual gauge.")),
            finish_camera=outside.camera, finish_note=note)

    checks = make(steps)
    if not trial:
        wrong = replace(steps["hoop"], join=feed(90-a.PITCH), title="Why tilt the loop?",
                        instruction="An upright push hits the centre of the swivel. Withdraw the bow and lean it towards USB.")
        checks.update(make(dict(steps, hoop=wrong), "hoop"))
    return group, checks


def build():
    parts = a.installed()
    trial = {key: parts[key] for key in ("ring", "rotor", "shield")}
    trial["plate"] = prints.sample(parts["plate"])
    trial["board"] = a.rounded(68., -82., 6., -4., 0., 4.)
    case, checks = plan(dict(parts, cable=plug()), trial=False)
    checks.update(plan(trial, trial=True)[1])
    return case, checks


result, inspections = build()
