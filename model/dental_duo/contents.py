"""Measured envelope and illustrative styling are kept separate from print geometry."""
from math import sqrt

import cadquery as cq

from model.dental_duo.design import BRUSH_Y, BRUSH_Z, PASTE_Y, FLOOR, X, extent


def cylinder(x0, x1, y, z, diameter):
    return cq.Solid.makeCylinder(diameter/2., x1-x0, (x0, y, z), X)


def brush_gauge(diameter):
    """The V moves a larger cylinder slightly upward. Do not invent a neck offset."""
    if diameter not in (27., 30.):
        raise ValueError(diameter)
    h = BRUSH_Z + (diameter-27.)/2*sqrt(1.25)
    handle = cylinder(-127.5, 37.5, BRUSH_Y, h, diameter)
    head = extent(37.5, 127.5, BRUSH_Y-7.5, BRUSH_Y+7.5, h-12.5, h+12.5).val()
    return handle, head


def tube_gauge(length):
    """User's overall box and a separate, deliberately larger design screen."""
    if length == 160:
        w, h = 55., 40.
    elif length == 200:
        w, h = 60., 44.
    else:
        raise ValueError(length)
    return extent(-114., -114.+length, PASTE_Y-w/2., PASTE_Y+w/2., FLOOR, FLOOR+h).val()


def display_parts():
    """The 62/28 neck split, taper, button and cap length are only visual cues."""
    y, z = BRUSH_Y, BRUSH_Z
    handle = (cq.Workplane('YZ', origin=(-127.5, y, z)).circle(13.5)
              .extrude(165.).edges('<X').fillet(2.).edges('>X').fillet(4.5))
    button = (cq.Workplane('XY', origin=(-12.5, y, z+12.5))
              .slot2D(17., 10.).extrude(1.9).edges('>Z').fillet(.8))
    neck = cq.Solid.makeCone(7., 4.5, 63.5, (37.5, y, z), X)
    head = (extent(99.5, 127.5, y-7.5, y+7.5, z-6.5, z+1.)
            .edges('|Z').fillet(7.2).edges('|X').fillet(1.4))
    bristles = (extent(101.5, 125.5, y-6., y+6., z+1., z+12.5)
                .edges('|Z').fillet(5.8).edges('>Z').fillet(.55))
    tube = cq.Workplane('YZ', origin=(-114., PASTE_Y, FLOOR+20.))
    # Ruled stations avoid loft overshoot outside the stated box.
    for i, (dx, ry, rz) in enumerate(((0., 27.5, 1.4), (5., 27.5, 2.),
                                      (54., 26., 15.), (45., 23., 20.),
                                      (25., 22., 20.), (9., 16., 16.))):
        tube = (tube.workplane(offset=dx) if i else tube).ellipse(ry, rz)
    paste = tube.loft(ruled=True)
    cap = (cq.Workplane('YZ', origin=(24., PASTE_Y, FLOOR+20.))
           .circle(15.).extrude(22.).edges('>X').fillet(2.))
    return dict(handle=handle.val(), button=button.val(), neck=neck,
                head=head.val(), bristles=bristles.val(), paste=paste.val(), cap=cap.val())
