"""Actual short box for exterior and mechanism inspection only."""
from cad_inspection import Camera, Frame, Inspection, Region, Section, View
from inset_mini_design import pose
from inset_design import Z, TRAVEL

result = pose(travel=0, lift=0)
colors = (('body', '#17685e'), ('lid', '#345b9a'), ('slide', '#dd5815'))
camera = Camera((-.85, 2, .75), up=(0, 0, 1))


def cut(travel):
    axis = (0, 31.6, Z)
    return Inspection(pose(travel=travel, lift=0),
                      View(Camera((0, 1, 0), up=(0, 0, 1)),
                           frame=Frame(Region.around(axis, (78, 10, 36))),
                           section=Section(axis, (0, 1, 0), mode='cutaway', keep='negative'),
                           colors=colors), title='Open' if travel else 'Locked',
                      purpose='The orange nose clears the blue loop.' if travel else
                              'The orange nose crosses the blue loop into the far guide.')


inspections = {
    'outside': lambda: Inspection(result, View(camera, colors=colors), title='Mini box',
                                  purpose='Move the grooves toward the lid loop to lock.'),
    'lift': lambda: Inspection(pose(travel=TRAVEL, lift=38), View(camera, colors=colors),
                               title='Lid lifted', purpose='The bolt stays in the lower half.'),
    'open': lambda: cut(TRAVEL),
    'locked': lambda: cut(0),
}
