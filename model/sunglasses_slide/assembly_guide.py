"""Fit the two linings, then bring the roof on from the back. Millimetres."""
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.sunglasses_slide import slide, cushion

# Fill enclosed air to keep inspection light. All mating faces stay intact.
result = (cq.Assembly(name='slide')
          .add(slide.body(), name='well')
          .add(slide.cover(), name='roof')
          .add(cushion.cup(hollow=False), name='cup')
          .add(cushion.roof(hollow=False), name='pad'))
closed = Configuration.explicit(result, name='closed')
colors = (('well', '#345e70'), ('roof', '#4b827c'), ('cup', '#daa35d'), ('pad', '#dfa654'))
above = View(Camera((.44, -1, .84)), colors=colors)
below = View(Camera((.58, -.84, -.83), up=(0, 0, -1)), colors=colors)
end = View(Camera((1, -.4, .45)), colors=colors)


def guide(*, wrong=False):
    cup = AssemblyStep(Join('cup', 'well', (Move((0, 0, -78), 9),)), above,
        'Line the well', 'Set the well on its base. Match the flare at the front. '
        'Lower the soft cup and press down on the floor. Keep the lip below the rim.',
        cues=('Match the two flared fronts. Press the soft cup down inside the well.',))
    pad = AssemblyStep(Join('pad', 'roof', (Move((0, 0, 48), 9),)), below,
        'Line the roof', 'Lay the roof grooves down. Centre the pad inside the shallow pocket. '
        'Stick the flat backing down. Check for loose edges.',
        cues=('Roof upside down. Stick the flat back of the pad into the recess.',))
    if wrong:
        feed = AssemblyStep(Join('roof', 'well', (Move((0, 0, -49), 25),)), end,
            'Why the roof cannot drop on', 'The long hooks strike both side rails. '
            'Do not pry them over. Enter from the short ramps at the back.', fade='moving')
    else:
        feed = AssemblyStep(Join('roof', 'well', (
            Move((0, -16, 0), 4),
            Move((0, -7, 0), 10), Move((0, -7, 0), 8),
            Move((0, -75, 0), 9), Move((0, -8, 0), 10))), end,
            'Start both tracks from behind', 'Hold the well low. With the grooves leading, '
            'feed both hooks under the rails. Push the middle of the far edge. The hanging tips '
            'spread over the stops, then click past the smaller bumps. Stop if a tip twists or turns white.',
            cues=('Hold the well. Lead with the grooves. Start both rails from the back.',
                  'Ease both tips over the rear ramps. Stop if a leg twists or turns white.',
                  'Push past the small bumps that hold the roof open.',
                  'Keep pushing at the centre so the roof slides straight.',
                  'Both tips must return behind the front bumps. Check both ends.'),
            fade='moving', fit_note='Red marks where the two PETG legs must flex outwards. Test the short runners first.')
    return assembly_inspections(closed, dict(cup=cup, pad=pad, feed=feed),
        title='Sunglasses case · sliding roof',
        overview='The roof slides back to expose the glasses. Fit the soft lining before joining the tracks.',
        assumptions='Unprinted. Allow 0.20 mm of thin adhesive behind each lining. Enclosed air is filled '
        'for these checks. The tips are shown rigid so you can see where they must bend.',
        requirement=PairRequirement('Rigid insertion with contact allowed', max_overlap_mm3=1.e-5),
        trial_of='feed' if wrong else None, finish_camera=above.camera,
        finish_note='Push back at the grooved edge. Check that the open roof stays on both rails.')


inspections = {**guide(), **guide(wrong=True)}
