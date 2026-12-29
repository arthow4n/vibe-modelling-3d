"""Front opening. Rigid band in the main route, prescribed widening in the trial."""
from math import cos, radians, sin

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.dental_pods import items
from model.dental_wrap import case as c


def parts(widen=0.):
    return {
        "back": c.upright(True), "face": c.upright(False),
        "heel": c.installed(), "band": c.worn(widen),
        "brush": items.brush().translate((*c.BRUSH, c.BASE)),
        "tube": items.paste().rotate(c.O, c.X, 180).translate((*c.PASTE, c.BASE+items.TUBE_LENGTH)),
    }


def arrangement(widen):
    group = cq.Assembly(name="wrap")
    for name, solid in parts(widen).items():
        group.add(solid, name=name)
    return group


result = arrangement(0.)
colors = (("back", "#305e51"), ("face", "#70a48e"), ("heel", "#bd6947"),
          ("band", "#ec9944"), ("tube", "#efbd68"), ("brush", "#fffbea"))
front = View(Camera((-.4, -1, .52)), colors=colors)
over = View(Camera((.64, -1, .84)), colors=colors)
profile = View(Camera((1, -.62, .31)), colors=colors)


def seat_brush():
    # Let the head pass in FRONT of the back's crown while the butt
    # enters the heel. At the end, square up 1.5 mm off the soft floor.
    angle = 5.
    a = radians(angle)
    return AssemblyStep(Join("brush", "heel", (
        Move((0, 60, 0), 8),
        Move((0, 28*sin(a), -28*cos(a)), 14),
        Move((0, 0, 0), 6, turn_deg=-angle, axis=c.X, pivot_mm=(*c.BRUSH, c.BASE+8.)),
        Move((0, 0, -1.5), 3))), profile, "Keep the head attached",
        "Point the bristles towards you. Tip the head out slightly as you enter the soft cup. "
        "Straighten the brush under the top edge and seat the handle.",
        cues=("Bristles towards you. Aim the handle into the right cup.",
              "Keep the head just in front of the top edge as you lower the handle.",
              "Swing the head under the edge.", "Rest the handle on the soft floor."), fade="fixed")


def plan(spread):
    heel = AssemblyStep(Join("heel", "back", (Move((0, 57, 0), 10),)), over,
        "Set in the soft heel", "Tip the back into your palm. Slide the heel onto the bottom lip. "
        "The round socket goes on the tall side.")
    tube = AssemblyStep(Join("tube", "heel", (Move((0, 60, 0), 8), Move((0, 0, -17), 10))),
        front, "Pack the tube cap up", "Set the flat end of the tube between the soft fins. "
        "Check the cap is tight. Keep the case tipped back.",
        cues=("Cap up. Hold the flat seal above the fins.", "Slide the seal between the fins."))
    face = AssemblyStep(Join("face", "back", (Move((0, 55, 0), 7), Move((0, 8, 0), 8))),
        profile, "Cover the front", "Keep both items in the back. Bring the face straight in. "
        "Check the rim all around before fitting the band.", fade="moving",
        cues=("Bring the whole face in straight.", "Close the rim all around. Keep the halves together."))
    band = AssemblyStep(Join("band", "face", (
        Move((0, 0, -108), 10), Move((0, 0, -30), 24))), front,
        "Allow 1.3 mm each side" if spread else "Ease the band over the stops",
        ("Here the band is held 2.6 mm wider for the whole slide. The effort is unknown." if spread else
         "Wide edge up. Push the band down from the narrow end. It has to stretch over the first "
         "pair of bumps. Settle it between the pairs. Stop if it jams."),
        cues=("Wide edge up. Slide down from the narrow end.",
              "Hold the sides out 1.3 mm each." if spread else "Ease past the first bumps. Let the band relax."),
        fit_note="Rigid band catches. Allow about 1 mm of give on each side.")
    packed = Configuration.explicit(arrangement(1.3) if spread else result,
                                    name="widened" if spread else "packed")
    return assembly_inspections(packed, dict(heel=heel, brush=seat_brush(), tube=tube, face=face, band=band),
        title="Front-opening travel case for an electric toothbrush and toothpaste",
        overview="Slide off one broad band and lift the whole front away. Keep the case tipped back.",
        assumptions="Unprinted. Four printed pieces. The brush and tube are size guides. "
        "Keep the back supported. The band needs a real stretch test.",
        requirement=PairRequirement("Rigid insertion including the stops", max_overlap_mm3=.001),
        trial_of="band" if spread else None,
        finish_camera=Camera((.49, -1, .32)),
        finish_note="Keep both halves together. Push the wide edge up. Tip the back into your palm before lifting the face.")


inspections = {**plan(False), **plan(True)}
