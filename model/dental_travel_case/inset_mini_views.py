"""Actual short box for exterior and mechanism inspection only."""
import cadquery as cq

from assembly_geometry import Configuration, PairRequirement
from cad_inspection import Camera, Frame, Inspection, Region, Section, View, motion_inspection, pair_inspection
from inset_mini_design import pose, shells
from inset_design import Z, TRAVEL, LAND, POCKET, PARK, TIP, RAMP, NOSE, EYE, SIDE, FRONT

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


def touch(travel):
    """Follow the actual ridge used in the original 1 mm strip test."""
    from inset_checks import RADIUS
    assembly = pose(travel=travel, lift=0)
    centre = (1.5-travel, FRONT+RADIUS, Z)
    assembly.add(cq.Workplane('XY', origin=centre).sphere(RADIUS), name='gauge')
    state = Configuration.explicit(assembly, name='contact', parameters={'slide_mm': travel})
    axis = (-5, 37, Z)
    view = View(Camera((0, 0, 1), up=(0, 1, 0)), frame=Frame(Region.around(axis, (42, 24, 1))),
                section=Section(axis, (0, 0, 1), mode='cutaway'),
                colors=colors+(('gauge', '#ae407e'),))
    return pair_inspection(
        state, 'gauge', 'body', PairRequirement('Can a round gauge touch this ridge without cutting into the rim?',
                                               max_overlap_mm3=.001),
        view=view, title='End of stroke' if travel else 'Starting grip',
        purpose=('The same contact would run into the green rim. Skin may deform or slip. '
                 'This is one possible difficulty.' if travel else
                 'The pink ball just reaches an orange ridge. A rigid size check only. Follow it to End of stroke.'))


inspections = {
    'outside': lambda: Inspection(result, View(camera, colors=colors), title='Failed hand trial',
                                  purpose='The owner could not operate the printed lock by hand. '
                                          'Examine access and a false sign of locking. Cause unknown.'),
    'grip': lambda: touch(0),
    'end': lambda: touch(TRAVEL),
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
