"""Actual short box for exterior and mechanism inspection only."""
import cadquery as cq

from assembly_geometry import Configuration, PairRequirement
from cad_inspection import (Arrow, Camera, Frame, Inspection, PoseSeries, Region,
                            Section, View, motion_inspection, pair_inspection)
from inset_mini_design import pose, shells
from inset_design import Z, TRAVEL, LAND, POCKET, PARK, TIP, RAMP, NOSE, EYE, SIDE, FRONT, SLOT, BEVEL, FACE

result = pose(travel=0, lift=0)
colors = (('body', '#17685e'), ('lid', '#345b9a'), ('slide', '#dd5815'))
camera = Camera((-.85, 2, .75), up=(0, 0, 1))


def front_section(*, detail=True):
    axis = (0, 31.6, Z)
    return View(Camera((0, 1, 0), up=(0, 0, 1)),
                frame=Frame(Region.around(axis, (78, 10, 36))) if detail else Frame(),
                section=Section(axis, (0, 1, 0), mode='cutaway', keep='negative'),
                colors=colors)


def cut(travel):
    return Inspection(pose(travel=travel, lift=0), front_section(), title='Open' if travel else 'Locked',
                      purpose='The orange nose clears the blue loop.' if travel else
                              'The orange nose crosses the blue loop into the far guide.')


def spring_travel(travel):
    """Centred slide, parallel tooth on the actual two ramps. Prescribed bend in mm."""
    if not 0 <= travel <= TRAVEL:
        raise ValueError('Operating stroke only')
    run = min(travel, TRAVEL-travel)-PARK
    return max(0., POCKET + (LAND-POCKET)*min(1., run/RAMP) - TIP)


def tug(travel, title, explanation):
    """A virtual lift through the first stop. Interference means a catch here."""
    from inset_checks import displaced
    body, lid = shells()
    bend = spring_travel(travel)
    assembly = (cq.Assembly(name='demo')
                .add(body, name='body').add(lid, name='lid')
                .add(displaced(bend), loc=cq.Location((-travel, 0, 0)), name='slide'))
    state = Configuration.explicit(assembly, name='lock',
                                   parameters={'slide_mm': travel, 'bend_mm': bend})
    return motion_inspection(
        state, 'lid', 'slide',
        PairRequirement('Can the lid lift past the bolt? Interference means it catches.', max_overlap_mm3=.001),
        samples=(0, .4, .5, 1, 1.6), parameter='Trial lift', units='mm',
        transform=lambda h: cq.Location((0, 0, h)), select=0,
        view=front_section(detail=False), title=title, purpose=explanation)


def drive(travel):
    """Keep the original strip's ridge under the round gauge through an attempted opening."""
    from inset_checks import MIDDLE_BEAM, RADIUS, displaced, spring_stiffness
    body, lid = shells()
    bend = spring_travel(travel)
    centre = (1.5-travel, FRONT+RADIUS, Z)
    assembly = (cq.Assembly(name='demo')
                .add(body, name='body').add(lid, name='lid')
                .add(displaced(bend), loc=cq.Location((-travel, 0, 0)), name='slide')
                .add(cq.Workplane('XY', origin=centre).sphere(RADIUS), name='gauge'))
    state = Configuration.explicit(assembly, name='contact', parameters={'slide_mm': travel, 'bend_mm': bend})
    # Look down with the control nearest the user. Minus X is right as in the guide.
    axis = (0, 37, Z)
    x, y, _ = centre
    arrow = Arrow((x+4, y, Z), (x-4, y, Z), color='#712046')
    if travel >= TRAVEL-PARK-RAMP:
        arrow = Arrow((x-10, y, Z), (SLOT[0]-BEVEL, FACE, Z), 'Rim')
    view = View(Camera((0, 0, 1), up=(0, -1, 0)), frame=Frame(Region.around(axis, (74, 26, 1))),
                section=Section(axis, (0, 0, 1), mode='cutaway'),
                colors=colors+(('gauge', '#ae407e'),), annotations=(arrow,))
    modulus, _, length, _ = MIDDLE_BEAM
    k = spring_stiffness(modulus, length)
    energy = k*bend**2/2  # mJ
    if travel == 0:
        title = 'Starting grip'
        note = 'The pink 13 mm ball reaches one ridge. Try sliding right. The ball cannot soften or change grip.'
    elif travel < PARK+RAMP:
        title = 'Climbing the ramp'
        effort = k*bend*(LAND-POCKET)/RAMP
        note = f'Ideal spring resistance {effort:.2f} N along the slide, before friction. This says nothing about hand purchase.'
    elif travel < TRAVEL-PARK-RAMP:
        title = 'Lid still caught' if NOSE-travel > EYE[0] else 'Nose clears the loop'
        note = f'{energy:.2f} mJ stored in the bent spring in the middle beam estimate. The flat track gives no push along the slide.'
    elif travel < TRAVEL:
        title = 'Gauge hits the rim'
        note = 'The rim already obstructs this grip as the spring reaches the return ramp. These positions are imposed.'
    else:
        title = 'End of stroke'
        note = 'The bolt is open but this grip is impossible for a rigid ball. Real thumbs can deform or slip.'
    return pair_inspection(
        state, 'gauge', 'body', PairRequirement('Can the rigid ball follow this ridge?', max_overlap_mm3=.001),
        view=view, title=title, purpose=f'{note} Prescribed spring bend {bend:.2f} mm.')


inspections = {
    'outside': lambda: Inspection(result, View(camera, colors=colors), title='Failed hand trial',
                                  purpose='The drawing and print were correct. The lock was unusable by hand. '
                                          'Explore two risks here, poor access and a misleading catch.'),
    'drive': PoseSeries(drive, 'Open by hand', 'mm', (0, 1.8, 5.5, 10, 14.2, 14.75, 15.5, TRAVEL)),
    'lift': lambda: Inspection(pose(travel=TRAVEL, lift=38), View(camera, colors=colors),
                               title='Lid lifted', purpose='The bolt stays in the lower half.'),
    'open': lambda: cut(TRAVEL),
    'locked': lambda: cut(0),
    'seated': lambda: tug(0, 'Fully locked',
                          'The orange bolt spans both green guides. Try lifting the lid, then switch to Stopped short.'),
    'short': lambda: tug(NOSE-EYE[1]-SIDE+.25, 'Stopped short',
                         f'{NOSE-EYE[1]-SIDE+.25:g} mm short. The tip has left the far guide but still catches the lid. '
                         'The spring is on a flat track.'),
    'released': lambda: tug(TRAVEL, 'Fully open',
                            'The nose has cleared the loop. Compare the same trial lift with the other two positions.'),
}
