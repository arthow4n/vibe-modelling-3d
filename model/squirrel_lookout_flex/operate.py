"""Reopen the delivered brush and test its physical stops and escape routes."""
import json
from math import atan2, cos, pi, radians, sin
import sys

import cadquery as cq
import numpy as np

from assembly_geometry import PairRequirement
from model.squirrel_flick.operate import BLOCK, FREE, NAMES, SEATED, meet
from model.squirrel_lookout.joint import PIVOT, journals
from model.squirrel_lookout_flex.brush import KEY
from model.squirrel_lookout_flex.motion import DRAW, FIT, ROCK, UNLOCK, from_bed, installed, motion
from model.squirrel_lookout_flex.parts import components


def pins():
    parts = components('tail')
    results = {}
    for i, stop in enumerate(motion.TRAVEL):
        def probe(angle, requirement, axial=0.):
            bends = list(motion.PRINT)
            bends[i] = angle
            pair = list(from_bed(parts, bends))[i:i+2]
            return meet(pair[0], pair[1].translate((0, 0, axial)), requirement,
                        f'Joint {i+1}, {angle:g} degrees, axial {axial:g} mm')
        print_angle = motion.PRINT[i]
        gap = probe(print_angle, PairRequirement('Printed apart', min_gap_mm=.3))
        for end in (0., stop):
            probe(end, SEATED)
        # One upstream rotation moves the two solids together.
        interior = sorted({turns[i] for _, turns in motion.POSES}-{0., print_angle})
        for angle in interior:
            probe(angle, FREE)
        probe(print_angle, FREE, -.49)
        probe(print_angle, FREE, .55)
        blocked = {name: round(probe(a, BLOCK, z).overlap_mm3, 5)
                   for name, a, z in [('below', -1., 0.), ('above', stop+1, 0.),
                                      ('through_bed', print_angle, -1.5),
                                      ('out_of_ring', print_angle, 1.5)]}
        results[NAMES[i+1]] = dict(gap_on_bed_mm=round(gap.gap_mm, 6), stops_deg=[0., stop],
            checked_deg=interior, free_axial_mm=[-.49, .55], blocked_mm3=blocked)
    return results


def obstruction(body, stem):
    """A planar barrier in the actual eye, even with a drifting pull.

    Every edge of the winding loop except the gate is solid. On the gate
    the convex journal contains at least one endpoint whenever it contains
    both at the midpoint. Test the latter analytically, including the bevel.
    """
    if journals().translate(PIVOT).cut(body).Solids():
        raise ValueError('Body missing part of the journal')
    a = radians(UNLOCK)
    b = radians(KEY.entry)
    centre = ROCK*np.array([1-cos(a), sin(a)])
    tangent = np.array([cos(b), sin(b)])
    normal = np.array([sin(b), -cos(b)])
    # Allow .09 mm removed from each parallel slot face, and .06 mm
    # loss at each pivot boundary. This is a sensitivity case.
    width = KEY.flat+KEY.track+.09
    first = centre-width*normal-2.38*tangent
    last = centre+width*normal-4.58*tangent
    loop = np.array([first, (-4., -1.), (-3.4, .65), (-2.5, 2.4), (-1.7, 3.55),
                     (0., 4.18), (2.3, 3.9), (3.48, 1.58), (3.5, -1.45),
                     (2., -3.4), (.3, -3.45), last])
    for y in (-1.69, 1.69):
        def point(pair):
            return PIVOT[0]+pair[0], y, PIVOT[2]+pair[1]
        winding = 0.
        for i, (p, q) in enumerate(zip(loop, np.roll(loop, -1, axis=0), strict=True)):
            winding += atan2(p[0]*q[1]-p[1]*q[0], p @ q)
            if i == len(loop)-1:
                break
            if cq.Edge.makeLine(point(p), point(q)).cut(stem).Edges():
                raise ValueError(f'Outside the solid at {p} to {q}')
            # The full edge must lie in one safe half-plane.
            uv = np.vstack([p-centre, q-centre]) @ np.column_stack((normal, tangent))
            if not (min(uv[:, 1]) >= 0 or min(uv[:, 0]) >= width-1e-6
                    or max(uv[:, 0]) <= -width+1e-6):
                raise ValueError('Gate intersects the enlarged slot')
        if abs(abs(winding)-2*pi) > 1e-6:
            raise ValueError('Loop does not surround pin')
    u = radians(FIT.incline)
    half = .5*(last-first)
    def margin(theta, loss):
        c, s = cos(radians(theta)), sin(radians(theta))
        x, z = np.array([[c, -s], [s, c]]) @ half
        return float(min(FIT.radius-np.hypot(x, z), FIT.flat-abs(x*sin(u)-z*cos(u)),
                         FIT.radius-FIT.cheek+1.69-abs(z))-loss)
    # For lateral shifts up to .22 one of the loops is between |Y|=1.69
    # and 1.91 on the body, where the underside can only be lower.
    # Between 0.1 degree samples each margin falls by at most R*dtheta.
    error = float(np.linalg.norm(half)*radians(.05))
    band = min(margin(a, .06) for a in np.linspace(-3, 3, 61))-error
    nominal = min(margin(a, 0.) for a in np.linspace(-5.5, 5.5, 111))-error
    release = margin(UNLOCK, 0.)
    if min(band, nominal) <= 0 or release >= 0:
        raise ValueError((band, nominal, release))
    return dict(y_mm=[-1.69, 1.69], slot_extra_per_side_mm=.09,
                planar_margin_through_5p5_deg_mm=round(nominal, 5), smaller_pin_loss_mm=.06,
                reduced_margin_through_3_deg_mm=round(band, 5), release_witness_mm=round(release, 5))


def root(name='body'):
    body, = components(name)
    parts = components('tail')
    stem = parts[0]
    gate = obstruction(body, installed(stem))
    def probe(a, d, rule=FREE, shift=(0., 0., 0.)):
        return meet(body, installed(stem, a, d).translate(shift), rule,
                    f'Root {a:g} degrees, {d:g} mm, shift {shift}')
    probe(0., 0., SEATED)
    angles = [.5, 1., 2., 3., 5., 8., 11., 14., 17., 19., 20.]
    draws = [.15, .5, 1., 2., 3., 4., 5., 6., 7., 8., 9., 10., 14., 20., 25., 29.]
    for angle in angles:
        probe(angle, 0.)
    for d in draws:
        probe(UNLOCK, d)
    gaps = [probe(UNLOCK, d, PairRequirement('Open slot', min_gap_mm=.15)).gap_mm
            for d in (0., 3.5, 6.5)]
    free = probe(UNLOCK, DRAW, PairRequirement('Off', min_gap_mm=8.))
    for side in (-.15, .15):
        probe(UNLOCK, 3.5, FREE, (0., side, 0.))
    wrong = [('reverse_1_deg', -1., 0., (0., 0., 0.)),
             ('draw_without_rock', 0., 3., (0., 0., 0.)),
             ('pull_back', 0., 0., (2., 0., 0.)),
             ('lift_like_flick', 0., 0., (0., 0., 2.)),
             ('off_centre', UNLOCK, 3.5, (0., .45, 0.))]
    blocked = {name: round(probe(a, d, BLOCK, shift).overlap_mm3, 5) for name, a, d, shift in wrong}
    # Repeat the very start of Flick's escape, this time about the
    # rear edge of Lookout's actual landing. Sliding aim is still +X.
    rear = PIVOT[0]+FIT.land[1]
    z = PIVOT[2]-FIT.heel
    attempt = installed(stem).rotate((rear, 0, z), (rear, 1, z), 1.).translate((.14, 0., 0.))
    blocked['flick_pitch'] = round(meet(body, attempt, BLOCK, 'Pitch off rear land').overlap_mm3, 5)
    folded = list(from_bed(parts, motion.FOLD))[-1]
    blocked['folded_tip'] = round(meet(body, installed(folded, UNLOCK, 5.), BLOCK,
                               'Folded tip into ears').overlap_mm3, 5)
    return dict(gate=gate, tested_deg=[0., *angles, UNLOCK], tested_draw_mm=[0., *draws, DRAW],
                extracted_gap_mm=round(free.gap_mm, 4), gap_at_0_3p5_6p5_mm=np.round(gaps, 5).tolist(),
                lateral_offsets_at_3p5_mm=[-.15, .15], blocked_mm3=blocked)


if __name__ == '__main__':
    print(json.dumps({'root': root, 'pins': pins}[sys.argv[1]](), indent=2))
