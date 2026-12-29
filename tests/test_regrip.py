"""A turning hand, the moving base and controls for a matched reset."""
from copy import deepcopy
from subprocess import CalledProcessError

import numpy as np
import pytest
from scipy.spatial.transform import Rotation

from examples.fit.regrip import describe, same_purchases
from examples.fit.arm import NativeArm
from model.dental_pods.turn import comparison_frames, plan, study, trajectory


def points():
    palm = np.array([[0., 0., 0.], [-20., 70., 0.], [0., 80., 0.], [40., 65., 0.],
                     [-25., 110., 0.], [25., 110., 0.]])
    data = np.tile(palm, (2, 4, 1, 1))
    data[1] -= [0, 0, 85]
    data[0, 0] = Rotation.from_euler('z', -40, degrees=True).apply(palm)
    data[0, 2, 4:, 1] += 12
    return data


def test_report_distinguishes_a_moving_base_from_a_long_reset():
    data = points()
    first = describe(data)
    assert first['activeDegrees'] == 40 and first['baseDegrees'] == 0
    assert first['relativeReset'] == first['reset'] == .15
    # Camera pose and hand size alone cannot explain the change.
    view = Rotation.from_euler('xy', [13, 76], degrees=True).as_matrix()
    moved = 1.2 * data @ view.T + [13, 107, 32]
    assert describe(moved)['relativeReset'] == .15
    moved[:, 2] += [100, 20, -40]
    assert describe(moved)['reset'] > .8
    assert describe(moved)['relativeReset'] == .15
    moved[0, 2] += [100, 20, -40]
    assert describe(moved)['relativeReset'] > .8
    with pytest.raises(ValueError, match='landmarks'):
        describe(np.zeros_like(data))


def test_same_palm_excursions_can_add_or_cancel_as_the_base_turns():
    for turn, relative in [(-20, 20), (20, 60), (-40, 0)]:
        data = points()
        data[1, 0] = Rotation.from_euler('z', turn, degrees=True).apply(data[1, 0])
        result = describe(data)
        assert result['activeDegrees'] == 40
        assert result['baseDegrees'] == abs(turn)
        assert result['relativeDegrees'] == relative
        # A camera moving with respect to both hands can change the
        # apparent turn of either wrist but should cancel in this measure.
        data[:, 1] = data[:, 1] @ Rotation.from_euler('yx', [42, 19], degrees=True).as_matrix()
        assert describe(data)['relativeDegrees'] == relative


def test_compare_real_event_schedules_before_changing_the_strategy():
    def loaded(stroke, withdraw):
        rows, holds = trajectory(stroke, withdraw)
        assert all(rows[i][2] == 1 for a, b in zip(holds, holds[1:])
                   for i in [(a['release'] + b['acquire'])//2])
        return [rows[h['acquire']:h['release']+1] for h in holds]

    assert loaded(60, True) == loaded(60, False)
    assert len(loaded(30, False)) == 12


def test_compare_the_same_reset_when_extra_samples_are_added_on_one_side():
    for degrees in (30, 60):
        rows, holds = trajectory(degrees, False)
        a, b = holds[0]['release'], holds[1]['acquire']
        indices = [i if i <= a+4 else i+9 for i in range(len(rows))]
        _, start, reset, end = comparison_frames(rows, holds, indices)
        assert reset != (start+end)//2
        assert rows[indices.index(reset)] == (degrees, 30-degrees/2, 1, 0, 0)


def test_support_cannot_stop_while_it_turns_the_base_during_a_reset(capfd):
    trial = plan(NativeArm(), study(), 60, False, share=20)
    # Replay the real approach, both moving hands, first loaded stroke,
    # release and half the return. At the open-finger reset the cap is
    # still on its threads. Only the supporting hand carries the assembly.
    reset = trial['phases'][2]
    old, new = trial['frames'][reset-1:reset+1]
    assert old['lid'] == new['lid'] == 60 and old['yaw'] != new['yaw']
    new['left'] = old['left']
    with pytest.raises(CalledProcessError):
        study(trial)
    assert f'at {reset} support Left thumb relative travel' in capfd.readouterr().err


def test_cannot_credit_a_shorter_reset_by_altering_a_loaded_hand():
    holds = [dict(acquire=i, release=i+1, digits=['thumb', 'index']) for i in (0, 4)]
    grip = dict(object='cap', side='r', support=dict(object='vessel'), holds=holds)
    rows = [dict(at=i, hand=dict(side=side, arm=dict(elbow=[0, 0, 0]), P=[[0., 2., 3.]]))
            for i in range(6) for side in 'rl']
    old = dict(results={'turn': grip}, limbs=rows)
    new = deepcopy(old)
    new['limbs'][4]['hand']['P'][0][0] += 60  # free
    assert same_purchases(old, new, tolerance=.01) == 0
    for i in [2, 3, 8, 9]:
        changed = deepcopy(new)
        changed['limbs'][i]['hand']['P'][0][0] += .02
        with pytest.raises(ValueError, match='loaded hand'):
            same_purchases(old, changed, tolerance=.01)
    new['results']['turn']['object'] = 'different cap'
    with pytest.raises(ValueError, match='loaded intervals'):
        same_purchases(old, new, tolerance=.01)
