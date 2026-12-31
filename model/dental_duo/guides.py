"""Loose parts, entered from the outside. Show undeformed parts at each contact."""
from collections import OrderedDict

import cadquery as cq

from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.dental_duo import contents as ref, design as d, layouts


NO_OVERLAP = PairRequirement('Contact allowed. Rigid overlap needs an explanation.',
                             max_overlap_mm3=.001)
LIMITS = ('Unprinted PETG. Hands, force and yielding are omitted. The red measurements show '
          'where the rigid parts would meet. Do not force any of these fits.')
PIN_FLEX = ('The split tip has to close as it enters and spring out beyond the last ear. '
            'Check a loose sample for cracks and pull-out before using both pins.')
JAW_FLEX = ('A 27 mm handle must spread both jaws. If it binds, stop. The earlier smaller '
            'grip request was not a measurement of this handle.')
TRACK_FLEX = ('Press the side button clear. The button must stay in while the cover travels, '
              'then return into its opening. The solid shown here cannot bend.')


def group(variant, *, trial, grip=False):
    if grip:
        return {'seat': layouts.sample(variant, 'grip'),
                'gauge': ref.cylinder(-119., -87., d.BRUSH_Y, d.BRUSH_Z, 27.)}
    if trial:
        keys = ('tray', 'lid', 'pin') if variant == 'cove' else ('tray', 'lid')
        parts = {key: layouts.sample(variant, key) for key in keys}
    else:
        parts = {key: d.body(variant, key) for key in d.PARTS[variant]}
        display = ref.display_parts()
        parts.update(brush=cq.Compound.makeCompound([display[k] for k in
                     ('handle', 'button', 'neck', 'head', 'bristles')]),
                     tube=cq.Compound.makeCompound([display[k] for k in ('paste', 'cap')]))
    if variant == 'cove':
        # Finish open. With the hinge already captured, the last item
        # can still be lowered into its own lane.
        parts['lid'] = d.swung(parts['lid'], 180.)
    return parts


def walkthrough(variant, *, trial=False, grip=False):
    if variant not in d.PARTS:
        raise ValueError(variant)
    parts = group(variant, trial=trial, grip=grip)
    cove = variant == 'cove'
    colour = dict(tray='#337369' if cove else '#ac5941', lid='#8bc9c1' if cove else '#e6a180',
                  pin_left='#cb7c25', pin_right='#cb7c25', pin='#cb7c25', spacer='#daa553',
                  gauge='#95abc0', seat='#367b78', brush='#a8cbd7', tube='#dbc9ad')
    name = variant + ('_grip' if grip else '_section' if trial else '_case')
    kit = cq.Assembly(name=name)
    for key, shape in parts.items():
        kit.add(shape, name=key)
    configuration = Configuration.explicit(kit, name=name)
    colors = tuple((k, colour[k]) for k in parts)
    front = View(Camera((.42, -1., .63)), colors=colors)
    high = View(Camera((.36, -.78, 1.24)), colors=colors)
    end = View(Camera((1., -.26, .38)), colors=colors)
    steps = OrderedDict()

    if grip:
        steps['gauge'] = AssemblyStep(
            Join('gauge', 'seat', (Move((0., 0., -26.), 4), Move((0., 0., -12.), 12))),
            end, 'Try the handle section',
            'Lay the small cradle flat. Centre a straight part of the handle across it. '
            'The blue cylinder is a 27 mm gauge, not a part to print.',
            cues=('Hold the foot flat and aim for the flared mouth.',
                  'Press between the two flexible arms. Stop if the arms whiten or crack.'),
            fit_note=JAW_FLEX)
        return assembly_inspections(
            configuration, steps, title='Small grip check',
            overview='One short section with the same jaws as the full tray.',
            assumptions=LIMITS, requirement=NO_OVERLAP,
            finish_camera=end.camera, finish_note='Check for rocking on the V and easy removal. Keep the button clear.')

    if cove:
        steps['eyes' if not trial else 'test-eyes'] = AssemblyStep(
            Join('lid', 'tray', (Move((0., 0., -49.), 9),)), high, 'Lay the halves open',
            'Keep the two broad faces down. Lower the single middle knuckles between the forked '
            'ones. Sight along the bores before touching the pins.')
        for sign, key in ([(1, 'pin')] if trial else [(-1, 'pin_left'), (1, 'pin_right')]):
            side = 'left' if sign == -1 else 'right'
            steps['test-pin' if trial else side] = AssemblyStep(
                Join(key, 'tray', (Move((-sign*45., 0., 0.), 6),
                                   Move((-sign*31., 0., 0.), 21))),
                View(Camera((sign*.58, -.64, 1.)), colors=colors),
                'Seat the '+side+' pin',
                'Put the split end through the outside ear first. Support the knuckles together '
                'as it goes through. Leave the round head on the outside.',
                cues=('Align the split tip with the outer bore. Keep the other half flat.',
                      'Push towards the middle of the case. Check that the split tip emerges.'),
                fade='fixed', fit_note=PIN_FLEX)
    if not trial:
        steps['spacer'] = AssemblyStep(
            Join('spacer', 'tray', (Move((0., 0., -52.), 8),)), high, 'Stand the open spacer on its rim',
            'Seat it against the short stop at the right of the toothpaste lane. The tube should '
            'hold it there. Leave the spacer out for the 200 mm check.')
        steps['brush'] = AssemblyStep(
            Join('brush', 'tray', (Move((0., 0., -39.), 5), Move((0., 0., -12.), 12))),
            end, 'Seat the assembled brush',
            'Keep the bristles and button up. Place the handle to the left, above both pairs of jaws. '
            'Support the tray as you press at each seat. Keep the neck between the shoulder posts.',
            cues=('Align the attached head under the vent end. Keep the button clear.',
                  'Seat it on the V. Two stops in the lid should limit lift when closed.'),
            fit_note=JAW_FLEX)
        steps['paste'] = AssemblyStep(
            Join('tube', 'tray', (Move((0., 0., -50.), 9),)), high, 'Set the tube beside the brush',
            'Put the sealed end on the left. Keep the cap to the right, facing the spacer. '
            'There should be no need to flatten the tube.')
    if not cove:
        steps['test-slide' if trial else 'slide'] = AssemblyStep(
            Join('lid', 'tray', (Move((0., 0., -43.), 6), Move((0., 0., -22.), 11),
                                 Move((d.SLIDE, 0., 0.), 15))), front, 'Lower and slide to lock',
            'Start with the cover 30 mm left of the tray. Stagger the short tracks. '
            'Hold the button in. Bring the cover down, then slide it right.',
            cues=('Offset the cover to the left. Keep the tray on a counter.',
                  'Guide the lower edge past the button. The moving tracks must miss the fixed ones.',
                  'Slide right. Watch for the button to return. Pull left gently without pressing.'),
            fade='moving', fit_note=TRACK_FLEX)
    if trial:
        note = ('Fold the frame by hand and press to release it. This short catch cannot predict end peel.'
                if cove else 'Check that the hook resists lifting and the button blocks sliding. The loose strip can twist.')
        intro = 'Check the local joint before spending material on the full case.'
    else:
        note = ('Use both hands to close. Press to open. See How to use for the fold and release.'
                if cove else 'Check both long edges. See How to use for the short slide, lift and return.')
        intro = 'Pack a 255 mm assembled electric toothbrush and a separate 160 mm tube.'
    return assembly_inspections(configuration, steps,
        title=variant.title()+(' · Closure sample' if trial else ' · Travel case'),
        overview=intro, assumptions=LIMITS, requirement=NO_OVERLAP,
        finish_camera=high.camera if cove else front.camera, finish_note=note)


def inspections_for(variant):
    return {**walkthrough(variant), **walkthrough(variant, trial=True),
            **walkthrough(variant, trial=True, grip=True)}
