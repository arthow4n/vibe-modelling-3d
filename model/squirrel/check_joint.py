"""Check the real pilot surfaces, both shoulders and false starts in mm.

Run with ./execute.py model/squirrel/check_joint.py. This also exports
the same function for a check on the whole animal.
"""
from math import ceil
import json

from assembly_geometry import PairRequirement, check_pair
from model.squirrel.lock import AXIS, FIT, Joint, pose, trial_parts


def route(j=FIT):
    """From a clear start through installation, use, removal and replacement."""
    gate = j.swing - j.lead / 2
    assembly = ((j.exit, j.height + 12), (j.exit, j.lift), (gate, j.lift),
                (gate, 0), (0, 0))
    return (*assembly, (-j.swing, 0), (j.swing, 0), (j.swing, j.lift),
            (j.exit, j.lift), assembly[0], *assembly[1:])


def samples(waypoints, *, turn_step=2, lift_step=.5):
    """The straight segments are translations or rotations, never both."""
    yield waypoints[0]
    for (a, h), (b, k) in zip(waypoints, waypoints[1:]):
        if (a == b) == (h == k):
            raise ValueError('Lift and turn in separate steps')
        n = max(ceil(abs(b-a) / turn_step), ceil(abs(k-h) / lift_step))
        for i in range(1, n + 1):
            yield (a + (b-a)*i/n, h + (k-h)*i/n) if i < n else (b, k)


def check(body, tail, j=FIT):
    """Full parts. Zero means no common volume, including intended touch."""
    placed = set(samples(route(j)))
    free = PairRequirement('Tail clears with seat contact allowed', max_overlap_mm3=0)
    blocked = PairRequirement('Keeper must physically block this pose', min_overlap_mm3=.01)
    fit = PairRequirement('Post controls the running gap', min_gap_mm=j.radial - 1e-5,
                          max_gap_mm=j.radial + 1e-5)

    def test(a, h, demand, *, offset=0):
        part = tail.moved(pose(a, h)).translate((offset, 0, 0))
        result = check_pair(body, part, demand, first='rump', second='brush',
                            configuration=f'{a} deg, {h} lift, {offset} fore/aft')
        return result.require_passed()

    for angle, lift in sorted(placed):
        test(angle, lift, free)

    jams = {
        'straight entry': (0, j.high - 1),
        'pull at centre': (0, j.axial + .2),
        'past left stop': (j.swing + 1, 0),
        'past right stop': (-j.swing - 1, 0),
        'barely lifted': (j.swing + 8, j.lift - j.axial - .3),
        'missed slot': (j.exit + j.lead + 1, 5),
        'turn instead of lifting out': (j.exit + j.lead + 1, j.lift),
    }
    # Keep the anti-wobble shoulder effective at both extremes of
    # radial float. Do not rely on friction from a nominal air gap.
    for sign in (-1, 1):
        test(0, 1.4, blocked, offset=sign * j.radial)
    return {
        'distinct_clear_samples': len(placed),
        'gap_at_transfer_mm': test(65, j.lift, fit).gap_mm,
        'blocked_volume_mm3': {name: test(*p, blocked).overlap_mm3 for name, p in jams.items()},
    }


def trial(joint):
    b, t = trial_parts(joint)
    return check(b.translate((AXIS, 0, 0)), t, joint)


if __name__ == '__main__':
    print(json.dumps({'nominal': trial(FIT), 'wider_bore': trial(Joint(radial=.27))}, indent=2))
