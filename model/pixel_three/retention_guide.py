"""Install Glide R3 from loose parts. Each joint starts outside its receiving unit.

The coupon is a crop of the camera corner. Both guides use the same hardware,
seats, thread pitch and approach directions. Helpers and hands are omitted.
"""
from dataclasses import replace

from assembly_geometry import Configuration, Join, Move
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_three import assembly, assembly_guide as earlier, retention as r, steel

REAR = ("ml", "mr", "tr", "bl", "tl", "br")
FRONT = ("tr", "bl", "tl", "br")
PLACE = dict(tr="top right", tl="top left", bl="bottom left", br="bottom right",
             ml="middle left", mr="middle right")


def screw_path(key, *, front, sample):
    """Stop the straight approach at first thread entry. Follow M2 × 0.4."""
    if front:
        x, y = r.corner_axis(key)
        x, y = x*r.CORNER_R + (r.X if x>0 else -r.X), y*r.CORNER_R + (r.Y if y>0 else -r.Y)
        travel = r.RIM_SEAT + 10 - r.CORNER_SEAT
        approach = 22.
    else:
        x, y = r.FASTENERS[key]
        travel = r.c.BACK - 3 - r.BACK_SEAT
        approach = -14. if sample else -42.
    angle = 360*travel/.4
    return (Move((0, 0, approach-travel), 10),
            Move((0, 0, travel), round(abs(angle)/90), turn_deg=angle,
                 axis=(0, 0, 1), pivot_mm=(x, y, 0)))


def plan(parts, grip, *, sample):
    palette = dict(earlier.COLORS, tray="#405965", rim="#637789",
                   rest="#cb874a", shield="#75b9ad", ring="#bad7ae",
                   keeper="#b83860", axle="#da7c30")

    def look(direction):
        colors = tuple((k, palette.get(k, "#e7893d" if k.startswith(("back_", "front_"))
                                        else "#c4aeda")) for k in parts)
        return View(Camera(direction, up=(0, 1, 0)), colors=colors)

    inside = look((.38, -.22, -1))
    outside = look((.48, -.6, 1))
    rear = ("tr",) if sample else REAR
    front = ("tr",) if sample else FRONT
    steps = {} if sample else earlier.glide_r2(grip)

    for k in front:
        a, b = r.corner_axis(k)
        run = r.CORNER_R - 9.5
        slot = (Move((0, 0, 15), 10), Move((run*a, run*b, 0), 16))
        steps["trap-"+k] = AssemblyStep(Join("trap_"+k, "tray", slot), inside,
            "Slide a nut out to the "+PLACE[k],
            "Support the tray inside up. Keep the nut square to the channel. Drop it through the wide entry. "
            "Slide it out under the ledge. Centre the hole by sight.",
            cues=("Start in the wide opening, inboard of the screw hole. Keep the nut flat.",
                  "Slide out under the ledge until both holes line up. Keep the tray level."),
            fade="fixed", fit_note="Use a thin M2 square nut. The opening above the screw is too small.")

    if not sample:
        steps["mount"] = AssemblyStep(Join("hub", "tray", (
            Move((0, 0, 50), 25), Move((0, 0, 2), 16))), look((.78, .65, -.55)),
            "Seat the R2 swivel from inside",
            "Check both cold heads. Support the tray over a gap. Raise the hoop and aim the fold towards USB. "
            "Pass the grip through and seat the flange. Keep it supported until the back is secure.",
            cues=("Hoop upright, fold towards USB. Leave a gap underneath.",
                  "Seat the flange flat in the round pocket. Stop if it catches."), fade="fixed")
        steps["rest"] = AssemblyStep(Join("rest", "tray", (Move((0, 0, 18), 12),)), inside,
            "Drop in the separate rest",
            "Pass the narrow side through the oblong opening. The wider foot stays inside. Check that it sits flat.")

    for k in rear:
        steps["nut-"+k] = AssemblyStep(Join("nut_"+k, "shield", (Move((0, 0, 14), 10),)),
            inside, "Seat a nut in the shield · "+PLACE[k],
            "Keep the smooth face up. Set a thin M2 square nut in the recess. "
            "Centre it with a blunt probe. Cover with removable tape to keep it in place.")

    steps["shield"] = AssemblyStep(Join("shield", "tray", (Move((0, 0, 18), 14),
        Move((0, 0, 2), 10))), inside,
        "Close the corner channel" if sample else "Close the back independently of the phone",
        "Keep the smooth face up. Align the camera surround and posts. Lower the shield without force. "
        "Check each corner tab is behind its nut. Hold the stack together.",
        cues=("Lower the shield, smooth side up. Line up the round posts and the camera opening.",
              "The tab closes the nut entry. Keep the stack pinched until all rear screws engage."),
        fade="moving")
    for k in rear:
        steps["back-"+k] = AssemblyStep(Join("back_"+k, "tray",
            screw_path(k, front=False, sample=sample)), outside,
            "Start a short screw · "+PLACE[k],
            "Support both sides. Fit an M2 × 3 pan screw from the back with a hand PH1. "
            "Start all before snugging evenly. Remove all tape afterwards. Check each tip and nut stays recessed.",
            cues=("Hold the layers together. Start a 3 mm screw from the outside.",
                  "Follow the thread to first seating. Stop for spinning, rocking or binding."), fade="fixed")

    if not sample:
        steps["dummy"] = AssemblyStep(Join("dummy", "tray", (Move((0, 0, 24), 16),)), inside,
            "Try a rigid dummy",
            "Remove all tape. Check the tips, the free swivel and the rest with the case empty. "
            "Support the back. Lower a smooth dummy straight in, camera first. Never force it.")
    steps["rim"] = AssemblyStep(Join("rim", "tray", (Move((0, 0, 17), 12),)), inside,
        "Lay the screen rim on the tray",
        "Face the recessed screw holes out. Match the openings. The rim should sit flush without bending "
        "or pulling it down with a screw.")
    for k in front:
        steps["front-"+k] = AssemblyStep(Join("front_"+k, "rim",
            screw_path(k, front=True, sample=sample)), inside,
            "Fit a long screw · "+PLACE[k],
            "Look through the hole. Centre the square nut with a blunt fine probe if needed. "
            "Use an M2 × 10 pan screw. Start by hand. Snug evenly only after all threads engage.",
            cues=("Fit a 10 mm screw through the front rim. Stop if the holes do not line up.",
                  "Turn to first seating only. Check the head is below the screen lip."), fade="fixed")

    name = "coupon" if sample else "case"
    if sample:
        steps = {"coupon-"+key: value for key, value in steps.items()}
    config = Configuration.explicit(earlier.kit(parts, "glide_r3_"+name), name="r3_"+name)
    finish = ("Remove only the long screw and rim. Check the nut stays inside and starts again."
              if sample else "Fold and swivel over padding. Stop if a screw turns or a seam opens. "
              "Use a PH1 to undo only the four front screws. Lift the rim and dummy. "
              "The six rear screws should hold the back together.")
    overview = ("One corner. Two M2 square nuts, 3 and 10 mm pan screws and a hand PH1. No heat."
                if sample else "Rigid PETG case and R2 steel-pin grip. Fit a dummy only.")
    title = "Glide R3 · "+("corner sample" if sample else "Pixel 11 Pro XL")

    def inspect(ordered, trial=None):
        return assembly_inspections(config, ordered, title=title, overview=overview,
            assumptions="Unprinted. Directions as seen from the back, camera up. Supports, tape and tools omitted. "
                        "Thread envelopes only. No test of torque, flex, fatigue or strength.",
            requirement=earlier.NO_CLASH, trial_of=trial, finish_camera=outside.camera, finish_note=finish)

    checks = inspect(steps)
    if sample:
        key = "coupon-trap-tr"
        direct = replace(steps[key], join=Join("trap_tr", "tray", (Move((0, 0, 15), 20),)),
                         title="Straight through the ledge",
                         instruction="This route is blocked. Start in the wide opening and slide sideways.",
                         cues=())
        checks.update(inspect(dict(steps, **{key: direct}), key))
    return checks


def build():
    shell, metal = r.case(), r.hardware()
    grip = steel.pose(steel.swivel(), fold=90, slide=0)
    sample = {**r.coupon(shell), **{k: v for k,v in metal.items() if k.endswith("_tr")}}
    full = {**grip, **shell, **metal, "dummy": assembly.phone()}
    checks = plan(sample, {}, sample=True)
    checks.update(plan(full, grip, sample=False))
    return earlier.kit(full, "glide_r3"), checks
