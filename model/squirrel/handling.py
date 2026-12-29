"""Replay the illustrated part of the release with both arms. Run with ./execute.py."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from examples.fit.arm import NativeArm, Setup
from examples.fit.comparison import save_views
from examples.fit.coordination import Coordination


def replay(frames):
    setup = Setup(tuple(frames[0][0]['arm']['centre']), 0)
    arm, prior = NativeArm(), Coordination()
    nearest = np.inf
    scores = {'l': 0., 'r': 0.}
    for frame in frames:
        if [h['side'] for h in frame] != ['l', 'r']:
            raise ValueError('Both hands must stay in view')
        for hand in frame:
            gap, pair = arm.replay(setup, hand)
            if gap < 0:
                raise ValueError(f'Check {pair} with {gap} mm clearance')
            nearest = min(nearest, gap)
            side = hand['side']
            scores[side] = max(scores[side], float(prior.score(hand['arm']['q'])))
    return dict(least_body_gap_mm=nearest, flexion_scores=scores, review_at=prior.limit)


if __name__ == '__main__':
    folder = Path(__file__).parent
    result = json.loads(subprocess.check_output(['node', str(folder/'handling.mjs')]))
    for name, study in result.items():
        print(name, study['result'], replay(study['limbs']))
        if '--images' in sys.argv:
            save_views(folder/'notes', study['pictures'])
