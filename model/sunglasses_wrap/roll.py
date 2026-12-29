"""Impose two circular bends. Compare installed parts, not a spring prediction."""
from functools import cache
from math import cos, sin, pi
import cadquery as cq
from model.sunglasses_wrap import wrap as w

QUARTER = pi/2


def elbow(start, theta, angle, t0, t1, half):
    """Sweep the inside and outside of the web about its reference line."""
    y, z = start
    def at(phi, offset):
        delta = offset - w.OFFSET
        if not angle:
            return (y + delta*cos(theta) - phi*w.LENGTH*sin(theta),
                    z + delta*sin(theta) + phi*w.LENGTH*cos(theta))
        r = w.LENGTH/angle
        a = theta + phi*angle
        return y + (r+delta)*cos(a) - r*cos(theta), z + (r+delta)*sin(a) - r*sin(theta)

    p = cq.Workplane('YZ', origin=(-half, 0, 0)).moveTo(*at(0, t0))
    if angle:
        p = p.threePointArc(at(.5, t0), at(1, t0)).lineTo(*at(1, t1))
        p = p.threePointArc(at(.5, t1), at(0, t1))
    else:
        p = p.lineTo(*at(1, t0)).lineTo(*at(1, t1)).lineTo(*at(0, t1))
    return p.close().extrude(2*half), at(1, w.OFFSET)


def put(part, at, u, angle):
    shifted = w.upright(part).translate((0, -w.SKIN-w.OFFSET, -w.ORIGIN-u))
    return shifted.rotate((0, 0, 0), (1, 0, 0), angle*180/pi).translate((0, *at))


@cache
def upper(rear, short):
    half = w.TEST if short else w.SHEET
    root, top, _ = w.flats(short=short)
    heel, a = elbow((w.SKIN+w.OFFSET, w.BEND), 0, rear, 0, 1.6, half)
    roof = put(w.roof(short=short), a, w.ROOF, rear)
    pad = put(top, a, w.ROOF, rear)
    b = a[0]-70*sin(rear), a[1]+70*cos(rear)
    return dict(anchor=w.upright(root), heel=heel, pad=pad, roof=roof), b


def curled(rear=90., front=90., *, short=False):
    a, b = rear*pi/180, front*pi/180
    top, corner = upper(a, short)
    curl, start = elbow(corner, a, b, 0, 1.2, w.TEST if short else w.SHEET)
    face = put(w.flats(short=short)[-1], start, w.FACE, a+b)
    panel = put(w.visor(short=short), start, w.FACE, a+b)
    return dict(**top, curl=curl, face=face, visor=panel)
