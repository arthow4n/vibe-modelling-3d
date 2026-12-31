"""Small geometric tests for a hand-loaded press and the two brush sizes.

No elastic material law. Measure the prescribed path on the free profile
before using it in the viewer. Keep the rigid interference tests independent.
"""
from functools import cache
from math import ceil, sqrt

import cadquery as cq

from model.dental_duo import contents as ref, design as d


@cache
def profile():
    """Sample both outer and inner contours of a real rounded jaw."""
    _, _, jaw = d.nest(d.CLIPS[0])
    path = []
    for edge in jaw.faces('>X').edges().vals():
        n = max(2, ceil(edge.Length()/.08))
        for i in range(n):
            point = edge.positionAt(i/n)
            if point.z > d.FLOOR:
                path.append((point.y-d.BRUSH_Y, point.z,
                             d.spring_shift(1., 30.25, point.z)))
    return path


def opening(diameter, lift):
    """Minimum assumed outward displacement at Z=30.25, per jaw.

    Clear each sampled point of the clip at the requested lift. For the
    whole straight exit, the widest chord passes every point above the
    seated centre. Clip curvature and axis tilt during bending are unknown.
    """
    handle, _ = ref.brush_gauge(diameter)
    centre = handle.Center().z
    gap = 0.
    for y, z, factor in profile():
        height = max(centre-z, 0.) if lift is None else centre+lift-z
        chord = sqrt(max(0., (diameter*.5)**2-height**2))
        gap = max(gap, (chord-y)/factor)
    return gap


def strain(thickness, displacement, length):
    """Ideal straight cantilever, point-load approximation, percent."""
    return 150.*thickness*displacement/length**2


def thumb(variant, *, pressed, radius=8.5):
    """Contact at X centre. The ball represents a local pad, not a hand.

    Tangent search on the actual polygonal boss, extruded along X. Minimise
    along each section edge in the central YZ plane. Verify in 3D below.
    """
    x = d.HOOKS[variant]
    z = 36.1 if variant == 'cove' else 26.8
    leaf = d.leaf(variant, pressed=pressed).val()
    plane = cq.Plane(origin=(x, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0))
    section = cq.Workplane(plane).newObject([leaf]).section()
    eye = []
    for edge in section.edges().vals():
        if edge.Center().y > -52. or edge.BoundingBox().zmax < z-radius:
            continue
        n = max(2, ceil(edge.Length()/.04))
        for i in range(n+1):
            p = edge.positionAt(i/n)
            if abs(p.z-z) < radius:
                eye.append(p.y-sqrt(radius**2-(p.z-z)**2))
    centre = min(eye)
    ball = cq.Solid.makeSphere(radius, (x, centre, z), angleDegrees1=-90, angleDegrees2=90)
    return ball, centre+radius, ball.distance(leaf)


def pin_test():
    """Only the split tips. Independently test them on a round 4.16 bore.

    The round passage is conservative inside the peaked bore. Shift each
    tip towards the slit by 0.42 mm. A matched shoulder
    without the flats is the failed control.
    """
    tip = d.printed_pin().val().intersect(d.extent(-3., 3., -3., 3., 29.8, 33.).val())
    bore = cq.Solid.makeCylinder(2.08, 6., (0., 0., 28.))
    def squeeze(shape, shift):
        legs = sorted(shape.Solids(), key=lambda s: s.Center().x)
        if len(legs) != 2:
            raise ValueError('Two independent tip sections required')
        return cq.Compound.makeCompound([leg.translate((sign*shift, 0., 0.))
                                         for leg, sign in zip(legs, (1., -1.))])
    old = cq.Solid.makeCylinder(2.4, .5, (0, 0, 30.05))
    old = old.cut(d.extent(-.55, .55, -3., 3., 29., 32.).val())
    return dict(relaxed_outside_mm3=tip.cut(bore).Volume(),
                round_control_mm3=squeeze(old, .42).cut(bore).Volume(),
                squeezed_outside_mm3=squeeze(tip, .42).cut(bore).Volume(),
                slit_after_mm=1.1-2*.42)


def jaw_test(diameter):
    """Compare motion against both the divider and the rail wall."""
    h, _ = ref.brush_gauge(diameter)
    centre = h.Center().z
    pad, left, right = d.nest(d.CLIPS[0])
    travel = opening(diameter, None)
    section = profile()
    # The motion field and renderer use Z=30.25 as a common displacement
    # station. Read the actual excursion at the narrowest mouth as well.
    _, throat_z, factor = min(section)
    return dict(diameter_mm=diameter, centre_z_mm=centre,
                throat_mm=2*min(y for y, z, factor in section),
                seat_gap_mm=h.distance(pad.val()),
                relaxed_jaw_overlap_mm3=sum(h.intersect(p.val()).Volume() for p in (left, right)),
                seated_spread_mm=opening(diameter, 0.),
                maximum_spread_mm=travel, throat_z=throat_z,
                throat_spread_mm=travel*factor, relaxed_gap_mm=h.distance(right.val()),
                ideal_strain_percent=strain(1.5, travel, 30.25-d.FLOOR),
                divider_margin_mm=min(d.BRUSH_Y-y-factor*travel-12.95
                                      for y, z, factor in section if z <= 22.),
                rear_margin_mm=min(51.-d.BRUSH_Y-y-factor*travel
                                   for y, z, factor in section if z <= 23.6),
                seat_drop_control_mm3=h.translate((0, 0, -.25)).intersect(pad.val()).Volume(),
                lift_blocked_mm3=h.translate((0, 0, throat_z-centre)).intersect(right.val()).Volume())
