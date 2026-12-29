"""Fit an unseen press, then check the rendered movement from scratch."""
import json
from pathlib import Path
import subprocess

import numpy as np
import pytest

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay
from examples.fit.comparison import save_views
from examples.fit.contact_pose import PadTarget, PalmTarget, fit_contacts, palm_axes
from examples.fit.coordination import Coordination
from examples.fit.obstacles import Obstacles, box, union
from examples.fit.posture import finger_profile, seed_fingers


ROOT = Path(__file__).resolve().parents[1]
SETUP = Setup((0., -395., 220.), 0.)
SEED = np.deg2rad([68, 50, 45, 79, -35, 5, 0, -13, 23, -6, -5,
                   35, 6, 36, 19, 36, -1, 36, 19, 39, -7, 42, 21, 34, -13, 37, 21])
FREEDOM = np.deg2rad([25, 25, 25, 23, 36, 8, 15, 22, 22, 20, 20] + [13, 3, 13, 7] * 4)
# Up in the anatomical frame at four recorded peaks. See pump.md
# for BrainCo attribution, derivation and the limitations of transfer.
UP = np.array([[-.5124, .8586, .0172], [-.5913, .8032, .0725],
               [-.5699, .8127, .1215], [-.6822, .7302, .0376]])
UP /= np.linalg.norm(UP, axis=1, keepdims=True)
FINGERS = np.deg2rad([[44.4, 7.3, 37.2], [30.1, -.6, 17.8],
                     [28.1, -6.3, 24.8], [37.7, -8.1, 6.2]])


def browser(**values):
    params = json.dumps(dict(centre=SETUP.centre, **values))
    output = subprocess.check_output(['node', 'tests/pump.mjs'], cwd=ROOT, input=params, text=True)
    return json.loads(output)


def field(p):
    # Reserve 10 mm above the shoulder of the bottle for 6 mm of travel.
    # Give free fingers extra room around its sides. Fit the actual head.
    return union(box(p, [-18, -15, 105], [18, 15, 110]), box(p, [-10, -10, 79], [10, 10, 105]),
                 box(p, [-36, -36, 0], [36, 36, 89]), (p[:, 2], np.tile([0., 0., 1.], (len(p), 1))))


@pytest.fixture(scope='module')
def native():
    return NativeArm()


def target(q, *, leading=False, digit='thumb', cosine=.8):
    mark = browser(q=q.tolist(), leading=leading, digit=digit)
    return PadTarget(mark, (0, 0, 110.08), (0, 0, -1), cosine)


def thumb(native):
    # First reach for a point. Reconsider where the contact will really
    # occur. Fit the leading pad with all other fingers and the work volume.
    def solve(seed, obstacles, palm=None, freedom=FREEDOM):
        mark = target(seed, leading=obstacles is not None)
        return fit_contacts(native, SETUP, 'r', seed, [mark], freedom=freedom, tolerance=.005,
                            coordination=.50, obstacles=obstacles, palm=palm)

    through = solve(SEED, None)
    obstacles = Obstacles(native, field, gap=.035, self_gap=.52)
    clear = solve(through, obstacles)
    mean = UP[:3].mean(axis=0)
    profile = mean / np.linalg.norm(mean)
    palm = PalmTarget(profile, [0, 0, 1], np.cos(np.deg2rad(6)))
    seed = through.copy()
    seed[11:] = np.deg2rad([[13, j, 9, 5] for j in [7, 0, -6, -12]]).ravel()
    seed = seed_fingers(native, SETUP, 'r', seed, FINGERS, scale=np.deg2rad(5),
                        freedom=np.deg2rad([22, 4, 22]), coordination=.4)
    held = solve(seed, obstacles, palm, np.r_[FREEDOM[:11], np.deg2rad([6, 2, 6, 6]*4)])
    control = np.deg2rad([[40.9, 6.4, 38.2], [30.5, -1.3, 18.], [29.4, -6.1, 26.1],
                          [42.6, -7.2, 4.5]])
    errors = [np.rad2deg(np.abs(finger_profile(native, SETUP, 'r', q) - control)).mean()
              for q in (clear, held)]
    assert errors[1] < errors[0] / 2
    print('Finger discrepancy in degrees', np.round(errors, 2))
    return through, clear.tolist(), held


def index(native):
    # A different strategy observed in episode 60. Use a coarse fit to
    # re-select the leading mark, then solve twice at the fine tolerance.
    up = np.array([-.881, .401, .252])
    palm = PalmTarget(up / np.linalg.norm(up), [0, 0, 1], np.cos(np.deg2rad(10)))
    scene = Obstacles(native, field, gap=.035, self_gap=.52)
    seed = SEED.copy()
    seed[4] = np.deg2rad(75)
    seed[11:] = np.deg2rad([[31, 9, 16, 6], [24, 1, 6, 6], [18, -6, 8, 7], [20, -13, 8, 7]]).ravel()
    freedom = np.deg2rad([25, 25, 25, 23, 36, 8, 15, 16, 16, 16, 16] + [14, 4, 14, 9]*4)
    for i, tolerance in enumerate([.005, 1.1, .005, .005]):
        mark = target(seed, digit='index', leading=i > 0, cosine=.48)
        seed = fit_contacts(native, SETUP, 'r', seed, [mark], freedom=freedom, tolerance=tolerance,
                            coordination=.50, obstacles=scene if i else None, palm=palm)
        if not i:
            through = seed
    return through, None, seed


def press(native, strategy, *, pictures=False):
    through, clear, held = strategy(native)
    prior = Coordination()
    assert prior.score(through) < prior.limit
    assert prior.score(held) < prior.limit
    frames = []
    for at in range(-12, 7):
        # Approach from the right, with a vertical tangent at the head.
        t = max(0, -at/12)
        delta = [55*t*t, -42*t*t, 40*t*t-at]
        q = native.translate(SETUP, 'r', held, delta, posture=held[:7], weights=np.ones(7))
        frames.append((at, q.tolist()))
    # The low diagonal approach hits the bottle even though the hand
    # arrives correctly at the head. Preserve one actual failing sample.
    low = None
    if strategy is thumb:
        t = 9/12
        low = native.translate(SETUP, 'r', held, [55*t*t, -42*t*t, 12*t*t+9],
                               posture=held[:7], weights=np.ones(7)).tolist()
    result = browser(unconstrained=through.tolist(), poses=frames, unconstrainedPalm=clear, low=low,
                     digit=strategy.__name__, pictures=pictures)
    assert len(result['limbs']) == 19
    assert result['results']['soap']['moves'] == 6
    replay(result['limbs'], result['results'], {'mm': 16, 'degrees': 6})
    assert result['results']['soap']['native']['bodyGap'] > 0
    if strategy is thumb:
        before, after = result['orientations']
        error = np.rad2deg(np.arccos(np.clip(np.array([before, after]) @ UP.T, -1, 1)))
        assert error[0].min() > 30
        assert error[1, 3] < 20
        print('Palm discrepancy in degrees', error.round(1))
    print({k: v for k, v in result.items() if k not in ('limbs', 'pictures')})
    return result['pictures']


@pytest.mark.parametrize('strategy', [thumb, index])
def test_pump(native, strategy):
    press(native, strategy)


@pytest.mark.parametrize('side', ['l', 'r'])
def test_palm_reflection(native, side):
    xyz, _ = native.pose(SETUP, side, SEED)
    axes = palm_axes(*xyz[native.radius + np.array([1, 13, 17, 25])], side)
    np.testing.assert_allclose(axes @ axes.T, np.eye(3), atol=1e-8)
    np.testing.assert_allclose(np.linalg.det(axes), 1 if side == 'r' else -1)


def test_unreachable_and_invalid(native):
    mark = target(SEED)
    with pytest.raises(ValueError, match='unit direction'):
        PadTarget(mark.mark, (0, 0, 0), (0, 0, -2), .5)
    with pytest.raises(ValueError, match='Unresolved pad target'):
        # No shoulder, elbow or wrist freedom.
        fit_contacts(native, SETUP, 'r', SEED, [mark], freedom=np.r_[np.zeros(7), FREEDOM[7:]],
                     tolerance=.001, coordination=.5, obstacles=None)


@pytest.mark.parametrize('side', ['l', 'r'])
def test_obstacle_derivative(native, side):
    # Differentiate through the actual bound vertices and the independent
    # hinge coordinates, including reflection. Use a plane with no edges.
    normal = np.array([-.31, .75, .946])
    normal /= np.linalg.norm(normal)

    def wall(p):
        return p @ normal - 10., np.tile(normal, (len(p), 1))

    scene = Obstacles(native, wall, gap=.03, self_gap=.52, edge_segments=2)
    rates = native.expand

    def residual(q):
        xyz, basis = native.pose(SETUP, side, q)
        return scene.evaluate(SETUP, side, xyz, basis, rates)

    direction = np.random.default_rng(42).normal(size=27)
    errors, jac = residual(SEED)
    assert min(errors) < -1
    eps = 1.e-7
    finite = (residual(SEED + eps * direction)[0] - residual(SEED - eps * direction)[0]) / (2 * eps)
    np.testing.assert_allclose(finite, jac @ direction, atol=.001, rtol=.0001)


def test_box_distance():
    d, n = box(np.array([[.25, 0., 0.], [1., -4., 5.]]), [-1]*3, [1]*3)
    np.testing.assert_allclose(d, [-.75, 5.])
    np.testing.assert_allclose(n, [[1., 0., 0.], [0., -.6, .8]])
    with pytest.raises(ValueError, match='box limits'):
        box(np.zeros((1, 3)), [1]*3, [-1]*3)


if __name__ == '__main__':
    # Update comparison renders from the checked fixtures only.
    solver = NativeArm()
    for example in (thumb, index):
        save_views(ROOT / 'examples/fit/pump', press(solver, example, pictures=True))
