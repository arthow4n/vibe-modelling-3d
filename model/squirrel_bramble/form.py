"""Recompute the cage and compare it with a finer limit grid."""
from collections import Counter
import json

import numpy as np

from model.squirrel_bramble.sculpt import cage
from model.squirrel_bramble.subdivision import _adjacent, basis, patches, samples


def measure():
    points, quads = cage()
    control = patches(points, quads)
    _, _, opposite = _adjacent(quads)
    if len(points)-len(quads) != 2:
        raise ValueError('Expected a closed cage without handles')
    ref = samples(points, quads, 4)
    t = np.linspace(0, 1, 17)
    grid = np.empty_like(ref)
    counts = np.asarray(list(map(len, control)))
    for n in np.unique(counts):
        b = basis(n, t)
        poles = np.array([p for p in control if len(p) == n])
        grid[counts == n] = np.einsum('ij,fjkd,lk->fild', b, poles, b, optimize=True)
    borders = np.stack((grid[:, 0], grid[:, :, -1], grid[:, -1, ::-1],
                        grid[:, ::-1, 0]), axis=1).reshape(-1, len(t), 3)
    gap = np.linalg.norm(borders-borders[opposite, ::-1], axis=-1).max()
    # Restrict the comparison to parameters between interpolation sites.
    selected = np.ones((17, 17), dtype=bool)
    ids = [0, 1, 2, 4, 8, 12, 14, 15, 16]
    selected[np.ix_(ids, ids)] = False
    diff = np.linalg.norm(grid-ref, axis=-1)[:, selected]
    if gap > 1e-8 or diff.max() > .02:
        raise ValueError(f'Check boundary gap {gap} or sampled deviation {diff.max()}')
    return dict(control_vertices=len(points), quads=len(quads), edges=len(opposite)//2,
                original_patches=dict(Counter(map(len, control))),
                boundary_max_mm=float(gap), additional_samples=diff.size,
                p99_mm=float(np.percentile(diff, 99)), max_mm=float(diff.max()))


if __name__ == '__main__':
    print(json.dumps(measure(), indent=2))
