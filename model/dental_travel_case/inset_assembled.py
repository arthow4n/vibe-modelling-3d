"""Current poses for the lined case. Use inset_case.py for printing."""
from cad_inspection import Camera, Frame, Inspection, Region, Section, View

from inset_design import TRAVEL, Z, pose

result = pose(travel=0, lift=0)
COLORS = (('body', '#245952'), ('lid', '#365889'), ('slide', '#b7490c'))


def cross(travel):
    axis = (0, 31, Z)
    return Inspection(pose(travel=travel, lift=0),
                      View(Camera((0, 0, 1), up=(0, 1, 0)),
                           frame=Frame(Region.around(axis, (78, 20, 1))),
                           section=Section(axis, (0, 0, 1), mode='planar'), colors=COLORS),
                      title='Open' if travel else 'Locked',
                      purpose='Spring tip at the back, thumb scallops at the front.')


def front():
    axis = (0, 32, Z)
    return Inspection(result, View(Camera((0, 1, 0), up=(0, 0, 1)),
                      frame=Frame(Region.around(axis, (78, 10, 40))),
                      section=Section(axis, (0, 1, 0), mode='cutaway', keep='negative'),
                      colors=COLORS), title='Load path',
                      purpose='The blue eye lifts against the bolt between the green guides.')


inspections = {
    'case': lambda: Inspection(result, View(Camera((-1, 2.4, .45), up=(0, 0, 1)), colors=COLORS),
                               title='Carry', purpose='The grip stays below the face.'),
    'lift': lambda: Inspection(pose(travel=TRAVEL, lift=35),
                               View(Camera((1, 2.4, .45), up=(0, 0, 1)), colors=COLORS),
                               title='Lift', purpose='The slide stays with the body.'),
    'locked': lambda: cross(0),
    'open': lambda: cross(TRAVEL),
    'load': front,
}
