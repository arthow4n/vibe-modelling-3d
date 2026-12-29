"""Compare whole actions in the same native coordinates.

Descriptive kinematics only. Distances are sampled path lengths. They
depend on the trajectory, not on the number of seconds spent holding it.
"""
import numpy as np


def excursions(hands):
    """Summarise an ordered track for one side, including unladen resets."""
    arm = np.asarray([h['arm']['q'][:7] for h in hands])

    def path(points):
        return float(np.linalg.norm(np.diff(points, axis=0), axis=1).sum())

    def span(i):
        return np.rad2deg([arm[:, i].min(), arm[:, i].max()]).round(2).tolist()

    return dict(wristMM=round(path([h['P'][1] for h in hands]), 2),
                elbowMM=round(path([h['arm']['elbow'] for h in hands]), 2),
                pronation=span(4), deviation=span(5), flexion=span(6),
                finalWrist=np.rad2deg(arm[-1, 4:]).round(2).tolist())


def task(limbs, labels):
    """Join previously replayed actions. Neither smooth motion nor a small
    excursion implies that the chosen posture is desirable.
    """
    tracks, last = {}, None
    for label in labels:
        rows = [r for r in limbs if r['label'] == label]
        if not rows:
            raise ValueError(f'Missing task action {label}')
        hands = {}
        for row in rows:
            h = row['hand']
            hands.setdefault(h['side'], []).append(h)
        if last is not None:
            if last.keys() != hands.keys():
                raise ValueError(f'Change of hands at {label}')
            for side, old in last.items():
                new = hands[side][0]['arm']
                if (new['centre'] != old['centre'] or new['yaw'] != old['yaw']
                        or not np.allclose(new['q'], old['q'], rtol=0, atol=1e-7)):
                    raise ValueError(f'Disconnected {side} arm at {label}')
        last = {side: poses[-1]['arm'] for side, poses in hands.items()}
        for side, poses in hands.items():
            tracks.setdefault(side, []).extend(poses)
    return {side: excursions(track) for side, track in tracks.items()}


def nearest_limits(arm, rows, digits):
    """Least angle left to a native stop during this purchase.

    Keep the upper arm, wrist and each credited digit separate. A straight
    finger can be at a model stop even in a perfectly ordinary posture.
    Moving one angle in isolation may break the grasp or hit a neighbour.
    """
    names = ('thumb', 'index', 'middle', 'ring', 'little')
    groups = {'arm': (0, 4), 'wrist': (4, 7)}
    for name in digits:
        start = 7 + 4 * names.index(name)
        groups[name] = (start, start + 4)
    q = np.asarray([r['hand']['arm']['q'] for r in rows])
    differences = np.abs(q[:, :, None] - arm.bounds)
    result = {}
    for group, (start, end) in groups.items():
        values = differences[:, start:end]
        pose, column, stop = np.unravel_index(values.argmin(), values.shape)
        j = start + column
        name = arm.model.joint(arm.free[j]).name.removesuffix('_r')
        result[group] = dict(joint=name, at=rows[pose]['at'], stop=('low', 'high')[stop],
                             degrees=round(float(np.rad2deg(values.min())), 3))
    return result


def under_load(arm, rows, holds):
    """Peak absolute wrist coordinates under load, plus takeover and release."""
    def wrist(row):
        return np.rad2deg(row['hand']['arm']['q'][4:7])

    result = []
    for hold in holds:
        start, end = hold['acquire'], hold['release']
        active = [row for row in rows if start <= row['at'] <= end]
        if not active or active[0]['at'] != start or active[-1]['at'] != end:
            raise ValueError(f'Missing load endpoints at {start}–{end}')
        angles = np.array([wrist(row) for row in active])
        peaks = np.argmax(abs(angles), axis=0)
        result.append(dict(acquire=start, release=end, first=angles[0].round(2).tolist(),
                           last=angles[-1].round(2).tolist(),
                           peak=angles[peaks, np.arange(3)].round(2).tolist(),
                           at=[active[i]['at'] for i in peaks],
                           nearest=nearest_limits(arm, active, hold['digits'])))
    return result
