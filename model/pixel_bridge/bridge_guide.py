"""Bridge first assembly. The tilted insertion and the failed shortcut start outside.

A straight cable envelope and an inert handset are gauges.
They never go on a print bed. The TPU expansion is a kinematic allowance.
"""
from dataclasses import replace

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_bridge import bridge as a
from model.pixel_grip.openings import gauge

CONTACT = PairRequirement("Touch allowed, no through material", max_overlap_mm3=1e-5)
COLORS = dict(a.COLORS, cable="#967aba", dummy="#b6a99a")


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


def build():
    parts = dict(a.installed(), cable=plug())
    group = kit(parts, "bridge_case")
    config = Configuration.explicit(group, name="bridge_case")

    def look(eye, up=(0, 1, 0)):
        return View(Camera(eye, up=up), colors=tuple((k, COLORS[k]) for k in parts))

    inside = look((.40, -.28, -1))
    outside = look((.49, -.74, 1))
    stock = dict(parts, sleeve=room())
    stretched = Configuration.explicit(kit(stock, "stretched"), name="stretched")
    start = "Tilt the loop about 64° to the plate. Feed the bow through the wide slot towards the scoop."
    finish = "Seat both short ends under the arches. Hold them in while folding onto the two small stops."
    steps = dict(
        wheel=AssemblyStep(
            Join("rotor", "plate", (Move((0, 0, 20), 12),)),
            inside, "Seat the swivel",
            "Inside up over a gap. Put the scoop towards you. Align the two open ends and drop the rotor in from behind.",
            cues=("Lay the outer plate pads down over a gap. Match the two U-shaped openings.",)),
        hoop=AssemblyStep(
            feed(a.INSERT), look((.94, -.24, -.55)), "Feed the bow first",
            start+" "+finish, cues=(start, finish), fade="fixed",
            fit_note="Upright blocks the bow. Change the tilt. Do not bend the arms together."),
        cover=AssemblyStep(
            Join("shield", "plate", (Move((0, 0, 17), 10),)),
            inside, "Close both pivots",
            "Put the pocket over the flange. The uninterrupted smooth face goes against the dummy. Stop if it rocks.",
            cues=("Lower the inner back onto the flange. Keep the smooth face up.",)),
        dummy=AssemblyStep(
            Join("dummy", "plate", (Move((0, 0, 21), 14),)), inside,
            "Place a dummy", "Keep the stack together over padding. Lower the camera end into the window. No real phone.",
            fade="moving"),
        wrap=AssemblyStep(
            Join("sleeve", "plate", (Move((0, 0, -32), 20),)), outside,
            "Roll on the soft rim",
            "Hold the dummy against the plate. Match the camera opening. Ease the TPU over the corners one at a time.",
            cues=("Hold the stack. Roll TPU over the corners. The opening is assumed. The force is unknown.",),
            as_inserted=stretched,
            forming="Release the lip all round. Check eight side pads and four front seats. Stop for whitening or gaps."),
        port=AssemblyStep(
            Join("cable", "plate", (Move((0, 18, 0), 9),)), look((.50, -1, .34), up=(0, 0, 1)),
            "Check USB clearance", "The purple box is a virtual 14 × 8 mm plug housing. Leave the low edge clear."))

    def make(sequence, control=None):
        return assembly_inspections(
            config, sequence, title="Bridge · Pixel 11 Pro XL", requirement=CONTACT, trial_of=control,
            overview="Four PETG prints and one TPU rim. Use an inert dummy over padding.",
            assumptions="Unprinted. Hold each part until backed. TPU opening and compression are assumed.",
            finish_camera=outside.camera,
            finish_note="Remove the plug gauge. Support the dummy. Check the screen, buttons, camera and rim.")

    checks = make(steps)
    wrong = replace(steps["hoop"], join=feed(90-a.PITCH), title="Why tilt the loop?",
                    instruction="An upright push hits the centre of the swivel. Withdraw the bow and lean it towards USB.")
    checks.update(make(dict(steps, hoop=wrong), "hoop"))
    return group, checks


result, inspections = build()
