"""Compare four ways to open the short pod. See notes/turn.md."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from scipy.spatial.transform import Rotation

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay
from examples.fit.comparison import save_views
from examples.fit.regrip import describe, same_purchases
from examples.fit.shoulders import separation
from examples.fit.trajectory import task


HERE = Path(__file__).parent
SETUP = Setup((-20, -355, 285), 0.)
CENTRE = np.array([61.6, 0., 0.])
LEAD = 9.6
RISE = 66
STEP = dict(mm=12, degrees=7)


def study(data=None):
    return json.loads(subprocess.check_output(
        ['node', HERE / 'turn.mjs'], text=True, input=json.dumps(data)))


def trajectory(stroke, withdraw):
    """Lid rotation, hand rotation, finger opening, withdrawal and lift.

    One row per sample. The arms stay in the same setup throughout.
    One rib interval is 30 degrees. Allow a complete release between
    purchases with the threads still engaged.
    """
    if stroke not in (30, 60):
        raise ValueError('Use one or two rib intervals')
    start = 30 - stroke
    rows = []
    holds = []
    for i in range(15, 0, -1):
        rows.append((0, start, min(1, i/4), max(0, (i-4)/11), 0))
    for angle in range(0, 360, stroke):
        first = len(rows)
        for t in range(0, stroke+1, 5):
            rows.append((angle+t, start+t, 0, 0, 0))
        if angle+stroke == 360:
            for height in range(3, RISE+1, 3):
                rows.append((360, 30, 0, 0, height))
        holds.append(dict(acquire=first, release=len(rows)-1))
        if angle+stroke == 360:
            break
        # Compare the old full sweep with a compact, open-finger reset.
        steps = 16 if withdraw else 4
        for i in range(1, steps+1):
            rows.append((angle+stroke, 30, min(1, i/4), max(0, (i-4)/12), 0))
        for t in range(5, stroke+1, 5):
            rows.append((angle+stroke, 30-t, 1, int(withdraw), 0))
        for i in range(steps-1, 0, -1):
            rows.append((angle+stroke, start, min(1, i/4), max(0, (i-4)/12), 0))
    return rows, holds


def loosen(q, fraction):
    """Open the existing grip before moving away from the ribs."""
    a = q.copy()
    a[7:10] += fraction * np.array([.018, min(.08, .779-q[8]), .124])
    a[11::4] -= fraction * np.minimum(.16, q[11::4]-.015)
    a[13::4] -= fraction * .16
    a[14::4] -= fraction * np.clip(q[14::4]-.01, 0, .08)
    return a


def comparison_frames(rows, holds, indices):
    """Use the same events even when sampling density changes on the way back."""
    first, second = holds[:2]
    a, b = first['release'], second['acquire']
    halfway = (rows[a][1] + rows[b][1])/2
    reset, = (i for i in range(a+1, b) if rows[i][1:3] == (halfway, 1))
    return [indices[i] for i in (first['acquire'], a, reset, b)]


def plan(arm, grips, stroke, withdraw, *, share=0):
    """Give the bracing hand share degrees of each turn (about the narrow pod).

    During a reset it turns the assembly back, with the cap still on
    its threads. A nonzero share also changes the approach and the lift.
    """
    if not 0 <= share < stroke:
        raise ValueError('Keep part of the turn in the working hand')
    ref = np.deg2rad([45, 25, 25, 90, 0, 5, -3])
    options = dict(posture=ref, weights=[.7, 1., 1., .8, 1.3, 4., 1.5], clearance=2.)

    def initial(side):
        h = grips[side]
        if h['q'][:3] != [0, 0, 0]:
            raise ValueError('Recheck the original wrist alignment')
        q = np.r_[ref, h['q'][3:]]
        return q, np.asarray(h['p']), np.asarray(h['basis']).T

    seed, support, basis = initial('l')
    # The little finger is not a support contact. Try partial flexion with
    # its neighbours. Test the entire skin against both pods afterwards.
    seed[[23, 25]] = np.deg2rad([12, 30])
    left = arm.fit_wrist(SETUP, 'l', seed, support, basis, **options)
    seed, wrist, frame = initial('r')
    rows, holds = trajectory(stroke, withdraw)
    frames, indices = [], []
    elbow = arm.model.body('ulna_r').id

    def solve(row, previous):
        lid, turn, opening, retreat, lift = row
        rot = Rotation.from_euler('z', turn, degrees=True).as_matrix()
        target = CENTRE + rot @ (wrist-CENTRE + retreat*np.array([52, -17, 8]))
        target[2] += lid*LEAD/360 + lift
        q = loosen(seed, opening)
        q[:7] = previous[:7]
        yaw = np.deg2rad(-turn*share/stroke)
        base = Rotation.from_euler('z', yaw).as_matrix()
        q = arm.fit_wrist(SETUP, 'r', q, base @ target, base @ rot @ frame, **options)
        brace = (arm.fit_wrist(SETUP, 'l', left, base @ support, base @ basis, **options)
                 if share else left)
        points = np.vstack([arm.pose(SETUP, side, angles)[0][elbow:]
                            for side, angles in [('r', q), ('l', brace)]])
        return row, np.stack([q, brace]), points, yaw

    def advance(a, b, depth=0):
        row, angles, points, yaw = b
        motion = np.linalg.norm(points-a[2], axis=1).max()
        if motion > STEP['mm'] or np.rad2deg(np.max(abs(angles-a[1]))) > STEP['degrees']:
            if depth >= 6:
                raise ValueError(f'Unresolved branch change at {row}')
            # Subdivide in task space, including the elbow sweep during
            # retreat. A joint-space average can let go of the lid.
            mid = solve(np.mean([a[0], row], axis=0), a[1][0])
            advance(a, mid, depth+1)
            advance(mid, b, depth+1)
        else:
            frames.append(dict(lid=row[0], lift=row[4], right=angles[0].tolist(),
                               left=angles[1].tolist(), yaw=yaw))

    prev = solve(rows[0], seed)
    for row in rows:
        current = solve(row, prev[1][0])
        advance(prev, current)
        indices.append(len(frames)-1)
        prev = current
    phases = comparison_frames(rows, holds, indices)
    for hold in holds:
        for key in hold:
            hold[key] = indices[hold[key]]
    return dict(stroke=stroke, withdraw=withdraw, share=share, centre=SETUP.centre,
                yawStep=np.deg2rad(STEP['degrees']), frames=frames, holds=holds, phases=phases)


def measure(data):
    """Use matching landmarks and phases for the recordings and proposals."""
    label, = data['results']
    result = data['results'][label]
    limbs = data['limbs']
    replay(limbs, data['results'], STEP)
    hands = [[row for row in limbs if row['hand']['side'] == side] for side in 'rl']
    phases = data['phases']

    def landmarks(h):
        return [h['P'][i] for i in (1, 13, 17, 25)] + [h['shapes'][i]['b'] for i in (5, 10)]

    points = np.array([[landmarks(rows[i]['hand']) for i in phases] for rows in hands])
    print(label, {k: v for k, v in result.items() if k not in ('holds', 'native')})
    print('Native', {k: v for k, v in result['native'].items() if k != 'loadedWrist'})
    print('Wrist and elbow', task(limbs, [label]))
    print('Loaded wrist', result['native']['loadedWrist'])
    print('Comparison', phases, describe(points))


def loaded_parts(candidate):
    return [(frame['lid'], frame['lift']) for hold in candidate['holds']
            for frame in candidate['frames'][hold['acquire']:hold['release']+1]]


def run(write):
    body = NativeArm()
    original = study()
    for name, pair in [('fixed turn', (original['start'], original['end'])),
                       ('two arms on release', original['release'])]:
        minimum, maximum = separation(body, *pair)
        print(name, 'required at least', minimum, 'available at most', maximum)
    pictures = {}
    for degrees, withdraw, share in [(60, True, 0), (60, False, 0), (30, False, 0), (60, False, 20)]:
        candidate = plan(body, original, degrees, withdraw, share=share)
        data = study(candidate)
        measure(data)
        if withdraw:
            baseline, parts = data, loaded_parts(candidate)
        elif degrees == 60 and not share:
            if loaded_parts(candidate) != parts:
                raise ValueError('Lid movement changed under load')
            print('Matched 60 degree strokes, largest loaded landmark difference in mm',
                  same_purchases(baseline, data, tolerance=.01))
        pictures.update(data['pictures'])
    with TemporaryDirectory() as folder:
        save_views(Path(folder), pictures)
        for name in pictures:
            path = HERE / 'notes' / name
            pixels = (Path(folder) / name).read_bytes()
            if write:
                path.write_bytes(pixels)
            elif path.read_bytes() != pixels:
                raise ValueError(f'Changed view {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Update the rendered comparisons')
    run(parser.parse_args().write)
