"""Lookout's removable brush. World +X points rearwards, Z up, mm.

The two short journals belong to the hips. The bearing is part of the
brush. Local coordinates put their common axis through the origin with
the brush standing at its raised stop. In print the heel rests on Z=0.
"""
from dataclasses import dataclass
from math import cos, radians, sin, sqrt, tan

import cadquery as cq


PIVOT = (23.3, 0., 17.8)
AXLE = (0, 1, 0)
ZERO = (0, 0, 0)


@dataclass(frozen=True)
class Joint:
    arc: float = 28.
    release: float = 12.
    incline: float = 69.
    thickness: float = 3.8
    side: float = .22
    heel: float = 4.8
    radius: float = 2.5
    flat: float = 1.2
    radial: float = .21
    track: float = .23
    projection: float = 1.4
    lip: float = -6.45
    toe: float = -7.8
    bevel: float = .22
    # The folded sole crosses the raised seat plane at heel*tan(arc/2)
    # = 1.197 mm. A land starting at 1.05 trapped the leading edge.
    land: tuple[float, float] = (1.54, 3.35)
    pad: tuple[float, float] = (4.5, 9.1)

    @property
    def cheek(self):
        return self.thickness/2 + self.side

    @property
    def entry(self):
        """Slope of the extraction line in the raised brush frame."""
        return self.incline - self.arc + self.release

    def pull(self, distance):
        slope = radians(self.incline)
        return distance*cos(slope), 0., distance*sin(slope)


FIT = Joint()


def section(points, width):
    """Prism symmetric about Y=0, given its XZ outline."""
    return cq.Workplane('XZ').polyline(points).close().extrude(width/2, both=True).val()


def turn(shape, angle):
    return shape.rotate(ZERO, AXLE, angle) if angle else shape


def key(half, direction, width):
    return turn(section([(-half, -9), (half, -9), (half, 9), (-half, 9)], width),
                90-direction)


def journals(fit=FIT):
    """Opposed pivot ends, with the underside rising in from each cheek."""
    h, r = fit.cheek, fit.radius
    pin = cq.Solid.makeCylinder(r, 2*h+2, (0, -h-1, 0), AXLE)
    stock = pin.intersect(key(fit.flat, fit.incline, 2*h+3))
    tip = h - fit.projection
    rise = cq.Workplane('YZ').polyline([
        (tip, -r+fit.projection), (h+.2, -r-.2), (h+2, -r-.2),
        (h+2, r+1), (tip, r+1)
    ]).close().extrude(6, both=True).val()
    end = stock.intersect(rise)
    return end.fuse(end.mirror('XZ'))


def pocket(fit=FIT):
    """Two stop faces below the bearing and a rounded mouth up the back."""
    h, a, half = fit.heel, radians(fit.arc), fit.cheek

    def slope(x):
        return x*tan(a) - h/cos(a)

    lip = fit.lip
    rim = section([
        (-8, slope(-4.8)), (-4.8, slope(-4.8)), (-1.6, slope(-1.6)),
        (fit.land[0], -h), (fit.land[1], -h), (9, -h-1.6), (22, -h-1.6),
        (22, 32), (lip+32/tan(radians(fit.incline)), 32), (lip, 0), (-8, -2.4)
    ], 2*half)
    rounding = []
    for edge in rim.Edges():
        b = edge.BoundingBox()
        roof = b.zlen > 20 and b.xmin < 0
        floor = b.xmin > 3 and b.zmin < -h-1 and 1 < b.zlen < 2
        if b.ylen < .001 and (roof or floor):
            rounding.append(edge)
    if len(rounding) != 4:
        raise ValueError('Expected two edges along each lip')
    return rim.fillet(1.7, rounding)


def receive(rump, fit=FIT):
    """Round the exposed mouth without softening stops or journals."""
    cut = rump.cut(pocket(fit).translate(PIVOT))
    rim = [edge for edge in cut.Edges() if edge.BoundingBox().zlen > 10
           and abs(edge.BoundingBox().ymin-fit.cheek) < .01
           and edge.BoundingBox().xmin > 19]
    if len(rim) != 1:
        raise ValueError('Could not identify the right side of the mouth')
    return cut.fillet(.65, rim).fuse(journals(fit).translate(PIVOT))


def bearing(fit=FIT):
    h, width = fit.heel, fit.thickness
    # At rest a high face bears on the front wall while the toe bears
    # on the inclined floor. They can support the brush without relying
    # on pin friction. The high face retreats as soon as the brush rises.
    u = radians(fit.incline-fit.arc)
    constant = fit.lip*sin(radians(fit.incline))

    def contact(along):
        return along*cos(u)+constant*sin(u), along*sin(u)-constant*cos(u)

    stock = section([
        (fit.toe, -h), (9, -h), (12, 4.8), (9.5, 6.87), (5.45, 9.12),
        contact(fit.pad[1]), contact(fit.pad[0]), (-2.5, 4.15), (-4.6, 1.4), (-6.3, -.8)
    ], width)
    soft = [edge for edge in stock.Edges()
            if edge.BoundingBox().ylen < .001 and edge.BoundingBox().zmin > -h+.1]
    stock = stock.fillet(1.62, soft)
    bore = cq.Solid.makeCylinder(fit.radius+fit.radial, 8, (0, -4, 0), AXLE)
    # The unsupported top of the round bore drew tree support through
    # the working opening. Tangents leave a short, bridgeable crown.
    radius, slope = fit.radius+fit.radial, .87
    side = radius*slope/sqrt(1+slope**2)
    top = radius*sqrt(1+slope**2)
    crown = section([(-side, .1), (side, .1), (side, top-slope*side),
                     (0, top),
                     (-side, top-slope*side)], 8)
    channel = turn(section([
        (-fit.flat-fit.track, 0), (fit.flat+fit.track, 0),
        (fit.flat+fit.track, -12), (-fit.flat-fit.track, -12)
    ], 8), 90-fit.entry)
    cut = stock.cut(bore.fuse(channel, crown)).clean()
    # Allow for the spread of the first deposited layer on both toe pads.
    bed = [edge for edge in cut.Edges() if edge.BoundingBox().zmax < -h+.001]
    return cut.chamfer(fit.bevel, None, bed)


def pose(angle, distance=0., fit=FIT):
    """From the bed placement to an assembled pose or the release line."""
    shift = tuple(x+y for x, y in zip(PIVOT, fit.pull(distance), strict=True))
    return cq.Location(shift, AXLE, angle-fit.arc) * cq.Location((0, 0, -fit.heel))


def placed(tail, angle, distance=0., fit=FIT):
    return tail.moved(pose(angle, distance, fit))


def assembly(body, tail):
    return (cq.Assembly(name='lookout').add(body, name='body')
            .add(tail, name='tail', loc=pose(0)))
