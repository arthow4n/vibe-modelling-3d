"""One loose sample on the unchanged phone reference. Never export as a job."""
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.pixel_spacers.pixel_spacers import BACK_Y, block, phone

result = (cq.Assembly(name='trial').add(phone.result, name='phone')
          .add(block(5).translate((0, BACK_Y, phone.D)), name='sample'))
view = View(Camera((1, -1.2, 1)), colors=(('phone', '#40536a'), ('sample', '#ed963c')))
step = AssemblyStep(Join('sample', 'phone', (Move((0, 0, -22), intervals=8),)), view,
                    'Lower the 5 mm sample',
                    'Keep the phone screen down on a clean level surface. Face the rounded corners toward USB. Lower by hand without sliding or pressing.')
inspections = assembly_inspections(
    Configuration.explicit(result, name='seated'), {'sample': step},
    title='Pixel 11 Pro XL · Place one spacer',
    overview='Check the bare phone first. Use just one measured block at a time.',
    assumptions='Estimated camera edge. No attachment. Charging and flatness untested.',
    requirement=PairRequirement('Touch without overlap', max_overlap_mm3=0),
    finish_camera=Camera((0, -.2, 1)),
    finish_note='Check for a gap below the camera and no rocking. Lift off to change thickness.')
