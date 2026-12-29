"""Loose parts to packed pods. The toothbrush and tube are gauges, never on a bed."""
import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.dental_pods import items, pods as p


def parts():
    return {
        "brush_case": p.body(p.BRUSH), "paste_case": p.body(p.PASTE),
        "brush_lid": p.lid(p.BRUSH), "paste_lid": p.lid(p.PASTE),
        "sleeve": p.liner(p.BRUSH), "pad": p.liner(p.PASTE),
        "brush": items.brush().translate((0, 0, p.FLOOR + p.TOTAL)),
        "tube": items.paste().translate((p.AXES, 0, p.FLOOR + p.TOTAL)),
    }


result = cq.Assembly(name="twin_pods")
for name, solid in parts().items():
    result.add(solid, name=name)
packed = Configuration.explicit(result, name="packed")

colors = (("brush_case", "#1a5268"), ("paste_case", "#216780"),
          ("brush_lid", "#5a9cb4"), ("paste_lid", "#72b5c3"),
          ("pad", "#d56f43"), ("sleeve", "#d56f43"),
          ("tube", "#efbd68"), ("brush", "#f7f3e7"))
front = View(Camera((.44, -1, .52)), colors=colors)
above = View(Camera((.82, -1, 1.04)), colors=colors)
keyway = View(Camera((-.31, -1, -.56)), colors=colors)


def lower(moving, onto, distance, title, caption):
    return AssemblyStep(Join(moving, onto, (Move((0, 0, -distance), 10),)), above,
                        title, caption, fade="fixed")


def close(dim):
    short = dim == p.PASTE
    part = "paste" if short else "brush"
    entry = 66 if short else 160
    mouth = ("Centre the short lid over the flat seal. Lower it level." if short else
             "Centre the tall lid over the bristles. Lower it straight.")
    seat = ("Turn clockwise from above. Stop when the rims meet." if short else
            "Turn clockwise until seated. The rim now blocks the rail exit.")
    return AssemblyStep(Join(part+"_lid", part+"_case", (
        Move((0, 0, -entry), 10),
        Move((0, 0, -p.LEAD), 24, turn_deg=-360, axis=p.TIP, pivot_mm=(dim.x, 0, 0)))),
        front, "Close the paste pod" if short else "Keep the pair together",
        mouth+" "+seat+" Stop and restart if it catches.", cues=(mouth, seat), fade="moving")


def track(sideways):
    if sideways:
        return AssemblyStep(Join("paste_case", "brush_case", (Move((-14, 0, 0), 16),)),
            keyway, "Why start from above?", "Both ends of this move look clear. "
            "In between, the wide foot hits the sides of the slot. Never squeeze the pods together.")
    return AssemblyStep(Join("paste_case", "brush_case", (
        Move((0, 0, -20), 8), Move((0, 0, -100), 12))),
        keyway, "Slide the pods together", "Grip the narrow base upright with its lid off. "
        "Start the open end of the short pod’s slot above the T. Slide it down until the bases align.",
        cues=("Brush lid off. Line up the open slot above the T.",
              "Lower the short pod. Stop with both bottoms level."), fade="moving")


def plan(sideways):
    steps = dict(
        pad=lower("pad", "paste_case", 122, "Line the wide case",
                  "Hold the wider case upright. Drop the soft pad in flat side first."),
        tube=lower("tube", "paste_case", 122, "Pack the toothpaste",
                   "Keep the cap shut. Lower it into the round seat. Leave the seal sticking out."),
        short=close(p.PASTE),
        sleeve=lower("sleeve", "brush_case", 122, "Line the narrow case",
                     "Set the paste aside. Lower the soft sleeve closed end first. Seat it flat."),
        rail=track(sideways),
        brush=lower("brush", "brush_case", 184, "Pack the assembled brush",
                    "Keep the head attached. Lower the handle into the sleeve. Check the switch stays clear."),
        tall=close(p.BRUSH))
    return assembly_inspections(
        packed, steps, title="Two travel pods for an electric toothbrush and toothpaste",
        overview="Each item has its own screw lid. The tall lid also keeps the two cases together.",
        assumptions="Unprinted. Six printed parts. The white brush and yellow tube are size guides. "
        "Thread starts are aligned. Brace the narrow base throughout. Grip and effort need a trial.",
        requirement=PairRequirement("No overlap beyond CAD rounding", max_overlap_mm3=.001),
        trial_of="rail" if sideways else None,
        finish_camera=Camera((.52, -1, .32)),
        finish_note="Hold the narrow base. Unscrew either lid. Lift the short pod off only with the tall lid removed.")


inspections = {**plan(False), **plan(True)}
