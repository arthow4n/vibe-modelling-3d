"""Join the two bed jobs, keeping the already captive bearings together."""
import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.squirrel_flick.animal import body
from model.squirrel_flick.brush import brush
from model.squirrel_flick.motion import DRAW, FIRST, FOLD, LIFT, PRINT, from_bed, turn, upright
from model.squirrel_flick.sample import SHIFT, sample


def together(receiver, links):
    # The print-in-place chain comes off the plate as a unit. Put it at
    # its gentle forward stops before moving it into the squirrel.
    tail = cq.Compound.makeCompound([upright(s) for s in links])
    return cq.Assembly(name='flick').add(receiver, name='body').add(tail, name='tail')


def assembly(target, trial=False):
    key = 'practice' if trial else 'seat'
    if trial:
        overview = 'Keep the two moving pieces captive. Turn the short end towards the block. The toe points down.'
        start = 'Stand the flat cut of the block on the left. Hold the stem below the bearing.'
    else:
        overview = 'Clear the body supports. Gently fold the three sections over the back. Support them throughout.'
        start = 'Face left. Brace the shoulders and hold the stem just below the first bearing.'
    # At the normal 24 mm withdrawal both parts clear one another, but
    # the long tip still reaches over the body. Start the very first fit
    # farther away so even their bounding boxes are separate.
    approach, entry = (DRAW-16, 16.) if trial else (52., DRAW)
    moves = (Move((-approach, 0, 0), intervals=3), Move((-entry, 0, 0), intervals=5),
             Move((0, 0, -LIFT), intervals=5))
    cues = ('Aim the hook to the left, above the sill. Keep the flat face of the tail away from you.',
            'Slide straight in. Stop when the toe is over the pocket. Back out if it catches.',
            'Lower by 4.2 mm. The toe settles behind the lip. Nothing needs to snap.')
    view = View(Camera((.63, -1, .32)), colors=(('body', '#955336'), ('tail', '#dda14c')))
    step = AssemblyStep(Join('tail', 'body', moves), view,
                        'Fit the trial' if trial else 'Seat the tail', start, cues=cues, fade='moving')
    return assembly_inspections(
        Configuration.explicit(target, name=key), {key: step},
        title='Try the joint' if trial else 'Fit the Flick tail',
        overview=overview, assumptions='Held throughout. Unprinted PETG. Keep fingers clear of the closing seams.',
        requirement=PairRequirement('Seat contact allowed. No overlap.', max_overlap_mm3=0),
        finish_camera=Camera((.58, -1, .23) if trial else (-.56, -1, .26)),
        finish_note='Try the bend and guide it back. Lift before pulling out. Carry by the body.')


result = together(body(), from_bed(brush(), FOLD))
block, stem, short = sample()
practice = together(block.translate(tuple(-v for v in SHIFT)), [stem, turn(short, PRINT[0], FIRST)])
inspections = {**assembly(result), **assembly(practice, True)}
