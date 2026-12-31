"""One join from the two STEP files in their published print orientations."""
from pathlib import Path
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from brush import BED, DIRECTION, SOLE

ROOT = Path(__file__).resolve().parent
body = cq.importers.importStep(str(ROOT/'body.step')).val()
brush = cq.importers.importStep(str(ROOT/'tail.step')).val()
brush = (brush.translate((36, 62, -BED))
         .rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, SOLE)))
result = cq.Assembly(name='Sprig').add(body, name='body').add(brush, name='brush')
rest = Configuration.explicit(result, name='seated')
camera = View(Camera((1, -2.6, .95)), colors=(('body', '#c99b73'), ('brush', '#887053')))
slide = Move(tuple(-36*DIRECTION), intervals=18)
seat = AssemblyStep(
    Join('brush', 'body', (slide,)), camera, 'Follow the slope of the root',
    'Rest both feet on the table. Steady the body. Keep the pointed ridge up. '
    'Guide the stem down and in at 34°. Stop if the shoulder gaps or binds.',
    cues=('Hold the thick part of the brush. Slide straight in until the hidden end seats.',),
    fade='fixed')
inspections = assembly_inspections(
    rest, {'seat': seat}, title='Fit the brush to Sprig',
    overview='Study only. Do not print. The dark piece is the single flexible brush.',
    assumptions='Nominal dimensions with a rigid stem. The hands, friction and bending are omitted.',
    requirement=PairRequirement('Seat contact only', max_overlap_mm3=0),
    finish_camera=Camera((-.36, -1., .24)),
    finish_note='Let go only after the root has seated. Retention and hand effort remain untested.')
