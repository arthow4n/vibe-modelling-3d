"""Install the four already nested pieces together, at their print bends."""
import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.squirrel_lookout.joint import AXLE, FIT
from model.squirrel_lookout_flex.crouch import body
from model.squirrel_lookout_flex.brush import tail
from model.squirrel_lookout_flex.motion import PIVOT_LINE, UNLOCK, installed


def build(target):
    # With a 46 mm approach even the bounding boxes start apart.
    moves = (
        Move(FIT.pull(-36), intervals=4),
        Move(FIT.pull(-6), intervals=5),
        Move(FIT.pull(-4), intervals=6),
        Move((0., 0., 0.), intervals=7, turn_deg=UNLOCK, axis=AXLE, pivot_mm=PIVOT_LINE))
    cues = (
        'Face left. Hold the stem below the first ring. Keep the end up and away from the ears.',
        'Lean the stem 21° towards the ears. Guide the slot down and left, 21° from vertical.',
        'Keep that angle until both flats sit inside the eye. Back out if they catch.',
        'Rock the stem back to its seat. Stop on contact. Keep fingers clear of the closing gap.')
    view = View(Camera((.59, -1, .34)), colors=(('body', '#955336'), ('tail', '#dda14c')))
    step = AssemblyStep(
        Join('tail', 'body', moves), view, 'Seat the open brush',
        'Brace the shoulders. Support the whole brush in its print pose.', cues=cues, fade='moving')
    return assembly_inspections(
        Configuration.explicit(target, name='seat'), {'seat': step},
        title='Fit the Flick Flex tail',
        overview='Clear brim and trees under the key. Keep all four pieces together. Check the slot and both pivots.',
        assumptions='Unprinted PETG. Hands omitted. Fit and retention under the full load need a trial.',
        requirement=PairRequirement('Seat contact allowed. No overlap.', max_overlap_mm3=0),
        finish_camera=Camera((-.56, -1, .23)),
        finish_note='Steady the stem. Guide the three bends by hand. To remove, open the brush first. Carry by the body.')


brush = cq.Compound.makeCompound([installed(s) for s in tail()])
result = cq.Assembly(name='flex').add(body(), name='body').add(brush, name='tail')
inspections = build(result)
