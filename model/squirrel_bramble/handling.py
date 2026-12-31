"""Refit the Flex tabletop brace to the wider Bramble shoulders."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay
from model.squirrel_lookout_flex.grip import STEPS, solve
from model.squirrel_lookout_flex.motion import DIR as FLEX

DIR = Path('model/squirrel_bramble')


def handling(height):
    arm = NativeArm()
    posture = solve(height, (10.6, 3.979, -1.1))
    setup = Setup(tuple(posture['centre']), 0.)
    old = posture['left']
    # Preserve the torso and the working hand. Shift the brace a
    # little up and back. Open the two digits at the new purchase.
    q = arm.translate(setup, 'l', old, (2., 0., 2.), posture=old[:7],
                      weights=np.ones(7), clearance=.3)
    q[8] += .02633
    q[11] -= .02773
    posture['left'] = q
    request = json.dumps(dict(posture=posture, step=STEPS), default=lambda a: a.round(10).tolist())
    output = subprocess.run(['node', str(FLEX/'grip.mjs'), '--bramble'], input=request, text=True,
                            check=True, stdout=subprocess.PIPE)
    record = json.loads(output.stdout)
    replay(record['limbs'], record['results'], STEPS)
    return record['results']


if __name__ == '__main__':
    for height in map(int, sys.argv[1:] or [260, 340]):
        result = handling(height)
        (DIR/f'notes/hold-{height}.json').write_text(json.dumps(result, indent=2)+'\n')
        print(height, result['Key']['poses'])
