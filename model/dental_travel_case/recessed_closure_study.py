"""Exterior and thumb-travel studies for the lined travel case."""
from functools import cache

import cadquery as cq

from cad_inspection import Camera, Frame, Inspection, Region, View
from light_slide_design import CASE, CORNER, DEPTH, WIDTH, shells
from m1_design import prism

LOCK_Z = CASE.seam - 6.0
FACE = DEPTH / 2
FACE_EXTENSION = 8.8
SLOT_WIDTH = 29.0
SLOT_HEIGHT = 9.4
SLIDER_TRAVEL = 12.0
PAD_WIDTH = 13.0
PAD_HEIGHT = 7.0
DIAL_RADIUS = 11.0

COLORS = (('body', '#42625b'), ('lid', '#42625b'), ('control', '#187658'))
CAMERA = Camera((-1.05, 2.2, .35), up=(0, 0, 1))


def shell_exterior(z, height, *, lid, extension):
    outer = prism(WIDTH, DEPTH+extension, CORNER, z, height)
    return outer.translate((0, extension/2, 0)).edges('>Z' if lid else '<Z').fillet(2.6)


@cache
def sculpts():
    """Replace the exterior and carry through the earlier cavity envelope."""
    body, cap = shells()
    old_outline = prism(WIDTH, DEPTH, CORNER, -1, CASE.length+2)

    def replace_exterior(part, z, height, *, lid):
        old_part = part.intersect(old_outline)
        old_exterior = shell_exterior(z, height, lid=lid, extension=0)
        new_exterior = shell_exterior(z, height, lid=lid, extension=FACE_EXTENSION)
        return new_exterior.cut(old_exterior.cut(old_part)).union(old_part).clean()

    return (
        replace_exterior(body, 0, CASE.seam, lid=False),
        replace_exterior(cap, CASE.rim, CASE.length-CASE.rim, lid=True),
    )


def outward_plane(*, x, y, z):
    return cq.Workplane('XZ', origin=(x, y, z))


def slider_parts(*, offset):
    body, lid = sculpts()
    track = (
        outward_plane(x=0, y=FACE+FACE_EXTENSION+.6, z=LOCK_Z)
        .slot2D(SLOT_WIDTH, SLOT_HEIGHT)
        .extrude(3.0)
    )
    thumb = (
        outward_plane(x=offset, y=FACE+FACE_EXTENSION-.7, z=LOCK_Z)
        .slot2D(PAD_WIDTH, PAD_HEIGHT)
        .extrude(1.7)
        .faces('>Y').edges().fillet(.65)
    )
    for dz in (-1.6, 0, 1.6):
        grip = (
            outward_plane(x=offset, y=FACE+FACE_EXTENSION-.65, z=LOCK_Z+dz)
            .slot2D(6.8, .6)
            .extrude(.35)
        )
        thumb = thumb.cut(grip)
    return body.cut(track), lid, thumb


def dial_parts():
    body, lid = sculpts()
    center = LOCK_Z - 9.0
    recess = outward_plane(x=0, y=FACE+FACE_EXTENSION+.5, z=center).circle(DIAL_RADIUS+1.).extrude(4.6)
    dial = outward_plane(x=0, y=FACE+FACE_EXTENSION-1.8, z=center).circle(DIAL_RADIUS).extrude(2.2)
    grip = outward_plane(x=0, y=FACE+FACE_EXTENSION-1.0, z=center).slot2D(14., 4., angle=75).extrude(1.3)
    control = dial.union(grip).faces('>Y').edges().fillet(.4)
    return body.cut(recess), lid, control


def view_assembly(parts, *, lift=0):
    body, lid, control = parts
    return (
        cq.Assembly(name='closure_exterior_study')
        .add(body, name='body')
        .add(lid.translate((0, 0, lift)), name='lid')
        .add(control, name='control')
    )


def locked_view():
    return Inspection(
        result, View(CAMERA, colors=COLORS), title='Recessed slider',
        purpose='A small thumb pad recessed into one smooth face.',
    )


def unlocked_view():
    moving = view_assembly(slider_parts(offset=SLIDER_TRAVEL/2), lift=34)
    return Inspection(
        moving, View(CAMERA, colors=COLORS), title='Slide, then lift',
        purpose='The control stays on the body as the lid clears the sleeve.',
    )


def dial_view():
    return Inspection(
        view_assembly(dial_parts()), View(CAMERA, colors=COLORS),
        title='Inset dial', purpose='A shallow finger bar indicates the position.',
    )


def thumb_detail():
    return Inspection(
        result,
        View(CAMERA, frame=Frame(Region.around((0, FACE+FACE_EXTENSION, LOCK_Z), (43, 10, 34))),
            colors=COLORS),
        title='Thumb access', purpose='The rounded recess leaves room to move the pad sideways.',
    )


result = view_assembly(slider_parts(offset=-SLIDER_TRAVEL/2))
inspections = {
    'slider': locked_view,
    'open': unlocked_view,
    'dial': dial_view,
    'thumb': thumb_detail,
}


def exterior_checks():
    from light_slide_checks import clear, liner_envelopes
    from recessed_capture_study import bolt, fascia, receivers

    body_liner, lid_liner = liner_envelopes()
    body, lid, thumb = slider_parts(offset=-SLIDER_TRAVEL/2)
    clear(body, body_liner)
    clear(lid, lid_liner)
    clear(body, lid)
    # Place the local lock behind the visual face at the same pad depth.
    position = (0, FACE+FACE_EXTENSION-.7-5.5, LOCK_Z)
    for lock_part in (bolt(), fascia(), *receivers()):
        installed = lock_part.translate(position)
        clear(installed, body_liner)
        clear(installed, lid_liner)
    for step in range(13):
        moved_pad = thumb.translate((step*SLIDER_TRAVEL/12, 0, 0))
        clear(moved_pad, body)
        clear(moved_pad, lid)
    clear(body, lid.translate((0, 0, 34)))
    dial_body, dial_lid, dial = dial_parts()
    clear(dial_body, dial)
    clear(dial_lid, dial)


def make_plan(variant, baseline):
    from product_verification import Plan, Question, UserRequirement, UserSource, assertion_check
    from light_slide_verification import make_plan as previous_plan
    from recessed_capture_study import checks as capture_checks

    if variant != 'recessed-slider-study':
        raise ValueError(variant)
    previous = previous_plan('light-slide-pla', baseline)
    source = UserSource('notes/light_slide.md#design-feedback',
                        'User rejected exposed lock appearance and requested practical use and captive parts.')
    requirements = previous.requirements + (
        UserRequirement('closure.captive', 'All lock pieces stay captive after the first assembly', source),
        UserRequirement('closure.handling', 'The lid and lock are practical to use in ordinary travel', source),
        UserRequirement('form.integrated-lock', 'Integrate the lock into the case exterior', source),
    )
    scope = {'design': variant, 'stage': 'exterior study and local capture fixture'}
    questions = [
        Question('product-review', req.id, 'Review in the complete product and intended use', 'physical')
        for req in requirements
    ]
    exterior = (('form.integrated-lock', 'exterior'), ('closure.handling', 'thumb-path'))
    capture = (('closure.captive', 'local-capture'), ('lined.lid-lift', 'local-obstruction'))
    questions.extend(
        Question(check_id, req_id, criterion, 'CAD')
        for (req_id, check_id), criterion in zip(
            exterior + capture,
            ('The thumb pad travels within the exterior recess',
             'The plastic pad clears the shell and lid at sampled positions. No finger is present.',
             'Both lock pieces resist rigid extraction in the lid-off fixture',
             'The lid eye lifts clear in OPEN and encounters the bolt in LOCK'),
            strict=True,
        )
    )
    return Plan(variant, requirements, scope, questions=questions, checks=(
        assertion_check('recessed.exterior', exterior, exterior_checks,
                        'recessed_closure_study.py#exterior_checks', scope),
        assertion_check('recessed.capture', capture, capture_checks,
                        'recessed_capture_study.py#checks', scope),
    ))


if __name__ == '__main__':
    exterior_checks()
