"""Two independent builds. The body stays put and the brush stays in hand."""
from math import ceil

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.squirrel.animal import body
from model.squirrel.check_joint import route
from model.squirrel.lock import AXIS, ORIGIN, UP, assembly, trial_parts
from model.squirrel.plume import tail

result = assembly(body(), tail(), turn=0, lift=0)


def motion():
    points = route()
    for (a, z), (b, h) in zip(points, points[1:]):
        if z == h:
            yield Move((0, 0, 0), intervals=ceil(abs(b-a)/8), turn_deg=b-a,
                       axis=UP, pivot_mm=ORIGIN)
        else:
            yield Move((0, 0, h-z), intervals=max(4, ceil(abs(h-z)/2.5)))


def build(target, *, trial=False):
    fixed = 'base' if trial else 'body'
    moving = 'tab' if trial else 'curl'
    first = 'practice' if trial else 'seat'
    title = 'Try the squirrel joint' if trial else 'Fit the squirrel’s tail'
    config = Configuration.explicit(target, name=first)
    forward = 'to the right' if trial else 'towards the nose'
    sideways = 'away from you' if trial else 'to the squirrel’s left'
    fit = (f'Point the {moving} {sideways}. Lower the slot over the lug.',
           'Turn clockwise about 54° with the gap still open.',
           'Let it drop 2.6 mm onto the seat.',
           f'Turn the {moving} {forward} to centre it.')
    cues = (*fit,
            'Swing clockwise 40° to the first stop.',
            'Go back across centre to the opposite stop.',
            'Hold it there. Lift just 2.6 mm.',
            'Keep it raised and turn another 50° counterclockwise.',
            'Lift straight up. The two pieces are free.',
            *fit)
    approach = () if trial else (Move((48, 0, 0), intervals=8),)
    if not trial:
        cues = ('Bring the curl over the post. Keep the slot facing down.', *cues)
    view = View(Camera((-.56, -1, .78)), colors=(('body', '#a46741'), ('tail', '#e7ad5c')))
    step = AssemblyStep(
        Join('tail', 'body', (*approach, *motion())), view, 'Fit, swing, remove and refit',
        f'Brace the {fixed}. Grip the sides of the moving piece. Read turns from above.',
        cues=cues, fade='moving')
    return assembly_inspections(
        config, {first: step}, title=title,
        overview=('Set the base down with the lug pointing left.' if trial else
                  'Stand the squirrel on its feet. Find the lug pointing straight back.'),
        assumptions='Hold both parts. No snap or flex is intended. Stop if it binds. Fit needs a print.',
        requirement=PairRequirement('Allow contact at the seat and stops', max_overlap_mm3=0),
        finish_camera=Camera((.78, -1, .31)),
        finish_note='Check the catch with a gentle lift at centre. Hold the body when picking it up.')


base, grip = trial_parts()
sample = assembly(base.translate((AXIS, 0, 0)), grip, turn=0, lift=0)
inspections = {**build(result), **build(sample, trial=True)}
