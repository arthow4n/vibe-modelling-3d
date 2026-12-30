"""Three captive spindles in a curled brush. All dimensions in print coordinates."""
from math import cos, exp, pi, radians, sin, tau

import cadquery as cq

from model.squirrel.skin import skin
from model.squirrel_flick.motion import FIRST, PITCH, PRINT, REST, TRAVEL, arranged, turn

# A central spindle prints right from the plate. A ring grows around it.
# The large end opens into a sculpted cap above the ring.
RIM = 10.10
GAP = .46
LAND = 10.60
WAIST = 2.45
FLARE = .90
SPINDLE = ((3.95, -1), (3.95, .38), (WAIST, 2.24), (WAIST, 4.))
LOWER_DIRECTION = 105.
SIDE_TAB = 7.2


def revolve(profile, angle=360.):
    return (cq.Workplane('XZ').polyline(profile).close()
            .revolve(angle, (0, 0), (0, 1)).val())


def cutter(i, ring):
    """Keep the incoming and outgoing shoulders in separate angular sectors."""
    folded = 180+(REST[i-1] if i else LOWER_DIRECTION)-REST[i]
    raised = 360-folded-TRAVEL[i]
    # Bring the free corner of the outer shoulder towards the shaft.
    # An equal split left a new island on the first pin at layer 24.
    ahead, behind = (60., 66., 71.)[i], (55., 51., 20.)[i]
    if ring:
        ahead, behind = folded-ahead, raised-behind
    outside = revolve([(RIM, -2), (125, -2), (125, 35), (RIM, 35)],
                      360-ahead-behind)
    if ring:
        bearing = revolve([(0, -1), *((r+GAP, z) for r, z in SPINDLE),
                           (WAIST+GAP+FLARE*(LAND-4), LAND),
                           (RIM+GAP, LAND), (RIM+GAP, 35), (0, 35)])
        return bearing, turn(outside, 180+behind)
    relief = revolve([*SPINDLE, (RIM+GAP, 4+(RIM+GAP-WAIST)/FLARE), (RIM+GAP, -1)])
    return relief, turn(outside, ahead)


def trim(shape, i, ring, centre=(0, 0), angle=0):
    for tool in cutter(i, ring):
        shape = shape.cut(turn(tool, angle).translate((*centre, 0)))
    return shape.clean()


# Cross sections parallel to the bed. The flat underside keeps the pin,
# both links and the narrow tab on the same first layer.
SECTIONS = (
    (0, 7.75, .0), (.8, 8.44, .0), (2.9, 10.23, .0),
    (5.8, 11.84, .10), (8., 12.35, .37), (11.4, 12.63, .67),
    (14.2, 12.41, .83), (16.6, 11.69, .92),
    (18.6, 10.36, 1.), (20.36, 8.6, 1.), (21.9, 6., .94),
    (22.75, 3.9, .65), (23.3, 1.4, .18), (23.31, .46, .0)
)


def tuft(i):
    """Side outline of a lock, with long grooves trailing towards the tip."""
    rings = []
    last = i == 2
    for j, (h, r, depth) in enumerate(SECTIONS):
        # The tip dies away to a soft point. Keep full room for the spindle.
        start = .0
        end = PITCH[i] if not last else 17.85-max(0., h-13)*.29
        if h > 18:
            start += .39*(h-18)
        crown = .0 if not last else .12*max(0, h-14)
        ring = []
        # Two semicircles with a widening middle and a slight kick at the end.
        contour = [(0., pi/2+pi*k/22) for k in range(23)]
        contour += [(k/12, 3*pi/2) for k in range(1, 12)]
        contour += [(1., -pi/2+pi*k/22) for k in range(23)]
        contour += [(1-k/12, pi/2) for k in range(1, 12)]
        for t, u in contour:
            long = cos(u)
            width = r*(1-.017*i)
            if last:
                width *= 1.-.735*t*t
            x = start*(1-t)+end*t + width*long*(1.+.47*t if last else 1.)
            y = width*sin(u)+(.9+.28*i)*sin(t*pi) - (-.83*t*t if last else 0)
            a = (x+10.)/40
            relief = 0.
            for left, base, run, lean, amplitude in [
                    (1, 4.4, 9.3, .11, 1.14), (1, 12., 10., -.15, 1.7),
                    (-1, 11., 9.6, .18, 1.48), (-1, 17.6, 7.3, .18, 1.2)]:
                q = (h-base)/run
                if abs(q) < 1 and left*y > 0:
                    slope = q+.45*a+.24*sin(4*a+i)-.1*i+lean
                    relief += (exp(-(slope/.24)**2)-2*exp(-(slope/.138)**2))*amplitude*(1-q*q)
            y += sin(u)*depth*(relief+.31*sin(.47*x-h*.52+i))
            # Fur partings sweep over the rounded face. Reduce the relief
            # before the spindle and the two planar end rings.
            blend = (1.-exp(-max(0., h-13.)**2/16))*depth
            wave = .22*cos(.7*y-.21*x) + .25*sin(1.17*y-.13*x)
            for x0, run, y0, drift, amplitude in [
                    (2., 12., -3.1, 1.8, 1.6), (7.5, 14., 2.4, -1.35, 1.8),
                    (13., 11., -7.2, 1.45, 1.6), (19., 11., -1.94, .94, 1.5),
                    (18., 10., 6.9, -1.34, 1.85)]:
                q = (x-x0)/run
                if abs(q) < 1:
                    offset = y-y0-drift*q-.66*q*q-.45*i
                    wave += amplitude*(1-q*q)*(exp(-(offset/2.5)**2)-2*exp(-(offset/1.2)**2))
            ring.append((x, y, h-crown+blend*wave))
        rings.append(ring)
    return skin(rings)


def smooth(shape, count, radius):
    # Round only the outside of each radial stop. Retain the flat deep
    # inside for contact. The ring and spindle keep their own clearance.
    edges = [edge for face in shape.Faces()
             if face.geomType() == 'PLANE' and abs(face.normalAt().z) < .1
             for edge in face.Edges()
             if edge.geomType() == 'BSPLINE' and edge.Length() > 9]
    if len(edges) != count:
        raise ValueError('Check the ends of the fur locks')
    solid, = shape.Solids()
    return solid.fillet(radius, edges)


def link(i):
    shape = trim(tuft(i), i, False)
    if i < 2:
        shape = trim(shape, i+1, True, (PITCH[i], 0))
    return smooth(shape, 4 if i < 2 else 2, .5 if i == 1 else .78)


def stem():
    # Coordinates are (h, startX, startZ, topX, topZ, lower and upper radii).
    # Make the low end slim, then let the brush spread around the first bearing.
    rings = []
    for h, width, relief in SECTIONS:
        ring = []
        arc = [(0., pi+pi*k/20) for k in range(21)]
        arc += [(k/12, 0.) for k in range(1, 12)]
        arc += [(1., pi*k/20) for k in range(21)]
        arc += [(1-k/12, pi) for k in range(1, 12)]
        a = max(0., (h-6.)/17.31)
        low = 13.1 + (13.*a if a else 0.)
        x0 = 34.70+4.4*a - 2.12*max(0., 1-h/5.6)
        for t, u in arc:
            # Slope away from the back before curling in over the shoulders.
            c = sin(t*pi)
            z = low*(1-t)+FIRST[1]*t
            x = x0*(1-t)+FIRST[0]*t+4.05*c
            r = width*(.33+.67*t+.16*c)
            wave = .47*sin(z*.32+h*.61)+.31*cos(z*.74-h*.5)
            x += (r + relief*wave)*cos(u)
            z += r*sin(u)
            blend = (1.-exp(-max(0., h-13.)**2/16))*relief
            groove = x-39-.21*(z-34.)+ .026*(z-34.)**2
            wave = 0.
            for c0 in (-4., .1, 5.2):
                wave += 1.4*(exp(-((groove-c0)/2.8)**2)-2*exp(-((groove-c0)/1.44)**2))
            ring.append((x, z, h+blend*wave))
        rings.append(ring)
    return skin(rings)


def heel():
    """A downturned hook. Slide it through the high passage, then lower."""
    points = [(15.2, 6.4), (19.5, 6.4), (19.5, 10), (32., 10),
              (34.45, 11.95), (34.45, 18.), (31.7, 16.), (30.8, 14.8), (15.2, 14.8)]
    tab = cq.Workplane('XY').polyline(points).close().extrude(SIDE_TAB)
    return tab.edges('|Z').fillet(.48).val()


def base():
    shape = trim(stem(), 0, True, FIRST, LOWER_DIRECTION)
    return smooth(shape, 2, .78).fuse(heel()).clean()


def brush():
    return arranged([base(), *map(link, range(3))], PRINT)
