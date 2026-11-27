"""Closed inspection pose for the lightweight dental travel case."""
import cadquery as cq

from cad_inspection import Camera, Frame, Inspection, Region, Section, View
from light_slide_design import AXIS_Y, AXIS_Z, bolt, installed_button, shells

body, lid = shells()
result = cq.Assembly(name='light_slide_case_locked')
result.add(body, name='body', color=cq.Color(.45, .60, .66))
result.add(lid, name='lid', color=cq.Color(.65, .76, .80))
result.add(bolt(), name='bolt', color=cq.Color(.20, .31, .34))
result.add(installed_button(), name='detent_button', color=cq.Color(.84, .40, .17))


def exterior():
    view = View(
        Camera((-1, 2, .6), up=(0, 0, 1)),
        colors=(('body', '#357184'), ('lid', '#32608b'), ('detent_button', '#ad5a12')),
    )
    return Inspection(result, view, title='Closed dental travel case',
                      purpose='The thumb button runs along the long body guide.')


def lock_section():
    axis = (0, AXIS_Y, AXIS_Z)
    view = View(
        Camera((0, 1, 0), up=(0, 0, 1)),
        frame=Frame(Region.around(axis, (73, 15, 34))),
        section=Section(axis, (0, 1, 0), mode='cutaway', keep='negative'),
        colors=(('body', '#357184'), ('lid', '#32608b'), ('bolt', '#ad5a12')),
    )
    return Inspection(result, view, title='Locked bolt section',
                      purpose='The bolt spans both body guides and the lid eye.')


inspections = {'exterior': exterior, 'lock-section': lock_section}
