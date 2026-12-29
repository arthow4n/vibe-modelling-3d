"""From loose printed parts to an upright, open wrap. Millimetres."""
import cadquery as cq
from assembly_geometry import Configuration, Join, Move, PairRequirement
from cad_inspection import AssemblyStep, Camera, View, assembly_inspections
from model.sunglasses_wrap import wrap


def assembled(short):
    # The inspection envelopes fill the closed air pockets only.
    group = cq.Assembly(name='wrap')
    for key, part in wrap.opened(short=short).items():
        group.add(part, name=key)
    return group


result = assembled(False)
opened = Configuration.explicit(result, name='open')
colors = (('cradle', '#634d68'), ('sheet', '#e3a057'), ('cup', '#edb76b'),
          ('roof', '#655374'), ('visor', '#866084'))
above = View(Camera((.64, -1, .95)), colors=colors)
outer = View(Camera((.65, 1, .35)), colors=colors)
side = View(Camera((.93, .6, .31)), colors=colors)
clear = PairRequirement('No solid interference along the tracks', max_overlap_mm3=1.e-5)


def slide_moves(*, sign=1, short=False):
    a, b, c = (20., 26., 14.) if short else (30., 122., 24.)
    return (Move((sign*a, 0, 0), 5), Move((sign*b, 0, 0), 10), Move((sign*c, 0, 0), 5))


def joins(*, wrong=False, short=False):
    parts = {} if short else dict(cup=Join('cup', 'cradle', (Move((0, 0, -80), 12),)))
    parts['roof'] = Join('roof', 'sheet', slide_moves(short=short))
    parts['visor'] = Join('visor', 'sheet', slide_moves(short=short))
    parts['back'] = Join('sheet', 'cradle', slide_moves(sign=1 if wrong else -1, short=short))
    return parts


def guide(*, wrong=False):
    route = joins(wrong=wrong)
    cup = AssemblyStep(route['cup'], above, 'Seat the soft cup',
        'Rest the cradle on its floor. Match the low front to the button. '
        'Press the cup down, keeping all four corners below the rim.',
        cues=('Match the low sides at the button. Press the cup down into the cradle.',))
    roof = AssemblyStep(route['roof'], outer, 'Fit the broad shield',
        'Lay the soft wrap smooth side down. Start both grooves of the wide plate together. '
        'Slide along the ribs until the ends line up. Stop if the sheet bunches.',
        cues=('Ribs up. Fit both open grooves over the first pair of ribs.',
              'Hold the sheet flat. Slide the wide plate over the middle ribs.',
              'Centre the plate. Keep the thin bands clear so they can bend.'), fade='moving')
    visor = AssemblyStep(route['visor'], outer, 'Cover the front flap',
        'Fit the narrow shield on the two rows next to the pull loop. Keep both plates centred.',
        cues=('Fit the narrow shield next to the pull loop.',
              'Slide it along both rows without twisting the soft sheet.',
              'Line up both plates. Leave the loop and the two thin bands free.'), fade='moving')
    if wrong:
        back = AssemblyStep(route['back'], side, 'The closed end blocks entry',
            'Look along the rear slot. This end is a stop. Start from the end with the open keyway.',
            fade='fixed')
    else:
        back = AssemblyStep(route['back'], side, 'Slide the wrap into the back',
            'Hold the cradle down. Stand the wrap upright, loop at the top and shields out. '
            'Start the bottom key at the open end. Feed the three sections in from that side. '
            'Secure the edges against sideways movement.',
            cues=('Stand the wrap up, plates outside. Start at the open end of the rear slot.',
                  'Guide all three sections of the low rib into the same slot.',
                  'Centre the wrap. Check that the plates and the rear strip stay in place.'), fade='fixed')
    return assembly_inspections(opened, dict(cup=cup, roof=roof, visor=visor, back=back),
        title='Sunglasses case · wraparound cover',
        overview='Two rigid shields roll back together to uncover the front and top of the glasses.',
        assumptions='Unprinted. Check the narrow trial first. Flat fits only. Enclosed air is filled. '
        'Thin adhesive, bending the sheet and stretching the loop are outside this check.',
        requirement=clear, trial_of='back' if wrong else None, finish_camera=Camera((.5, -1, .54)),
        finish_note='Load from the front. Fold the roof, turn the narrow flap down and press the loop over the button.')


inspections = {**guide(), **guide(wrong=True)}
