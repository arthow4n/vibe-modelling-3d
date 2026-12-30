"""Check the seated pinch, removal, refit and release on a finite worktop."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay
from model.squirrel_flick.motion import DRAW, LIFT

DIR = Path('model/squirrel_flick')
STEPS = dict(degrees=4, mm=7, surface=5)


def solve(seed, height):
    arm = NativeArm()
    ref = Setup(tuple(seed['shoulders']), 0.)
    setup = Setup((*ref.centre[:2], height), 0.)

    def carry(side, pose, delta):
        q = np.array(pose)
        return arm.translate(ref, side, q, delta, posture=q[:7],
                             weights=np.ones(7), clearance=.3, new_setup=setup)

    def series(start, end):
        # Uniform knots for cubic interpolation of the native arm angles.
        return [carry('r', seed['folded'], xyz)[:7] for xyz in np.linspace(start, end, 7)]

    origin = (0., 0., 0.)
    raised = (0., 0., LIFT)
    return dict(centre=setup.centre, left=carry('l', seed['brace'], origin),
                fingers=seed['folded'][7:], approach=series(origin, (0., 0., 33.)),
                lift=series(origin, raised), draw=series(raised, (DRAW, 0., LIFT)))


if __name__ == '__main__':
    seed = json.loads((DIR/'notes/hold.json').read_text())
    for height in map(int, sys.argv[1:] or [260, 340]):
        posture = solve(seed, height)
        request = json.dumps(dict(posture=posture, step=STEPS),
                             default=lambda a: a.round(10).tolist())
        result = subprocess.run(['node', str(DIR/'grip.mjs')], input=request,
                                text=True, stdout=subprocess.PIPE, check=True)
        record = json.loads(result.stdout)
        replay(record['limbs'], record['results'], STEPS)
        output = json.dumps(record['results'], indent=2)
        (DIR/f'notes/hold-{height}.json').write_text(output+'\n')
        print(height, output)
