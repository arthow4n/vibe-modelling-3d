"""Check the viewer independently against the installed MuJoCo arm."""
import json
from pathlib import Path
import subprocess

import numpy as np
import pytest

from examples.fit.arm import NativeArm, Setup
from examples.fit.check import replay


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
    result = {'hold': {'poses': 2}}
    step = {'degrees': 4, 'mm': 6}
    replay(rows, result, step)
    assert result['hold']['native']['poses'] == 4
    with pytest.raises(ValueError, match='disappearing'):
        replay(rows[:-1], result, step)
    rows[2]['hand'] = late
    with pytest.raises(ValueError, match='sampling jump'):
        replay(rows, result, step)
    rows[2]['hand'] = scene([['r', [0.] * 27, SETUP.centre, SETUP.yaw]])['hands'][0]
    with pytest.raises(ValueError, match='gap'):
        replay(rows, result, step)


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
