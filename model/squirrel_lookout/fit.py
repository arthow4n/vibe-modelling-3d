"""Rebuild Lookout's two-hand paths from the fitted shoulder and brush pinch.

Fingers are fixed throughout loaded motion. The shoulder height is
relative to the bench. Refit the entire arm at each height, including
the other hand and the placement of the open fingers.
"""
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from examples.fit.arm import NativeArm, Setup
from model.squirrel_lookout.joint import FIT, PIVOT


def path(seed, height):
    arm = NativeArm()
    ref = Setup(tuple(seed['shoulders']), 0.)
    xyz = (*ref.centre[:2], height)
    setup = Setup(xyz, 0.)
    wrist = arm.model.body('lunate_r').id
    folded = np.array(seed['folded'])
    brace = np.array(seed['brace'])
    pos, basis = arm.pose(ref, 'r', folded)

    def transfer(side, q):
        if ref.centre == setup.centre:
            return q
        return arm.translate(ref, side, q, (0, 0, 0), posture=q[:7],
                             weights=np.ones(7), clearance=.3, new_setup=setup)

    support = transfer('l', brace)
    grip = transfer('r', folded)
    spread = grip.copy()
    spread[7:15] = seed['open']

    def move(seed, angle=0, draw=0, rise=0):
        rotation = Rotation.from_euler('y', angle, degrees=True).as_matrix()
        target = rotation @ (pos[wrist]-PIVOT)+PIVOT+np.array(FIT.pull(draw))+(0, 0, rise)
        solution = arm.fit_wrist(setup, 'r', seed, target, rotation @ basis[wrist],
                                 posture=grip[:7], weights=np.ones(7), clearance=.3)
        return solution[:7]

    # Knots every 2 degrees and every 5 mm of draw. Use the same
    # acquisition and release points on outward and return strokes.
    turn = [grip[:7], *(move(grip, a) for a in range(2, int(FIT.arc)+1, 2))]
    lift = [turn[int(FIT.release/2)], *(move(grip, FIT.release, d) for d in range(5, 26, 5))]
    reach = [grip[:7], *(move(spread, rise=h) for h in np.linspace(0, 39, 7)[1:])]
    return dict(centre=xyz, left=support, turn=turn, lift=lift, reach=reach,
                open=seed['open'], fingers=grip[7:])


def write(source, folder):
    seed = json.loads(source.read_text())
    for height, name in [(260, 'lookout-hands'), (340, 'lower-table')]:
        data = path(seed, height)
        print(height, 'mm. Left', np.degrees(data['left'][:7]).round(2),
              'Right, both stops', np.degrees([data['turn'][0], data['turn'][-1]]).round(2),
              flush=True)
        destination = folder if height == 260 else source.parent
        (destination/f'{name}.json').write_text(json.dumps(data, default=lambda a:a.round(10).tolist())+'\n')


if __name__ == '__main__':
    write(Path('model/squirrel_lookout/notes/purchase.json'), Path('docs/objects'))
