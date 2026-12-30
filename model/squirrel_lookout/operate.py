"""Reopen the delivered beds and check the same rigid poses used in both players."""
import json
from math import asin, cos, degrees, radians, sin
from pathlib import Path
import sys

import cadquery as cq
import numpy as np
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

from assembly_geometry import PairRequirement, check_pair
from model.squirrel_lookout.joint import FIT, Joint, placed
from model.squirrel_lookout.haunch import trial_parts


def objects(folder, trial):
    def solids(part):
        shapes = cq.importers.importStep(str(folder/f'{part}.step')).solids().vals()
        if not shapes or any(not p.isValid() or len(p.Shells()) != 1 for p in shapes):
            raise ValueError(f'Check {part} for a split or enclosed void')
        return shapes

    if trial:
        saddle, handle = sorted(solids('trial'), key=lambda p: p.BoundingBox().xmin)
        return saddle.translate((39, 0, 0)), handle
    body, = solids('body')
    tail, = solids('tail')
    return body, tail


def path_check(body, tail, detailed=False):
    """Fixed-axis seated stroke, then one straight, angled withdrawal."""
    free = PairRequirement('Contact permitted', max_overlap_mm3=0)
    blocked = PairRequirement('Wrong move must intercept material', min_overlap_mm3=.01)

    def test(angle, pull=0, offset=(0, 0, 0), demand=free):
        pose = placed(tail, angle, pull).translate(offset)
        return check_pair(body, pose, demand, first='rump', second='brush',
                          configuration=f'{angle} degrees, {pull} pull, {offset} shift').require_passed()

    turns = list(range(29)) if detailed else list(range(0, 29, 2))
    pulls = [*np.arange(.5, 10.1, .5), 11, 12, 14, 16, 20, 25] if detailed else [
        .5, *range(1, 13), 14, 16, 20, 25]
    for angle in turns:
        test(angle)
    for d in pulls:
        test(FIT.release, float(d))
    seated = PairRequirement('Both stops close', max_gap_mm=1e-5, max_overlap_mm3=0)
    for angle in (0, FIT.arc):
        test(angle, demand=seated)
    split = test(FIT.release, 25, demand=PairRequirement('Completely loose', min_gap_mm=4))
    middle = test(FIT.release, demand=PairRequirement('Centred at release', min_gap_mm=.20))
    failures = {
        'fold past stop': (-1, 0), 'rise past stop': (FIT.arc+1, 0),
        'draw at rest': (0, 4), 'draw raised': (FIT.arc, 4),
        'pull vertically at release': (FIT.release, 0, (0, 0, 3)),
        'try to slide sideways': (FIT.release, 0, (0, .6, 0)),
        'miss the flats by five degrees': (FIT.release-5, 4),
    }
    if detailed:
        # Keep the pull parallel to the brush slot at both wrong angles.
        # Try both directions of transverse play as well as a centred pull.
        for angle in (0, FIT.arc):
            u = radians(FIT.incline+FIT.release-angle)
            for shift in (-FIT.radial, 0, FIT.radial):
                offset = (3.4*cos(u)+shift*sin(u), 0, 3.4*sin(u)-shift*cos(u))
                failures[f'draw along wrong slot {angle:g} offset {shift:g}'] = (angle, 0, offset)
        for side in (-1, 1):
            # Real tracks allow a little aiming error. Check both edges.
            for d in (1, 3, 5, 7):
                test(FIT.release, d, offset=(0, .18*side, 0))
                test(FIT.release+side, d)
    bad = {name: round(test(*p, demand=blocked).overlap_mm3, 4) for name, p in failures.items()}
    return dict(pitch_deg=turns, draw_mm=pulls, stop_gap_upper_mm=1e-5,
                central_gap_mm=round(middle.gap_mm, 5), loose_gap_mm=round(split.gap_mm, 3),
                blocked_mm3=bad)


def clearance(body, tail):
    # Crop only the heel and its intentional contacts. The remaining
    # surface is the full brush from 10.64 mm above the axis to the tip.
    out = tail.intersect(cq.Solid.makeBox(100, 50, 100, (-50, -25, FIT.heel+10.64)))
    if not out.isValid() or len(out.Solids()) != 1 or len(out.Shells()) != 1:
        raise ValueError('Check the cut above the joint')
    fixed, = body.Shells()
    shell, = out.Shells()

    def distance(angle, draw):
        query = BRepExtrema_DistShapeShape(fixed.wrapped, placed(shell, angle, draw).wrapped)
        if not query.IsDone() or not query.NbSolution():
            raise ValueError('Unfinished surface distance')
        return query.Value(), (angle, draw), query.PointOnShape1(1).Coord()

    checks = [(a, 0) for a in range(0, 29, 4)] + [(FIT.release, d) for d in (0, 2, 5, 9, 14, 25)]
    gap, pose, point = min(distance(*step) for step in checks)
    if gap < 1:
        raise ValueError(f'Brush too close to back or ears at {pose}: {gap:g} mm')
    return dict(samples=len(checks), least_mm=round(gap, 4), at_deg_mm=pose,
                witness_mm=np.round(point, 3).tolist())


def pin_geometry():
    # A sufficient condition for passage along the slot is that the
    # complete, unchamfered section projects inside it. The finite
    # entrance and the actual draw angle are checked separately in CAD.
    f = FIT
    def allowance(d):
        return degrees(asin((f.flat+d)/f.radius)-asin(f.flat/f.radius))
    return dict(centred_slot_half_angle_deg=round(allowance(f.track), 3),
                half_angle_after_losing_point_one_mm=round(allowance(f.track-.1), 3),
                least_engagement_mm=round(f.projection-2*f.side, 3),
                least_engagement_after_point_one_per_side_mm=round(f.projection-2*(f.side+.1), 3))


def overlong_land():
    # Earlier stop reached too far forward and trapped the folded toe.
    fixed, tab = trial_parts(Joint(land=(1.05, 3.35)))
    blocked = PairRequirement('Overlong seat traps the toe', min_overlap_mm3=.03)
    result = check_pair(fixed, placed(tab, 0), blocked).require_passed()
    return round(result.overlap_mm3, 5)


def verify(groups):
    folder = Path('model/squirrel_lookout')
    results = {'pin': pin_geometry()}
    for group in groups:
        if group not in ('trial', 'whole'):
            raise ValueError('Choose trial or whole')
        pieces = objects(folder, group == 'trial')
        report = path_check(*pieces, detailed=group == 'trial')
        if group == 'trial':
            report['overlong_land_mm3'] = overlong_land()
        else:
            report['back'] = clearance(*pieces)
        results[group] = report
    return results


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1:] or ('trial', 'whole')), indent=2))
