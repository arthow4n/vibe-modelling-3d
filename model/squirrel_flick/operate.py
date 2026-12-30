"""Check hard contacts and wrong moves against the reopened STEP geometry."""
from itertools import combinations
import json
from pathlib import Path
import sys

import cadquery as cq

from assembly_geometry import PairRequirement, check_pair
from model.squirrel_flick.motion import FIRST, FOLD, LIFT, POSES, PRINT, TRAVEL, draw, from_bed, turn, upright
from model.squirrel_flick.sample import SHIFT

DIR = Path('model/squirrel_flick')
NAMES = ('stem', 'lower', 'middle', 'tip')
FREE = PairRequirement('Hard contact allowed', max_overlap_mm3=0)
SEATED = PairRequirement('Stops meet', max_gap_mm=1e-5, max_overlap_mm3=0)
BLOCK = PairRequirement('Wrong move must intercept material', min_overlap_mm3=.01)


def components(name):
    """The bearing sequence runs up the bed. The trial receiver lies far left."""
    pieces = cq.importers.importStep(str(DIR/f'{name}.step')).solids().vals()
    if len(pieces) != {'body': 1, 'tail': 4, 'trial': 3}[name] or any(
            not p.isValid() or len(p.Shells()) != 1 for p in pieces):
        raise ValueError(f'Check {name} for a split or enclosed void')
    return sorted(pieces, key=lambda p: order(name, p.BoundingBox().xmin, p.BoundingBox().ymin))


def order(name, x, y):
    return -100 if name == 'trial' and x < 0 else y


def meet(a, b, requirement, configuration):
    result = check_pair(a, b, requirement, configuration=configuration).require_passed()
    print(configuration, result.gap_mm, result.overlap_mm3, file=sys.stderr, flush=True)
    return result


def pins(trial=False):
    if trial:
        _, *pieces = components('trial')
    else:
        pieces = components('tail')

    def check(i, angle, requirement, shift=0.):
        if trial:
            left = pieces[0]
            right = turn(pieces[1], PRINT[0]-angle, FIRST)
        else:
            angles = list(PRINT)
            angles[i] = angle
            left, right = from_bed(pieces, angles)[i:i+2]
        return meet(left, right.translate((0, 0, shift)), requirement,
                    f'bearing {i+1}, {angle} degrees, axial {shift} mm')

    result = {}
    for i, stop in enumerate(TRAVEL[:len(pieces)-1]):
        gap = check(i, PRINT[i], PairRequirement('Free on bed', min_gap_mm=.3))
        for end in (0., stop):
            check(i, end, SEATED)
        # Rotation of one adjacent pair commutes with moving it as a pair
        # through all earlier bearings. Only the local turn affects overlap.
        interior = sorted({angles[i] for _, angles in POSES} - {0., PRINT[i]})
        for angle in interior:
            check(i, angle, FREE)
        blocked = {name: round(check(i, a, BLOCK, z).overlap_mm3, 5)
                   for name, a, z in [('below', -1., 0.), ('above', stop+1, 0.),
                                      ('through_bed', PRINT[i], -1.5),
                                      ('out_of_ring', PRINT[i], 1.5)]}
        result[NAMES[i+1]] = dict(gap_as_printed_mm=round(gap.gap_mm, 6), stops_deg=[0., stop],
                                  intermediate_deg=interior, blocked_mm3=blocked)
    return result


def root(trial=False):
    if trial:
        body, flat, _ = components('trial')
        body = body.translate(tuple(-v for v in SHIFT))
    else:
        body, = components('body')
        flat, *_ = components('tail')
    root = upright(flat)

    def test(t, requirement=FREE, shift=(0, 0, 0)):
        return meet(body, root.translate(draw(t)).translate(shift), requirement,
                    f'draw {t:.3f}, offset {shift}')

    test(0, SEATED)
    samples = [.1, .3, .5, .7, .85, .9, 1., 1.05, 1.11, 1.2, 1.35, 1.5, 1.7]
    for t in samples:
        test(t)
    gap = test(2., PairRequirement('Loose', min_gap_mm=6))
    entry = test(1., PairRequirement('Clear when lifted', min_gap_mm=.24))
    bad = {'pull_first': (0., (2., 0., 0.)), 'miss_side': (.5, (0., .6, 0.)),
           'overlift': (1., (0., 0., .9)), 'short_lift': (1.1, (0., 0., 2.6-LIFT))}
    return dict(draw=[0., *samples, 2.], entry_mm=round(entry.gap_mm, 5),
                loose_mm=round(gap.gap_mm, 4), blocked_mm3={
                    name: round(test(t, BLOCK, shift).overlap_mm3, 5)
                    for name, (t, shift) in bad.items()})


def away():
    body, = components('body')
    pieces = components('tail')
    poses = [(str(frame), bends, 0) for i, (frame, bends) in enumerate(POSES)
             if not i or bends != POSES[i-1][1]]
    poses += [('limits', TRAVEL, 0), ('lift', FOLD, 1), ('slide', FOLD, 1.5), ('clear', FOLD, 2)]
    closest = {}
    for name, bends, d in poses:
        shapes = [body]+[upright(s).translate(draw(d)) for s in from_bed(pieces, bends)]
        for i, j in combinations(range(len(shapes)), 2):
            if j <= i+1 or d and i:
                continue
            desc = (('body',)+NAMES)[i]+' to '+NAMES[j-1]
            separation = meet(shapes[i], shapes[j], PairRequirement('Clear', min_gap_mm=1.),
                              desc+' '+name).gap_mm
            closest[desc] = min(closest.get(desc, (1e3, '')), (round(separation, 4), name))
    return dict(poses=[name for name, *_ in poses], minimum_mm_at=closest)


if __name__ == '__main__':
    jobs = {'trial_root': lambda: root(True), 'trial_pin': lambda: pins(True),
            'whole_root': root, 'bearings': pins, 'other_pairs': away}
    print(json.dumps({job: jobs[job]() for job in sys.argv[1:] or jobs}, indent=2))
