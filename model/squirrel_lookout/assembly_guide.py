"""One keyed installation from loose parts. Repeat on the two small cuts."""
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.squirrel_lookout.haunch import trial_parts
from model.squirrel_lookout.joint import AXLE, FIT, PIVOT, assembly
from model.squirrel_lookout.plume import tail
from model.squirrel_lookout.stance import body


def build(target, trial=False):
    name = 'practice' if trial else 'seat'
    fixed = 'block' if trial else 'squirrel'
    moving = 'tab' if trial else 'tail'
    start = ('Peel off the brim across the slot. Stand the block with its flat cut on the left.'
             if trial else 'Clear the brim from the slot. Face left. Point the tip towards the ears.')
    cues = (
        'Aim just short of halfway, 12° from rest. Follow the slot down and left, 21° from vertical.',
        'Keep that angle. Guide the two flats into the open slot. Back out if they catch.',
        'Slide them all the way into the eye. Nothing needs to bend or snap.',
        f'Rock the {moving} towards the left. Stop when it rests on the two faces inside.')
    # For first assembly, start above the whole body including the ears.
    # The shorter 25 mm pull in play already clears the actual surfaces.
    moves = (
        Move(FIT.pull(-16 if trial else -34), intervals=5),
        Move(FIT.pull(-5), intervals=5),
        Move(FIT.pull(-4), intervals=6),
        Move((0, 0, 0), intervals=6, turn_deg=-FIT.release, axis=AXLE, pivot_mm=PIVOT))
    view = View(Camera((.59, -1, .34)), colors=(('body', '#955336'), ('tail', '#dda14c')))
    step = AssemblyStep(
        Join('tail', 'body', moves), view, f'Fit the {moving}',
        f'Brace the {fixed}. Pinch both sides of the gold piece.', cues=cues, fade='moving')
    return assembly_inspections(
        Configuration.explicit(target, name=name), {name: step},
        title='Try the Lookout joint' if trial else 'Fit the Lookout tail',
        overview=start, assumptions='Held throughout. Unprinted PETG. Fit and pull force are unknown.',
        requirement=PairRequirement('Seat contact allowed. No overlap.', max_overlap_mm3=0),
        finish_camera=Camera((.63, -1, .21) if trial else (-.56, -1, .23)),
        finish_note='Rock gently. For removal, pause at 12° and lift up and right. Carry by the body.')


result = assembly(body(), tail())
inspections = {**build(result), **build(assembly(*trial_parts()), True)}
