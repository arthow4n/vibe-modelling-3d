"""Empirical preference for finger flexion, separate from MyoArm limits.

See coordination.md for source, licence, split and limitations. Rebuild
the small aggregate from a local Reach&Grasp CSV directory with
./execute.py examples/fit/coordination.py <directory>.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


# MCP and PIP of digits 2 through 5. No thumb, abduction, DIP or wrist fit.
FLEXION = np.arange(11, 27, 2)
DIGITS = ('index', 'middle', 'ring', 'little')
TASKS = ('HO', 'HC', 'ReaCyl', 'ReaSph', 'Trid', 'Screw', 'EatFruit', 'Pour')
SOURCE = 'https://doi.org/10.48557/L6OWMM'
FIT = Path(__file__).with_suffix('.json')


class Coordination:
    """A soft cost in radians and a review flag, never a joint limit."""

    def __init__(self, data=None):
        data = json.loads(FIT.read_text()) if data is None else data
        self.mean = np.deg2rad(data['mean_deg'])
        self.limit = data['review_at']
        self.matrix = np.rad2deg(np.linalg.inv(np.linalg.cholesky(data['cov_deg2'])))

    def cost(self, flexion):
        """Components of Mahalanobis distance for eight flexion angles."""
        return (np.asarray(flexion) - self.mean) @ self.matrix.T

    def score(self, angles):
        q = np.asarray(angles)
        if q.shape[-1] != 27 or not np.isfinite(q).all():
            raise ValueError('Expected finite 27-coordinate arm poses')
        return np.linalg.norm(self.cost(q[..., FLEXION]), axis=-1)

    def suggest(self, angles, free):
        """Propose MCP/PIP flexion of unoccupied fingers given the others.

        An initial guess only. It can cross a surface or a joint limit.
        Retest against the actual task including the approach and release.
        """
        names = set(free)
        if not names or not names < set(DIGITS):
            raise ValueError('Specify one to three free fingers by name')
        q = np.array(angles, dtype=float, copy=True)
        if q.ndim < 1 or q.shape[-1] != 27 or not np.isfinite(q).all():
            raise ValueError('Expected finite 27-coordinate arm poses')
        mask = np.repeat([d in names for d in DIGITS], 2)
        # Minimise squared distance in whitened space by changing only
        # the free angles. This is the conditional mean for a Gaussian.
        residual = self.cost(q[..., FLEXION])
        q[..., FLEXION[mask]] -= residual @ np.linalg.pinv(self.matrix[:, mask]).T
        return q


def files():
    for person in range(1, 11):
        for task in TASKS:
            if person == 3 and task == 'ReaCyl':
                continue  # Not present in the published 1.0 file list
            yield person, task, f'sub-{person:02d}_task-{task}_acq-cyberglove_motion.csv'


def inputs(root):
    digest = sha256()
    data = {}
    for person, task, name in files():
        path = root / name
        digest.update(name.encode())
        digest.update(sha256(path.read_bytes()).digest())
        # Release 1.0, time then the 18 channels of *_cyberglove_channels.tsv.
        v = np.loadtxt(path, delimiter=',')
        if v.shape[1] != 19 or not np.isfinite(v).all():
            raise ValueError(f'Unexpected recording {path}')
        k = np.round(np.linspace(0, len(v) - 1, 150)).astype(int)
        data[person, task] = v[k][:, [5, 6, 7, 8, 10, 11, 13, 14]]
    return data, digest.hexdigest()


def controls(x):
    """Shuffle intact fingers or replace one finger with two end angles."""
    rng = np.random.default_rng(82)
    shuffled, ends = x.copy(), x.copy()
    for i in range(0, 8, 2):
        shuffled[:, i:i+2] = rng.permutation(x[:, i:i+2])
    for row in ends:
        j = 2 * rng.integers(0, 4)
        row[j:j+2] = rng.choice([0., 90.])
    return x, shuffled, ends


def calibrate(root):
    data, identity = inputs(root)

    def stack(people, tasks):
        return np.vstack([v for (i, t), v in data.items() if i in people and t in tasks])

    train = stack(range(1, 7), TASKS[:6])
    calibration = stack([7, 8], TASKS[:6])
    same = stack([9, 10], TASKS[:6])
    novel = stack([9, 10], TASKS[6:])
    result = {
        'credit': 'Di Domenico et al. (2025), Reach&Grasp v1.0, CC BY 4.0. '
                  'Derived statistics and changes documented in coordination.md.',
        'source': SOURCE, 'input_digest': identity,
        'mean_deg': train.mean(axis=0).round(8).tolist(),
        'cov_deg2': np.cov(train.T).round(8).tolist(), 'review_at': None,
    }
    prior = Coordination(result)
    tree = cKDTree(train)

    def population(x):
        return np.linalg.norm(prior.cost(np.deg2rad(x)), axis=1)

    def adjacent(x):
        return np.linalg.norm(np.diff(x.reshape(-1, 4, 2), axis=1).reshape(-1, 6), axis=1)

    def nearest(x):
        return tree.query(x)[0]

    for metric in (population, adjacent, nearest):
        limit = np.quantile(metric(calibration), .99)
        if metric is population:
            result['review_at'] = round(float(limit), 8)
        print(metric.__name__, 'review above', round(float(limit), 6))
        for label, x in [('familiar', same), ('unseen', novel)]:
            flags = [np.count_nonzero(metric(v) > limit) for v in controls(x)]
            print(label, 'recorded / shuffled / end angles', *flags, 'of', len(x))
    for label, x in [('familiar', same), ('unseen', novel)]:
        q = np.zeros((len(x), 27))
        q[:, FLEXION] = np.deg2rad(x)
        for i, name in enumerate(DIGITS):
            cols = FLEXION[2*i:2*i+2]
            hidden = q.copy()
            hidden[:, cols] = 0
            others = [j for j in range(4) if abs(i-j) == 1]
            guesses = [prior.mean[2*i:2*i+2],
                       q[:, FLEXION].reshape(-1, 4, 2)[:, others].mean(axis=1),
                       prior.suggest(hidden, [name])[:, cols]]
            errors = [np.mean(np.abs(np.rad2deg(g - q[:, cols]))) for g in guesses]
            print(label, name, 'mean / adjacent / conditional MAE in degrees',
                  np.round(errors, 2))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    summary = calibrate(args.directory)
    if FIT.exists() and json.loads(FIT.read_text()) != summary:
        raise ValueError('Recomputed reference differs from coordination.json')
    print(json.dumps(summary, indent=2))
