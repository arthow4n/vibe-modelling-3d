"""Liner-compatible shell and captive transverse bolt, in assembly coordinates."""
from functools import cache

import cadquery as cq

from m1_design import box, prism, rounded_wire
from rotary_case_design import CURRENT as CASE
from rotary_r1_design import yz_prism
from rotary_refinement_design import seating_stops

WALL = 1.25
WALL_REDUCTION = 2.0 - WALL
WIDTH = CASE.width - 2 * WALL_REDUCTION
DEPTH = CASE.depth - 2 * WALL_REDUCTION
CORNER = 6.0 - WALL_REDUCTION

AXIS_Y = 34.0
AXIS_Z = CASE.seam
PIN_RADIUS = 4.45
BORE_RADIUS = 4.85
LEFT_EYE = (-33.5, -6.5)
CAP_EYE = (-6.0, 6.0)
RIGHT_EYE = (6.5, 13.0)
PIN_START = -33.8
PIN_END = 12.3
TRAVEL = 19.1
BUTTON_LOCK_X = -10.9
BUTTON_NOMINAL = 4.0
SLOT_FLOOR = -1.5
SLOT_POCKET = 4.3


def diamond(radius, start, end):
    """45-degree bore roof in both upright shell orientations."""
    y, z = AXIS_Y, AXIS_Z
    return yz_prism([(y-radius, z), (y, z-radius),
                     (y+radius, z), (y, z+radius)], start, end-start)


def eye(start, end, *, lid):
    # The diagonal foot starts below the hole in each part's print orientation.
    # Its root reaches the inner edge of the wall but stays outside the cavity.
    root_y = 24.25 if lid else 24.45
    outside = [(root_y, -16.5), (25.6, -16.5), (42., 0.0),
               (34., 8.0), (29., 8.0), (28., 3.4), (root_y, 3.4)]
    profile = [(y, AXIS_Z + (-z if lid else z)) for y, z in outside]
    support = yz_prism(profile, start, end-start)
    # On the far side of the seam only the exterior housing remains. A
    # shoulder at the seam joins each housing to its own shell wall.
    trim_start, trim_end = (AXIS_Z-9, CASE.rim) if lid else (CASE.rim, AXIS_Z+9)
    trim = box((start+end)/2, (24.+26.1)/2, (trim_start+trim_end)/2,
               end-start+2, 2.1, trim_end-trim_start)
    return support.cut(trim).cut(diamond(BORE_RADIUS, start-1, end+1))


def button_slot():
    # Open the exterior of the track upwards. The lower edge indexes the
    # stem while the full inboard half of the guide retains the bolt.
    x_mid = BUTTON_LOCK_X - TRAVEL/2
    floor = AXIS_Z + SLOT_FLOOR
    top = AXIS_Z + 9
    channel = box(x_mid, 39.75, (floor+top)/2, TRAVEL+SLOT_POCKET, 6.5, top-floor)
    for x in (BUTTON_LOCK_X, BUTTON_LOCK_X-TRAVEL):
        pocket = cq.Workplane('XZ', origin=(x, 43, AXIS_Z)).circle(SLOT_POCKET/2).extrude(7.5)
        channel = channel.union(pocket)
    return channel


@cache
def shells():
    """Keep the previous cavity, guide profile, seats and floor elevations."""
    d = CASE
    body = prism(WIDTH, DEPTH, CORNER, 0, d.seam).edges('<Z').fillet(2.6)
    body = body.union(prism(71.2, 48.2, 4., d.seam-.5, d.lap+.5))
    void_rows = (
        (2., 71.8, 48.8, 4.), (d.seam-6., 71.8, 48.8, 4.),
        (d.seam, 67.2, 44.2, 2.), (d.seam+d.lap+1., 67.2, 44.2, 2.),
    )
    body_void = cq.Workplane(obj=cq.Solid.makeLoft(
        [rounded_wire(w, h, r, z) for z, w, h, r in void_rows], ruled=True))
    body = body.union(eye(*LEFT_EYE, lid=False)).union(eye(*RIGHT_EYE, lid=False))
    body = body.cut(body_void).cut(button_slot())
    for stop in seating_stops(d):
        body = body.union(stop)

    cap = prism(WIDTH, DEPTH, CORNER, d.rim, d.length-d.rim).edges('>Z').fillet(2.6)
    cap_void = prism(
        71.2 + 2*d.guide_clearance, 48.2 + 2*d.guide_clearance,
        4. + d.guide_clearance, d.rim-1., d.length-d.rim-1.,
    )
    cap = cap.union(eye(*CAP_EYE, lid=True)).cut(cap_void)
    return body.clean(), cap.clean()


@cache
def bolt():
    blank = diamond(PIN_RADIUS, PIN_START, PIN_END).faces('|X').edges().chamfer(.6)
    # The socket is in the guide tail, outside the two locked shear planes.
    entry_y = AXIS_Y + PIN_RADIUS
    # Straight entry plus an internal relief for the button's flexible barb.
    entry = cq.Workplane('XZ', origin=(BUTTON_LOCK_X, entry_y+.2, AXIS_Z)).circle(1.85).extrude(2.2)
    relief = cq.Workplane('XZ', origin=(BUTTON_LOCK_X, entry_y-1.9, AXIS_Z)).circle(2.15).extrude(1.5)
    return blank.cut(entry.union(relief)).clean()


def button_print():
    """Soft push-on thumb button. The flat thumb face goes on the bed."""
    head = cq.Workplane('XY').circle(3.6).extrude(2.4).edges('>Z').chamfer(.4)
    neck = cq.Workplane('XY', origin=(0, 0, 2.35)).circle(BUTTON_NOMINAL/2).extrude(6.15)
    barb = (cq.Workplane('XY', origin=(0, 0, 8.4)).circle(2.12)
            .workplane(offset=1.5).circle(1.58).loft(ruled=True))
    return head.union(neck).union(barb).clean()


def installed_button(travel=0.):
    # The printed stem points toward the bolt as it passes through the guide.
    return (button_print().rotate((0, 0, 0), (1, 0, 0), 90)
            .translate((BUTTON_LOCK_X + travel, 44.6, AXIS_Z)))


def fit_pose(*, travel, lift):
    body, cap = shells()
    return body, cap.translate((0, 0, lift)), bolt().translate((travel, 0, 0))


def rigid_layout():
    body, cap = shells()
    pin = bolt().rotate((0, AXIS_Y, AXIS_Z), (1, AXIS_Y, AXIS_Z), 45)
    pin = pin.translate((0, -AXIS_Y, -pin.val().BoundingBox().zmin))
    return (cq.Assembly(name='lightweight_dental_shell_and_lock')
            .add(body.translate((53, 58, 0)), name='body')
            .add(cap.rotate((0, 0, 0), (1, 0, 0), 180)
                 .translate((143, 58, CASE.length)), name='lid')
            .add(pin.translate((85, 115, 0)), name='transverse_bolt'))
