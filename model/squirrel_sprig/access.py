"""Static rejection screen on both sides of the actual Sprig surfaces.

No public hand animation, calibrated forces or claim of human fit.
"""
import json
from pathlib import Path
import subprocess

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.optimize import brentq

from examples.fit.arm import NativeArm, Setup
from examples.fit.contact_pose import PadTarget, fit_contacts
from examples.fit.obstacles import Obstacles
from clear import distance, mesh, pair

HERE = Path(__file__).resolve().parent
SETUP = Setup((0., -420., 315.), 0.)
SEED = np.deg2rad([68, 50, 45, 79, -35, 5, 0, -13, 23, -6, -5, 35, 6, 36, 19, 36, -1,
                  36, 19, 39, -7, 42, 21, 34, -13, 37, 21])
FREEDOM = np.deg2rad([35, 35, 38, 28, 60, 14, 24, 32, 28, 35, 24] + [24, 6, 18, 14] * 4)


def hand(poses, solve=False):
    request = dict(centre=SETUP.centre, poses=[dict(side=k, q=v.tolist()) for k, v in poses.items()],
                   solve=solve)
    raw = subprocess.check_output(['node', HERE/'access.mjs'], text=True, input=json.dumps(request))
    return json.loads(raw)


class Surface:
    def __init__(self, solid):
        xyz, ids = mesh(solid)
        xyz = xyz.round(5)
        self.signed = distance((xyz, ids))
        self.lo = np.floor(xyz.min(axis=0)) - 9
        self.pitch = 1.6
        hi = np.ceil(xyz.max(axis=0)) + 9
        axes = [np.arange(a, b, self.pitch) for a, b in zip(self.lo, hi)]
        points = np.stack(np.meshgrid(*axes, indexing='ij'), axis=-1)
        values = self.signed(points.reshape(-1, 3)).reshape(points.shape[:-1])
        self.field = np.stack([values, *np.gradient(values, self.pitch)])

    def query(self, p):
        u = (p - self.lo) / self.pitch
        return np.stack([map_coordinates(v, u.T, order=1, mode='constant', cval=500 if i == 0 else 0)
                         for i, v in enumerate(self.field)], axis=1)

    def contacts(self, centre, margin):
        p = np.array(centre, dtype=float)

        def resolve(y):
            return self.signed(np.array([p + [0, y, 0]]))[0]

        if resolve(0) >= 0:
            raise ValueError('Choose an interior point')
        for side in (-1, 1):
            q = p + [0, brentq(resolve, 0, side * 38), 0]
            gradient = np.array([self.signed(np.array([q + e, q - e])) @ [25, -25]
                                 for e in .02 * np.eye(3)])
            n = gradient / np.linalg.norm(gradient)
            yield q + n * margin, -n


def screen():
    body, brush = map(Surface, pair(HERE))
    arm = NativeArm()

    def field(p):
        table = np.column_stack([p[:, 2], np.zeros((len(p), 2)), np.ones(len(p))])
        group = np.stack([table, body.query(p), brush.query(p)], axis=1)
        pick = group[np.arange(len(p)), group[:, :, 0].argmin(axis=1)]
        vec = pick[:, 1:]
        vec[np.linalg.norm(vec, axis=1) < 1e-8] = [0, 0, 1]
        return pick[:, 0], vec / np.linalg.norm(vec, axis=1)[:, None]

    obstacles = Obstacles(arm, field, gap=.02, self_gap=.2)

    def fit(side, centre, avoid=True):
        shape = body if side == 'l' else brush
        goals, normals = zip(*shape.contacts(centre, .65 if avoid else .15))
        directions = [[0, 1, 0], [0, -1, 0]] if avoid else np.array(normals).tolist()
        q = SEED
        for i, mode in enumerate((True, directions)):
            marks = hand({side: q}, mode)
            targets = [PadTarget(m, tuple(p), tuple(d), .66 if avoid else .43)
                       for m, p, d in zip(marks, goals, directions)]
            q = fit_contacts(arm, SETUP, side, q, targets, freedom=FREEDOM, coordination=.5,
                             tolerance=.135 if avoid else .12, obstacles=obstacles if i and avoid else None)
        return q

    # A two-point fit alone ignores the neighbouring fingers and other hand.
    loose = hand({'l': fit('l', (-8, 0, 53), False), 'r': fit('r', (41, -4, 72), False)})
    clearance = []
    for m in loose['skin']:
        p, f = np.array(m['points']), np.array(m['faces'])
        samples = np.vstack([p, p[f].mean(axis=1),
                             *[.5 * (p[f[:, i]] + p[f[:, (i+1) % 3]]) for i in range(3)]])
        clearance.append(dict(desk_mm=min(samples[:, 2]), body_mm=min(body.signed(samples)),
                              tail_mm=min(brush.signed(samples))))
    attempted = []
    for side, points in [('r', [(41, -4, 71), (36, -4, 77), (47, -4, 68), (35, -4, 82), (41, -4, 79)]),
                         ('l', [(-8, 0, 53), (-9, 0, 56), (-12, 0, 54), (1, 0, 50), (-6, 0, 60)])]:
        for goal in points:
            try:
                fit(side, goal)
            except ValueError as exc:
                if not str(exc).startswith('Unresolved pad target'):
                    raise
                attempted.append(dict(side=side, target=goal, unresolved=str(exc)))
            else:
                raise ValueError('Potential grasp. Check both hands together through the complete motion.')
    return dict(setup=SETUP.centre, per_hand=clearance, self_mm=loose['clear'], between_mm=loose['both'],
                independent_targets=attempted)


if __name__ == '__main__':
    print(json.dumps(screen(), indent=2, allow_nan=False))
