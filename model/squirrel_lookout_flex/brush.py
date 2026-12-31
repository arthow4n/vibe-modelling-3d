"""Side-printed key and sculpted underside on Flick's three captive joints."""
from dataclasses import replace
from math import cos, exp, pi, radians, sin

import cadquery as cq

from model.squirrel.skin import skin
from model.squirrel_flick import brush, motion
from model.squirrel_lookout.joint import FIT, PIVOT, section, turn
from model.squirrel_lookout_flex.motion import FIRST, ROCK, SIDE, UNLOCK, chain

# Orient the open slot across the loaded pivots. A flat-printed eye needs
# neither Lookout's pitched roof nor its brim relief at the heel.
KEY = replace(FIT, release=FIT.arc-UNLOCK, radial=.27, track=.24)


def tongue():
    f = KEY
    heel = section([(f.toe, -f.heel), (-4., -f.heel), (-3., -4.16),
                    (-.8, -4.16), (1.54, -f.heel), (9., -f.heel), (15.6, -2.7),
                    (18., 6.7), (14.2, 8.6), (7.2, 6.55), (1., 6.95),
                    (-2.45, 4.1), (-4.65, 1.35), (-6.2, -.8)], f.thickness)
    edges = [e for e in heel.Edges() if e.BoundingBox().ylen < .001
             and e.BoundingBox().zmin > -f.heel+.1 and e.BoundingBox().zmax > 0]
    heel = heel.fillet(1.45, edges)
    # Centre the running clearance on the *withdrawal* pose. At the
    # rear stop the two sloping lands meet the corresponding faces of
    # the journals. The weight then pulls up on these lands and pushes
    # down on the rear sole. No spring or interference fit.
    a = radians(UNLOCK)
    centre = (ROCK*(1-cos(a)), 0., ROCK*sin(a))
    eye = cq.Solid.makeCylinder(f.radius+f.radial, 8., (0., -4., 0.), (0., 1., 0.)).translate(centre)
    w = f.flat+f.track
    slot = turn(section([(-w, 0), (w, 0), (w, -12), (-w, -12)], 8), 90-f.entry)
    b = f.cheek-f.radius
    underside = cq.Workplane('YZ').polyline([
        (-3, b-3), (-1.35, b-1.35), (1.35, b-1.35),
        (3, b-3), (3, 4), (-3, 4)]).close().extrude(6, both=True).val()
    cut = heel.cut(eye.intersect(underside).fuse(slot.translate(centre))).clean().translate(PIVOT)
    return cut.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, 0, SIDE))


def parting(x, y, length, angle, half, depth, bend):
    """A bowed, tapered crease. Leave a narrow crest at the top of the cut."""
    def leaf(h, shrink):
        def point(i):
            a = 2*pi*i/32
            u, v = cos(a), sin(a)
            return (length*u*shrink, half*v*shrink*(1-.38*u)+bend*(u*shrink)**2)
        points = [point(i) for i in range(32)]
        return cq.Workplane('XY', origin=(0., 0., h)).spline(points, periodic=True).close().val()

    void = cq.Solid.makeLoft([leaf(-.02, 1.), leaf(depth, .19)], ruled=True)
    return motion.turn(void, angle).translate((x, y, 0))


# Three creases on the stem, two per link. The last three sets use
# local link coordinates, before turning into the print pose.
CREASES = (
    ((42.75, 27.1, 9.0, 64., 1.55, .86, 1.31),
     (47.95, 30.75, 8.95, 71., 1.57, .81, 1.22),
     (51.45, 33.65, 5.85, 80., 1.25, .66, .64)),
    ((11.1, 3.6, 5.85, -4., 1.53, .88, -1.32),
     (12.1, -1.23, 5.21, 6., 1.44, .84, -.83)),
    ((11.9, 2.6, 5.4, -6., 1.55, .88, 1.15),
     (10.65, -2.12, 5.05, 2., 1.54, .86, .88)),
    ((11.3, 2.3, 5., -4., 1.52, .78, -.55),
     (12.15, -1.25, 4.7, 6., 1.36, .72, .49)))


def link(i):
    return brush.link(i).cut(*(parting(*row) for row in CREASES[i+1])).clean()


def stem():
    """Let the narrow lower end grow round the eye before the first full brush."""
    contour = [(0., pi+pi*k/20) for k in range(21)]
    contour += [(k/12, 0.) for k in range(1, 12)]
    contour += [(1., pi*k/20) for k in range(21)]
    contour += [(1-k/12, pi) for k in range(1, 12)]
    rows = []
    for h, width, relief in brush.SECTIONS:
        ring = []
        # Bring the lower lobe forward across the tongue. Preserve the
        # print-side outline, and fade to the original before the ring.
        a = max(0., (h-6.)/17.31)
        inset = exp(-((h-13.55)/3.85)**2)
        for t, u in contour:
            fade = max(0., 1-2*t)**2
            z = (17.4+11.5*a)*(1-t)+FIRST[1]*t-3.25*inset*fade
            x = (36.95+7.6*a)*(1-t)+FIRST[0]*t+4.0*sin(t*pi)-3.85*inset*fade
            r = width*(.398+.602*t+.198*sin(t*pi))
            wave = .47*sin(z*.32+h*.61)+.31*cos(z*.74-h*.5)
            x += (r + relief*wave)*cos(u)
            z += r*sin(u)
            blend = (1.-exp(-max(0., h-13.)**2/16))*relief
            groove = x-48.75-.56*(z-31.)+.023*(z-31.)**2
            wave = 0.
            for c0 in (-4., .1, 5.2):
                wave += 1.4*(exp(-((groove-c0)/2.8)**2)-2*exp(-((groove-c0)/1.44)**2))
            ring.append((x, z, h+blend*wave))
        rows.append(ring)
    return skin(rows)


def base():
    s = brush.trim(stem(), 0, True, FIRST, brush.LOWER_DIRECTION)
    sweep = brush.smooth(s, 2, .78).cut(*(parting(*row) for row in CREASES[0]))
    joined = sweep.fuse(tongue()).clean()
    if len(joined.Solids()) != 1 or joined.Volume() < sweep.Volume():
        raise ValueError("Check tongue union with stem")
    return joined


def tail():
    parts = [base()]
    for i, (p, angle) in enumerate(chain(motion.PRINT)):
        parts.append(motion.turn(link(i), angle).translate((*p, 0)))
    return parts
