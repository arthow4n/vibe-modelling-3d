"""Fit the original Lookout brace and a two-pad carry on the new stem."""
import json
import subprocess
import sys

import numpy as np
from scipy.spatial.transform import Rotation

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay
from examples.fit.coordination import Coordination
from model.squirrel_lookout_flex.motion import DIR, DRAW, FIT, PIVOT_LINE, UNLOCK

STEPS = dict(degrees=4, mm=7, surface=5)


def solve(height, delta, crouch=False):
    arm = NativeArm()
    arm.bounds[4, 1] -= .015  # reserve room for cubic interpolation
    seed = json.loads((DIR.parent/'squirrel_flick/notes/hold.json').read_text())
    original = json.loads((DIR.parent/'squirrel_lookout/notes/purchase.json').read_text())
    ref = Setup(tuple(seed['shoulders']), 0.)
    setup = Setup((*ref.centre[:2], height), 0.)
    q = seed['folded']
    # Keep Lookout's thumb and index. Settle the two free fingers
    # towards the recorded flexion combinations. The little finger
    # needs its original clearance above the table.
    brace = np.array(original['brace'])
    target = Coordination().suggest(brace, ['middle', 'ring', 'little'])
    brace[15:19] += .35*(target-brace)[15:19]
    brace[19:23] += .275*(target-brace)[19:23]
    brace[16] += .03
    brace[20] -= .03
    if crouch:
        brace = np.array(seed['brace'])
    pivot = np.array(PIVOT_LINE)
    wrist = arm.model.body('lunate_r').id
    positions, bases = arm.pose(ref, 'r', q)
    def carry(angle=0., draw=0., height=0., bias=None):
        rotation = Rotation.from_euler('y', -angle, degrees=True).as_matrix()
        target = pivot+rotation@(positions[wrist]+delta-pivot)+FIT.pull(draw)+(0., 0., height)
        return arm.fit_wrist(setup, 'r', q, target, rotation@bases[wrist],
                             posture=q[:7] if bias is None else bias,
                             weights=np.ones(7), clearance=.3)[:7]

    def path(at):
        first, last = at(0.), at(1.)
        return [at(v, bias=(1-v)*first+v*last) for v in np.linspace(0., 1., 13)]

    left = arm.translate(ref, 'l', brace, (0., 0., 0.), posture=brace[:7], weights=np.ones(7),
                         clearance=.3, new_setup=setup)
    return dict(centre=setup.centre, left=left, fingers=q[7:],
                approach=[carry(height=h) for h in np.linspace(0, 33., 7)],
                tilt=path(lambda t, **kw: carry(angle=t*UNLOCK, **kw)),
                draw=path(lambda t, **kw: carry(angle=UNLOCK, draw=t*DRAW, **kw)))


if __name__ == '__main__':
    crouch = sys.argv[1:2] == ['flick-flex']
    folder = DIR/'notes'/'flick' if crouch else DIR/'notes'
    for height in map(int, sys.argv[2 if crouch else 1:] or [260, 340]):
        posture = solve(height, (10.6, 3.979, -1.1), crouch)
        request = json.dumps(dict(posture=posture, step=STEPS),
                             default=lambda a: a.round(10).tolist())
        result = subprocess.run(['node', str(DIR/'grip.mjs'), 'flick-flex' if crouch else 'lookout-flex'], input=request,
                                text=True, stdout=subprocess.PIPE, check=True)
        record = json.loads(result.stdout)
        replay(record['limbs'], record['results'], STEPS)
        output = json.dumps(record['results'], indent=2)
        (folder/f'hold-{height}.json').write_text(output+'\n')
        print(height, output)
