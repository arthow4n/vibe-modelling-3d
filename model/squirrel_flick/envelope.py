"""Look between poses. Conservative side-view separation over whole angle boxes."""
import json
from math import cos, radians, sin
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull

from model.squirrel_flick.motion import FOLD, FIRST, PRINT, PITCH, REST, TRAVEL, chain, draw
from model.squirrel_flick.meshes import triangles
from model.squirrel_flick.operate import DIR, NAMES

MARGIN = 1.5
THETA = np.deg2rad(np.arange(0., 360., 2.))
AXES = np.stack((np.cos(THETA), np.sin(THETA)))


def outline(points):
    return points[ConvexHull(points).vertices]


def rotate(points, degrees):
    a = radians(degrees)
    c, s = cos(a), sin(a)
    return points @ np.array([[c, s], [-s, c]])


def certify(fixed, lock, j, begin):
    """Fixed polygon and a lock, local to its bearing in the bed pose."""
    # These directions only supply sufficient separating axes. A missed
    # axis makes this test stricter, as does ignoring depth.
    border = (fixed @ AXES).max(axis=0)
    # Centre offsets depend on all upstream joints. Motion of the fixed
    # part cancels when comparing two links in the same rotating frame.
    radius = np.max(np.linalg.norm(lock, axis=1))
    arms = [radius+sum(PITCH[i:j]) if begin <= i <= j else 0. for i in range(3)]
    half = np.where(np.array(arms)>0, np.array(TRAVEL)/2., 0.)
    offset = list(chain(PRINT))[j][1]
    result = dict(accepted=0, least_bound_mm=1000., sampled_mm=1000., angles_deg=None)

    def visit(mid, width):
        origin, angle = list(chain(mid))[j]
        moving = rotate(lock, angle-offset)+origin
        separation = float(((moving @ AXES).min(axis=0)-border).max())
        if separation < result['sampled_mm']:
            result.update(sampled_mm=separation, angles_deg=mid.tolist())
        change = 2*np.sin(np.deg2rad(width)/2)*arms
        bound = separation-change.sum()
        if bound > MARGIN:
            result['accepted'] += 1
            result['least_bound_mm'] = min(result['least_bound_mm'], float(bound))
            return
        if separation < MARGIN or max(change)<.002:
            raise ValueError(f'Unresolved {separation} at {mid.tolist()}')
        i = np.argmax(change)
        w = width.copy()
        w[i] /= 2
        delta = width-w
        visit(mid-delta, w)
        visit(mid+delta, w)
    visit(half, half)
    return result


def withdrawal(body, folded):
    # The convex hull of the two translations at the ends contains
    # every intermediate point of the straight slide or lift.
    margin = []
    border = (body @ AXES).max(axis=0)
    for t in (0, 1):
        above = np.vstack([folded+np.array(draw(i))[[0, 2]] for i in [t, t+1]])
        separation = float(((above @ AXES).min(axis=0)-border).max())
        if separation < MARGIN:
            raise ValueError(f'Check withdrawal from {t}')
        margin.append(round(separation, 4))
    return margin


def outlines():
    data = json.loads(Path('docs/objects/flick.json').read_text())
    for key, values in [('first', FIRST), ('print', PRINT), ('pitch', PITCH),
                        ('rest', REST), ('travel', TRAVEL)]:
        if data[key] != list(values):
            raise ValueError(f'Check motion data for {key}')
    shapes = {}
    for job, keys in [('body', ['body']), ('tail', NAMES)]:
        raw = triangles(DIR/'.execution'/f'{job}.stl', job)
        for key, (xyz, _) in zip(keys, raw, strict=True):
            view = np.reshape(data['parts'][key][0], (-1, 3))/100.
            points = np.vstack([xyz, view])
            shapes[key] = outline(points[:, [0, 2] if key == 'body' else [0, 1]])
    return shapes


if __name__ == '__main__':
    shapes = outlines()
    labels = ['body', *NAMES]
    results = dict(margin_mm=MARGIN, seated={}, removal=[])
    fixed = shapes.copy()
    for j, ((xy, angle), (origin, rest)) in enumerate(zip(chain(PRINT), chain(FOLD), strict=True)):
        name = labels[j+2]
        local = shapes[name]-xy
        for k, other in enumerate(labels[:j+1]):
            results['seated'][other+' / '+name] = certify(fixed[other], local, j, max(0, k-1))
        fixed[name] = rotate(local, rest-angle)+origin
        results['removal'].append(withdrawal(fixed['body'], fixed[name]))
    # Negative control. A second copy of the seated lower lock at the
    # first pivot would obstruct the moving one.
    xy, _ = next(chain(PRINT))
    try:
        certify(fixed['lower'], shapes['lower']-xy, 0, 0)
    except ValueError as exc:
        if not str(exc).startswith('Unresolved '):
            raise
        results['rejected_obstructed_pivot'] = True
    else:
        raise ValueError('Missing obstruction at first pivot')
    print(json.dumps(results, indent=2))
