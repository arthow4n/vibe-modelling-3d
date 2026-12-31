"""Visual installation in a face-down case. Inspection only."""
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_harbour import harbour as h

result = cq.Assembly(name="Harbour")
for name, part in h.fitted().items():
    result.add(part, name=name, color=cq.Color(h.COLOURS[name]))
state = Configuration.explicit(result, name="Phone fitted")
interior = View(Camera((.42,-.45,-1.15),up=(0,1,0)), colors=tuple(h.COLOURS.items()))
cross = View(Camera((.94,-.32,-.56),up=(0,1,0)), colors=tuple(h.COLOURS.items()))


def place(part, height, count, camera, label, instruction):
    return AssemblyStep(Join(part,"back",(Move((0,0,height),count),)), camera,
                        label, instruction, fade="fixed")


steps = {
    "loop": place("loop",24,12,interior,"Lower the hoop",
        "Put the large face down. From inside, lower both expanded ends into the same circular groove. "
        "The rounded edge points towards the table. Both ends must settle."),
    "floor": place("floor",19,12,cross,"Close the bearing",
        "The ridge goes towards the hoop. Place the disc flat inside the circular wall. "
        "Keep it down until the phone can trap it. Do not force a lifted edge."),
    "phone": place("phone",27,12,interior,"Locate the camera",
        "In this study the screen faces up. The camera enters the wide cutout. "
        "The glass must support the floor without pressure on the camera."),
    "rim": place("rim",35,16,cross,"Fit the flexible edge",
        "The rigid path shown here collides. The TPU would have to spread around the corners, "
        "then recover over both edges. The rounded opening belongs at USB. Recovery remains untested."),
}
inspections = assembly_inspections(
    state, steps, title="Harbour · From four loose prints to a fitted phone",
    overview="Rejected design study. The back carries one moving hoop. The fitted phone keeps its floor in.",
    assumptions="The table supports the back during assembly. A hand would keep the loose pieces together. "
    "The final step shows the relaxed rim. Its intersections locate the need for flex. No print recommendation.",
    requirement=PairRequirement("No rigid interference beyond CAD roundoff",max_overlap_mm3=.001),
    finish_camera=Camera((-.36,-.42,1.32),up=(0,1,0)),
    finish_note="The underside of the ring bearing closes against the fitted phone. "
                "The rigid path does not prove a successful installation.")
