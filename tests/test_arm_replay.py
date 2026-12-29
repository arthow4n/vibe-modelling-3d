"""Check the viewer independently against the installed MuJoCo arm."""
import json
from pathlib import Path
import subprocess

import numpy as np
import pytest

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay, review_tasks
from examples.fit.coordination import Coordination, FLEXION
from examples.fit.shoulders import separation
from examples.fit.trajectory import task, under_load
from model.dental_pods.turn import SETUP as POD_SETUP, loosen, study as original_pods


ROOT = Path(__file__).resolve().parents[1]
SETUP = Setup((90., -390., 230.), .21)


@pytest.fixture(scope='module')
def native():
    return NativeArm()


def scene(rows):
    source = """
      import {readFileSync} from 'node:fs'
      import {reach,limits} from './docs/objects/myoarm.mjs'
      const rows=JSON.parse(readFileSync(0,'utf-8'))
      console.log(JSON.stringify({limits,hands:rows.map(args=>reach(...args))}))
    """
    output = subprocess.check_output(
        ['node', '--input-type=module', '-e', source], cwd=ROOT,
        input=json.dumps(rows), text=True
    )
    return json.loads(output)


def test_matching_fk_on_both_sides(native):
    rng = np.random.default_rng(42)
    seeds = [*native.bounds.T, *rng.uniform(*native.bounds.T, size=(10, 27))]
    res = scene([[side, q.tolist(), SETUP.centre, SETUP.yaw]
                 for q in seeds for side in 'rl'])
    np.testing.assert_allclose(res['limits'], native.bounds, atol=1e-8, rtol=0)
    for h in res['hands']:
        native.replay(SETUP, h)


def test_joint_valid_arm_through_torso(native):
    # A range test alone accepts the zero pose.
    h, = scene([['r', [0.] * 27, SETUP.centre, SETUP.yaw]])['hands']
    gap, pair = native.replay(SETUP, h)
    assert gap < -10
    assert set(pair) == {'thorax_coll1', 'humerus_coll_r'}


def test_two_real_cap_contacts_still_need_a_common_body(native):
    old = original_pods()
    # This is the unmodified hand-only action, even its regrip at 70.
    for a, b in [(old['start'], old['end']), old['release']]:
        required, available = separation(native, a, b)
        assert required > available

    # Keep both wrist targets AND all distal locations. Let the elbows
    # and wrists articulate. The very same bound must admit this motion.
    seed = np.deg2rad([45, 25, 25, 90, 0, 5, -3])
    poses = []
    for name in ['start', 'end']:
        h, _ = old[name]
        q = np.r_[seed, old['r']['q'][3:]]
        frame = np.array(h['M'][1]).T
        opts = dict(posture=seed, weights=np.ones(7), clearance=1.)
        angles = native.fit_wrist(POD_SETUP, 'r', q, h['P'][1], frame, **opts)
        with pytest.raises(ValueError, match='basis'):
            native.fit_wrist(POD_SETUP, 'l', q, h['P'][1], frame, **opts)
        new, = scene([['r', angles.tolist(), POD_SETUP.centre, POD_SETUP.yaw]])['hands']
        assert native.replay(POD_SETUP, new)[0] > .99
        np.testing.assert_allclose(new['P'][1:], h['P'][1:], rtol=0, atol=.0003)
        poses.append((new, angles[4]))
    required, available = separation(native, *poses)
    assert required <= available


def test_short_lid_approach_can_jump_at_the_elbow_with_a_nearly_stationary_wrist(native):
    # Two adjacent solutions after six subdivisions on the approach to
    # the shared 60° stroke. Rejected trial pivot at x = 31 mm. Persist
    # the branch change even if a future solver finds a smoother way.
    angles = np.deg2rad([
        [21.241, 10.788, 11.020, 104.819, 1.323, -4.215, -12.608],
        [31.421, 6.947, 7.560, 105.265, 4.741, -4.401, -8.009],
    ])
    fingers = original_pods()['r']['q'][3:]
    hands = scene([['r', loosen(np.r_[a, fingers], 1).tolist(),
                    POD_SETUP.centre, POD_SETUP.yaw] for a in angles])['hands']
    first, second = hands
    assert np.linalg.norm(np.subtract(first['P'][1], second['P'][1])) < .1
    assert np.linalg.norm(np.subtract(first['arm']['elbow'], second['arm']['elbow'])) > 20
    assert all(native.replay(POD_SETUP, h)[0] > 1.9 for h in hands)
    # Isolate the position check. The actual trial limits angle to 7°.
    rows = [dict(label='reach', at=i, hand=h) for i, h in enumerate(hands)]
    with pytest.raises(ValueError, match='sampling jump'):
        replay(rows, dict(reach=dict(poses=2)), dict(degrees=15, mm=12))


def test_propose_only_unoccupied_finger_flexion():
    prior = Coordination()
    q = np.random.default_rng(27).uniform(0, 1, (3, 27))
    cols = FLEXION[2:6]
    changed = q.copy()
    changed[:, cols] = 0
    free = ['middle', 'ring']
    proposed = prior.suggest(q, free)
    np.testing.assert_allclose(proposed, prior.suggest(changed, free), atol=1e-12)
    fixed = np.setdiff1d(np.arange(27), cols)
    np.testing.assert_array_equal(proposed[:, fixed], q[:, fixed])
    assert np.all(prior.score(proposed) < prior.score(q))
    with pytest.raises(ValueError, match='free fingers'):
        prior.suggest(q, ['thumb'])


@pytest.mark.parametrize('side', ['l', 'r'])
def test_translate_keeps_grip_and_uses_the_arm(native, side):
    q = np.r_[np.deg2rad([67, 63, 65, 71, 30, 3, -10]), np.zeros(20)]
    delta = [0, 24, 10]
    moved = native.translate(SETUP, side, q, delta, posture=q[:7], weights=np.ones(7))
    a, b = scene([[side, angles.tolist(), SETUP.centre, SETUP.yaw]
                  for angles in (q, moved)])['hands']
    native.replay(SETUP, b)
    np.testing.assert_array_equal(q[7:], moved[7:])
    np.testing.assert_allclose(b['P'][1:], np.array(a['P'][1:]) + delta,
                               rtol=0, atol=.0002)
    np.testing.assert_allclose(b['M'][1:], a['M'][1:], rtol=0, atol=.000002)
    assert np.linalg.norm(np.subtract(b['arm']['elbow'], a['arm']['elbow'])) > 1


def test_failed_reach_is_not_a_free_translation(native):
    q = np.r_[np.deg2rad([67, 63, 65, 71, 30, 3, -10]), np.zeros(20)]
    with pytest.raises(ValueError, match='Unresolved wrist target'):
        native.translate(SETUP, 'r', q, [0, 2000, 0], posture=q[:7], weights=np.ones(7))
    with pytest.raises(ValueError, match='positive weights'):
        native.translate(SETUP, 'r', q, [0, 0, 0], posture=q[:7], weights=-np.ones(7))


@pytest.mark.parametrize('side', ['l', 'r'])
def test_compare_working_positions_without_releasing_grip(native, side):
    q = np.r_[np.deg2rad([67, 63, 65, 71, 30, 3, -10]), np.zeros(20)]
    other = Setup((65., -400., 215.), .17)
    options = dict(new_setup=other, posture=q[:7], weights=np.ones(7))
    with pytest.raises(ValueError, match='Specify body clearance'):
        native.translate(SETUP, side, q, [0]*3, **options)
    x = native.translate(SETUP, side, q, [0]*3, clearance=1., **options)
    a, b = scene([[side, values.tolist(), s.centre, s.yaw]
                  for values, s in [(q, SETUP), (x, other)]])['hands']
    gap, _ = native.replay(other, b)
    assert gap > 0.999
    np.testing.assert_array_equal(q[7:], x[7:])
    np.testing.assert_allclose(b['P'][1:], a['P'][1:], rtol=0, atol=.0002)
    assert np.linalg.norm(np.subtract(b['arm']['elbow'], a['arm']['elbow'])) > 5
    with pytest.raises(ValueError, match='Unresolved'):
        native.translate(SETUP, side, q, [0]*3, clearance=99., **options)


def test_study_checks_every_limb_and_the_transition_between_legal_poses(native):
    q = np.r_[np.deg2rad([67, 63, 65, 71, 30, 3, -10]), np.zeros(20)]
    held = native.translate(SETUP, 'r', q, [0, 2, 1], posture=q[:7], weights=np.ones(7))
    jump = native.translate(SETUP, 'r', q, [0, 24, 10], posture=q[:7], weights=np.ones(7))
    rest, a, b, late = scene([[side, values.tolist(), SETUP.centre, SETUP.yaw]
                              for side, values in zip('lrrr', [q, q, held, jump], strict=True)])['hands']
    rows = [dict(label='hold', at=i//2, hand=h) for i, h in enumerate([a, rest, b, rest])]
    result = {'hold': dict(poses=2, side='r', acquire=0, release=1, digits=['thumb'],
                           support=dict(actor='base hand', side='l', digits=['thumb', 'index']))}
    step = {'degrees': 4, 'mm': 6}
    replay(rows, result, step)
    assert result['hold']['native']['poses'] == 4
    assert result['hold']['native']['supportLimits']['index']['degrees'] == 0
    result['hold']['support']['side'] = 'r'
    with pytest.raises(ValueError, match='distinct supporting'):
        replay(rows, result, step)
    result['hold']['support']['side'] = 'l'
    with pytest.raises(ValueError, match='disappearing'):
        replay(rows[:-1], result, step)
    rows[2]['hand'] = late
    with pytest.raises(ValueError, match='sampling jump'):
        replay(rows, result, step)
    rows[2]['hand'] = scene([['r', [0.] * 27, SETUP.centre, SETUP.yaw]])['hands'][0]
    with pytest.raises(ValueError, match='gap'):
        replay(rows, result, step)


def test_connected_tasks_measure_loaded_posture_and_flag_discontinuities(tmp_path, native):
    q = np.r_[np.deg2rad([67, 63, 65, 71, 30, 3, -10]), np.zeros(20)]
    angles = [q.copy() for _ in range(5)]
    for pose, value in zip(angles, [20, -3, 6, -5, -15], strict=True):
        pose[6] = np.deg2rad(value)
    # The closest thumb approach to the upper stop is outside the
    # purchase. The wrist comes closest to its lower stop at release.
    angles[0][8] = native.bounds[8, 1]
    angles[2][8] = native.bounds[8, 1] - np.deg2rad(2)
    angles[3][5] = native.bounds[5, 0] + np.deg2rad(.25)
    hands = scene([['r', a.tolist(), SETUP.centre, SETUP.yaw] for a in angles])['hands']
    rows = [dict(label='turn', at=i, hand=h) for i, h in enumerate(hands)]
    loaded, = under_load(native, rows, [dict(acquire=1, release=3, digits=['thumb'])])
    assert loaded['peak'][2] == 6 and loaded['at'][2] == 2
    assert loaded['nearest']['thumb'] == dict(joint='cmc_abduction', at=2, stop='high', degrees=2)
    assert loaded['nearest']['wrist'] == dict(joint='deviation', at=3, stop='low', degrees=.25)
    assert 'index' not in loaded['nearest']
    with pytest.raises(ValueError, match='load endpoints'):
        under_load(native, rows, [dict(acquire=1, release=5, digits=['thumb'])])
    rows.append(dict(label='leave', at=0, hand=hands[-1]))
    labels = ['turn', 'leave']
    assert task(rows, labels)['r']['flexion'] == [-15, 20]
    record = tmp_path / 'comparison.md'
    record.write_text('No warning')
    alert = dict(at=3, flagged=2)
    report = dict(tasks=[dict(record=record, actions=labels)],
                  results=dict(turn=dict(native=dict(coordination=dict(r=alert))),
                               leave=dict(native=dict(coordination=dict(r=dict(flagged=0))))))
    with pytest.raises(ValueError, match='Review free fingers'):
        review_tasks(rows, report)
    record.write_text('turn r at 3 (2 flagged) — check the separate index during release')
    review_tasks(rows, report)
    rows[-1]['hand'] = hands[0]
    with pytest.raises(ValueError, match='Disconnected'):
        review_tasks(rows, report)


def test_pose_must_use_declared_torso_and_geometry(native):
    h, = scene([['l', [0.] * 27, SETUP.centre, SETUP.yaw]])['hands']
    with pytest.raises(ValueError, match='Torso'):
        native.replay(Setup((0., 0., 0.), SETUP.yaw), h)
    h['P'][1][0] += .1
    with pytest.raises(AssertionError):
        native.replay(SETUP, h)


@pytest.mark.parametrize('bad', ['hinge', 'nail', 'capsule'])
def test_pad_orientation_is_independently_replayed(native, bad):
    h, = scene([['l', [0.] * 27, SETUP.centre, SETUP.yaw]])['hands']
    if bad == 'hinge':
        h['J'][6]['axis'] = [-x for x in h['J'][6]['axis']]
    elif bad == 'nail':
        h['shapes'][6]['R'].reverse()
    else:
        thumb = h['shapes'][5]
        thumb['a'], thumb['b'] = thumb['b'], thumb['a']
    with pytest.raises(AssertionError):
        native.replay(SETUP, h)


def test_missing_or_out_of_range_angles(native):
    for q in ([], [0.] * 26, [np.nan] * 27):
        with pytest.raises(ValueError, match='finite'):
            native.pose(SETUP, 'l', q)
    bad = [0.] * 27
    bad[1] = native.bounds[1, 1] + .01
    with pytest.raises(ValueError, match='range'):
        native.pose(SETUP, 'r', bad)
    with pytest.raises(ValueError, match='r or l'):
        native.pose(SETUP, 'other', [0.] * 27)


def test_display_spline_and_overshoot():
    from scipy.interpolate import CubicSpline

    rng = np.random.default_rng(7)
    curves = [rng.normal(size=(size, 7)).tolist() for size in (4, 6, 11)]
    source = """
      import assert from 'node:assert/strict'
      import {readFileSync} from 'node:fs'
      import {jointPath,reach} from './docs/objects/myoarm.mjs'
      const rows=JSON.parse(readFileSync(0,'utf-8'))
      const paths=rows.map(jointPath)
      assert.throws(()=>jointPath([[0],[1],[2]]))
      assert.throws(()=>paths[0](1.01))
      const q=jointPath([1,0,0,1].map(x=>[0,x,...Array(25).fill(0)]))
      assert(q(.5)[1]<0)
      assert.throws(()=>reach('r',q(.5),[0,0,0]),/MyoArm pose/)
      console.log(JSON.stringify(paths.map(s=>Array.from({length:101},(_,i)=>s(i/100)))))
    """
    data = subprocess.check_output(['node', '--input-type=module', '-e', source], cwd=ROOT,
                                   input=json.dumps(curves), text=True)
    for points, display in zip(curves, json.loads(data), strict=True):
        expected = CubicSpline(np.linspace(0, 1, len(points)), points)
        np.testing.assert_allclose(display, expected(np.linspace(0, 1, 101)), atol=1e-12)
