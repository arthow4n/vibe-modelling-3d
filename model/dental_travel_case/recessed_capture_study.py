"""Local CAD study of one-time pad assembly and rigid capture with the lid off."""
from functools import cache

import cadquery as cq

from cad_inspection import Camera, Frame, Inspection, Region, Section, View
from m1_design import box

TRAVEL = 12.0
PAD_WIDTH = 13.0
PAD_HEIGHT = 7.0
TAB_DEPTH = 3.6
TAB_DEFLECTION = .55
TAB_HALF_WIDTH = 3.0
NECK_WIDTH = 6.5
TAB_CHAMBER_WIDTH = 7.8
JOINT_X = -6.0
PIN_START = -23.0
PIN_END = 17.5
PIN_HEIGHT = 5.4
FASCIA_INNER = 2.8
FASCIA_OUTER = 3.8
SLIT_HEIGHT = 4.2
SLIT_LENGTH = TRAVEL + NECK_WIDTH + .65


@cache
def bolt():
    pin = box((PIN_START+PIN_END)/2, 0, 0, PIN_END-PIN_START, 5.0, PIN_HEIGHT)
    socket = box(JOINT_X, .975, 0, NECK_WIDTH, 3.25, 4.0)
    chamber = box(JOINT_X, -1.305, 0, TAB_CHAMBER_WIDTH, 1.31, 4.0)
    return pin.cut(socket.union(chamber)).clean()


def thumb_pad(*, deflection):
    face = (
        cq.Workplane('XZ', origin=(JOINT_X, 5.5, 0))
        .slot2D(PAD_WIDTH, PAD_HEIGHT)
        .extrude(1.35)
        .faces('>Y').edges().fillet(.45)
    )
    # The insertion ramp faces the pin. The opposite face on each barb
    # bears on an internal square shoulder if the assembled pad is pulled.
    # This is a deformed shape proxy, with the prescribed shift at the tip.
    outline = [
        (2.18, 4.20), (TAB_HALF_WIDTH, 4.20),
        (TAB_HALF_WIDTH-deflection*.75, -.78),
        (3.68-deflection, -.78),
        (3.68-deflection, -1.18), (2.85-deflection, -1.76),
        (2.18-deflection, -1.76),
    ]
    arm = (
        cq.Workplane('XY', origin=(JOINT_X, 0, -TAB_DEPTH/2))
        .polyline(outline).close().extrude(TAB_DEPTH)
    )
    return face.union(arm).union(arm.mirror('YZ', (JOINT_X, 0, 0))).clean()


@cache
def fascia():
    middle = (FASCIA_INNER+FASCIA_OUTER)/2
    return (
        box(0, middle, 0, 64.0, FASCIA_OUTER-FASCIA_INNER, 12)
        .cut(box(0, middle, 0, SLIT_LENGTH, 2, SLIT_HEIGHT)).clean()
    )


def bearing(start, end, *, open_front):
    center = (start + end) / 2
    width = end - start
    body = box(center, 0, 0, width, 7.4, 10.0)
    bore = box(center, 0, 0, width+1, 5.6, 6.0)
    if open_front:
        bore = bore.union(box(center, 3.0, 0, width+1, 2.5, 6.0))
    return body.cut(bore).clean()


@cache
def receivers():
    return (
        bearing(-26, -19, open_front=False),
        bearing(-18.5, -12, open_front=False),
        bearing(-11.5, -4, open_front=True),
    )


def overlap(first, second):
    return sum(solid.Volume() for solid in first.intersect(second).val().Solids())


def clear(first, second):
    amount = overlap(first, second)
    assert amount < .0001, f'Unexpected overlap of {amount:.5f} mm³'


def checks():
    pin = bolt()
    mounted = thumb_pad(deflection=0)
    front = fascia()
    left_guide, lid_eye, right_guide = receivers()
    clear(mounted, pin)
    clear(pin, front)
    for step in range(17):
        delta = (step*TRAVEL/16, 0, 0)
        clear(mounted.translate(delta), front)
        shifted_pin = pin.translate(delta)
        clear(shifted_pin, front)
        clear(shifted_pin, left_guide)
        clear(shifted_pin, right_guide)
        clear(shifted_pin, lid_eye)
        clear(mounted.translate(delta), right_guide)
    # Square shoulders are a positive stop against pulling the pad out.
    assert overlap(mounted.translate((0, .42, 0)), pin) > .05
    # The neck binds at both stroke limits without help from the lid.
    for overtravel in (-1.0, TRAVEL+1.0):
        assert overlap(mounted.translate((overtravel, 0, 0)), front) > .03
    # The bolt sits behind the fascia. Its bulk cannot pass out through the slit.
    assert overlap(pin.translate((0, .7, 0)), front) > .6
    # The pressed-in tip shape must clear during assembly. Actual strain and
    # recovery of the pad material are outside this rigid proxy.
    compressed = thumb_pad(deflection=TAB_DEFLECTION)
    for step in range(12):
        candidate = compressed.translate((0, 4.5*(1-step/11), 0))
        clear(candidate, pin)
        clear(candidate, front)
    clear(compressed, pin)
    clear(compressed, front)
    # Check that the lid eye lifts free only after the bolt has retracted.
    assert overlap(pin, lid_eye.translate((0, 0, 1.0))) > 10
    parked = pin.translate((TRAVEL, 0, 0))
    for lift in (0, .5, 1, 2, 3, 6, 12):
        clear(parked, lid_eye.translate((0, 0, lift)))
    # The receiver socket is clear of the two load-transfer planes.
    for x in (-18.75, -11.75):
        sample = box(x, 0, 0, .02, 6, 7)
        assert abs(overlap(pin, sample)/.02 - 5.0*PIN_HEIGHT) < .05



def mounted_view():
    return Inspection(
        result,
        View(Camera((0, 0, 1), up=(0, 1, 0)),
             frame=Frame(Region.around((-4, 1.5, 0), (58, 16, 4))),
             section=Section((0, 0, 0), (0, 0, 1), mode='cutaway', keep='negative'),
             colors=(('bolt', '#327664'), ('pad', '#933f22'), ('fascia', '#657973'))),
        title='Permanent thumb pad',
        purpose='The two snap tabs seat behind internal shoulders on the bolt.',
    )


result = (
    cq.Assembly(name='recessed_pad_capture_fixture')
    .add(bolt(), name='bolt')
    .add(thumb_pad(deflection=0), name='pad')
    .add(fascia(), name='fascia')
)


def load_view():
    left, eye, right = receivers()
    load_path = (
        cq.Assembly(name='recessed_lock_load_path')
        .add(left, name='left_guide').add(right, name='right_guide')
        .add(eye, name='lid_eye').add(bolt(), name='bolt')
    )
    return Inspection(
        load_path,
        View(Camera((0, 1, 0), up=(0, 0, 1)),
             frame=Frame(Region.around((-6, 0, 0), (48, 12, 17))),
             section=Section((0, 0, 0), (0, 1, 0), mode='cutaway', keep='negative'),
             colors=(('left_guide', '#657973'), ('right_guide', '#657973'),
                     ('lid_eye', '#486d93'), ('bolt', '#327664'))),
        title='Locked crossbolt',
        purpose='The lid eye bears against the bolt between the two body guides.',
    )


inspections = {'mounted': mounted_view, 'load-path': load_view}

if __name__ == '__main__':
    checks()
