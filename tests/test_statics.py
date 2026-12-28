"""Analytic controls for contact equilibrium. No measured friction is implied."""
from dataclasses import replace
from math import sqrt
from types import SimpleNamespace

import numpy as np
import pytest

from physical_analysis.statics import PointContact, PointLoad, equilibrium

UP = (0, 0, 1)
ORIGIN = (0, 0, 0)
WEIGHT = PointLoad('base', ORIGIN, (0, 0, -10))
FOOT = PointContact('base', ORIGIN, UP, friction=.3)


def test_force_and_all_moments_must_balance_about_each_body():
    feet = [replace(FOOT, point_mm=(x, 0, 0)) for x in (-20, 20)]
    load = replace(WEIGHT, point_mm=(10, 0, 17))
    answer = equilibrium([load], feet)
    assert answer.status == 'possible'
    assert np.asarray(answer.forces_N)[:, 2] == pytest.approx((2.5, 7.5))
    # Positive normals only. Includes a pressure centre exactly on an edge.
    assert equilibrium([replace(load, point_mm=(20, 0, 0))], feet).status == 'possible'
    assert equilibrium([replace(load, point_mm=(21, 0, 0))], feet).status == 'impossible'
    assert equilibrium([replace(load, force_N=UP)], feet).status == 'impossible'
    # Zero net horizontal force, but resisting torque cannot exceed mu*W*arm.
    for sign in (-1, 1):
        for torque, status in [(59., 'possible'), (61., 'impossible')]:
            yaw = replace(WEIGHT, couple_Nmm=(0, 0, sign*torque))
            assert equilibrium([yaw], feet).status == status


def test_a_combined_mass_hides_slip_at_the_upper_interface():
    lid = PointContact('lid', ORIGIN, (0, 0, 5), friction=.2, other='base')
    press = PointLoad('lid', ORIGIN, (1, 0, -3))
    assert equilibrium([WEIGHT, replace(press, body='base')], [FOOT]).status == 'possible'
    assert equilibrium([WEIGHT, press], [FOOT, lid]).status == 'impossible'
    answer = equilibrium([WEIGHT, press], [FOOT, replace(lid, friction=.4)])
    assert answer.status == 'possible'
    assert np.allclose(answer.forces_N, [(-1, 0, 13), (-1, 0, 3)])


def test_opposed_jaws_are_limited_by_available_squeeze():
    jaws = [PointContact('base', (x, 0, 0), (-x, 0, 0), .5) for x in (-1, 1)]
    # Unlimited rigid jaws need a preload. The reported balancing forces expose it.
    answer = equilibrium([WEIGHT], jaws)
    assert np.allclose(answer.forces_N, [(10, 0, 5), (-10, 0, 5)])
    for cap, status in [(9, 'impossible'), (10, 'possible'), (0, 'impossible')]:
        assert equilibrium([WEIGHT], [replace(j, normal_limit_N=cap) for j in jaws]).status == status


def test_cone_bracketing_and_world_translation():
    p = (1e6, -2e6, 8e5)
    foot = replace(FOOT, point_mm=p)
    load = PointLoad('base', p, (2.9/sqrt(2), 2.9/sqrt(2), -10))
    coarse = equilibrium([load], [foot], sides=4)
    assert coarse.status == 'unresolved' and coarse.forces_N is None
    assert equilibrium([load], [foot], sides=8).status == 'possible'
    assert equilibrium([replace(load, force_N=(2.3, 2.3, -10))], [foot]).status == 'impossible'


def test_poor_scaling_and_solver_errors_cannot_supply_a_verdict(monkeypatch):
    # A tiny unsupported upward force beside an unrelated heavy article.
    tiny = PointLoad('lid', ORIGIN, (0, 0, 1e-10))
    assert equilibrium([WEIGHT, tiny], [FOOT, replace(FOOT, body='lid')]).status != 'possible'
    # Tiny wedge angle permits theoretical balance at enormous compression.
    jaws = [PointContact('base', (x, 0, 0), (-x, 0, 1e-14), 0.) for x in (-1, 1)]
    assert equilibrium([WEIGHT], jaws).status != 'impossible'
    monkeypatch.setattr('physical_analysis.statics.linprog', lambda *a, **k:
                        SimpleNamespace(success=False, status=4, message='numerical error'))
    assert equilibrium([WEIGHT], [FOOT]).status == 'unresolved'


@pytest.mark.parametrize('bad', [
    {'other': 'base'}, {'body': ''}, {'point_mm': (1, 2)}, {'normal': ORIGIN},
    {'normal': (0, 0, np.inf)}, {'friction': True}, {'friction': -1},
    {'friction': np.nan}, {'normal_limit_N': -1}])
def test_bad_inputs_do_not_become_physical_observations(bad):
    with pytest.raises(ValueError):
        equilibrium([WEIGHT], [replace(FOOT, **bad)])


def test_pressure_shares_load_by_area_and_respects_force_limits():
    # 10 N on 40 mm². The same plane cut into different triangles.
    feet = [FOOT, replace(FOOT, normal=(0, 0, 7))]
    result = equilibrium([WEIGHT], feet, areas_mm2=[10, 30])
    assert result.status == 'possible'
    assert result.peak_MPa == pytest.approx(.25)
    assert np.asarray(result.forces_N)[:, 2] == pytest.approx((2.5, 7.5))
    feet[1] = replace(feet[1], normal_limit_N=5)
    assert equilibrium([WEIGHT], feet, areas_mm2=[10, 30]).peak_MPa == pytest.approx(.5)
    assert equilibrium([WEIGHT], feet).peak_MPa is None


def test_pressure_excludes_bearings_but_includes_their_moments():
    contacts = [replace(FOOT, point_mm=(x, 0, 0), friction=mu) for x, mu in [(-1, .0), (1, .2)]]
    load = replace(WEIGHT, point_mm=(-.5, 0, 0))
    assert equilibrium([load], contacts, areas_mm2=[None, 5]).peak_MPa == pytest.approx(.5)
    assert equilibrium([load], contacts, areas_mm2=[5, None]).peak_MPa == pytest.approx(1.5)
    off = replace(load, point_mm=(2, 0, 0))
    answer = equilibrium([off], contacts, areas_mm2=[None, 5])
    assert answer.status == 'impossible' and answer.peak_MPa is None


@pytest.mark.parametrize('bad', [[], [None], [1, 2], [True], [-1], [0], [np.nan], [np.inf]])
def test_require_distinct_positive_patch_areas(bad):
    with pytest.raises(ValueError):
        equilibrium([WEIGHT], [FOOT], areas_mm2=bad)
