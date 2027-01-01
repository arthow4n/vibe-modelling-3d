"""No acceptance waiver. These are positive and negative checks of the instruments."""
from dataclasses import replace
from itertools import product
import json
from math import cos, radians, sin

import numpy as np
import pytest

from model.pixel_bridge import seating
from model.pixel_pickup import contact, rig, screens, study, support

REPORT = json.loads(study.REPORT.read_text())
VIEW = json.loads(study.PUBLIC.read_text())
RUNS = {k:v['result'] for k,v in REPORT['trials'].items()}


def test_recipe_and_replays_are_current():
    assert REPORT['inputs'] == study.inputs()
    assert set(RUNS) == set(study.CASES)
    assert set(VIEW['trials']) == set(study.REPLAYS)
    for name,item in VIEW['trials'].items():
        assert {k:v for k,v in item.items() if k != 'frames' and k != 'stem'} == REPORT['trials'][name]
        trial,frames = study.CASES[name],item['frames']
        assert np.allclose(item['stem'],trial.stem)
        assert frames[0][0] == 0.
        assert np.all(np.diff([r[0] for r in frames]) > 0)
        assert np.max(np.diff([r[0] for r in frames])) <= 10.001
        assert np.allclose(np.linalg.norm([r[4:8] for r in frames],axis=1),1)
        if trial.control == 'draw':
            assert np.allclose(frames[0][8:10],[trial.yaw,trial.tilt])
            assert frames[0][17] == 0.
            first = next(r for r in frames if r[19] is not None)
            assert first[0] == pytest.approx(RUNS[name]['first']['time_s']*1000)
            assert first[16] == RUNS[name]['first']['torque_Nmm']
            if RUNS[name]['free_at_s'] is not None:
                cleared = next(r for r in frames if r[18] > 0.)
                assert cleared[0] == pytest.approx(RUNS[name]['free_at_s']*1000)
                assert abs(cleared[15]) < 1e-8


def test_known_rays_and_normal_moment_sign():
    radius = rig.TUBE+6.75
    p = np.array([[0.,0.,0.], [0.,rig.RADIUS,20.], [0.,0.,20.]])
    d = np.array([[1.,0.,0.], [0.,0.,-1.], [0.,0.,-1.]])
    crossing = contact.crossing(p,d,radius)
    assert np.allclose(crossing[:2],[rig.RADIUS-radius,20.-radius])
    assert np.isinf(crossing[2])
    case = rig.Trial(0,0)
    rows = contact.touch(case,.2,'inside',np.array([0.,180.]),positions=True)
    first,opposite = rows
    # Far centreline is 2R from the joint. The reversed normal passes through it.
    assert first[0] == pytest.approx(2*rig.RADIUS*(rig.PIVOT_Z-first[5])/radius)
    assert first[1] < 0 and abs(opposite[0]) < 1e-7
    assert np.isnan(contact.touch(replace(case,high=24.),.2,'inside',[0.,90.,180.])).all()
    with pytest.raises(ValueError):
        contact.touch(case,-.1,'inside',[0.])
    with pytest.raises(ValueError):
        contact.touch(case,.2,'sideways',[0.])


@pytest.mark.parametrize('route',('inside','outside'))
def test_normal_arm_against_independent_gap_derivative(route):
    # Freeze the tip at the reported first contact. The derivative of the
    # signed separation per radian equals the normal opening arm in mm.
    for tilt,yaw,diagonal in product((0,5,10,15),(0,35,90,180,285),(-15,0,15)):
        case = rig.Trial(tilt,yaw,diagonal=diagonal)
        row, = contact.touch(case,.2,route,[yaw],positions=True)
        a,b = radians(yaw),radians(tilt)
        x,y,z = row[3:6]-[0.,rig.CENTRE_Y,rig.PIVOT_Z]
        u,v = x*cos(a)+y*sin(a), -x*sin(a)+y*cos(a)-rig.RADIUS
        def gap(angle):
            across = rig.RADIUS + v*cos(angle)-z*sin(angle)
            out = v*sin(angle)+z*cos(angle)
            return np.hypot(np.hypot(u,across)-rig.RADIUS,out)-rig.TUBE-case.radius
        assert abs(gap(b)) < 1e-6
        assert (gap(b+1e-6)-gap(b-1e-6))/2e-6 == pytest.approx(row[0],abs=1e-6)
        assert row[2] >= max(row[0],row[1])-1e-7


def test_flat_never_opens_on_normal_pressure_and_map_is_complete():
    for key,count in [('smooth',12960),('half_step',25920)]:
        rows = REPORT[key]
        assert {(r['route'],r['tilt']) for r in rows} == set(product(('inside','outside'),(0,5,10,15)))
        for r in rows:
            assert r['total'] == count
            if r['tilt'] == 0:
                assert r['positive'][0] == 0
            # The outside sweep at 5 degrees has one useful sector.
            # None of the eight rows work throughout the turn.
            sector = (21 if key == 'smooth' else 41) if r['route']=='outside' and r['tilt']==5 else 0
            assert r['all_at_yaw'][1] == sector
            assert sector < count//180
    assert len(VIEW['contacts']) == 24
    for m in VIEW['contacts']:
        assert len(m['rows']) == 72
        assert min(row[2]-row[1] for row in m['rows']) > -1e-6


def test_calibrated_reactions_and_load_path():
    assert study.controls(RUNS)['lever_measured_mm'] == pytest.approx(24.247,abs=.01)
    assert RUNS['high']['first'] is None and RUNS['high']['peak_N'] == 0.
    assert RUNS['slight']['first']['torque_Nmm'] > 0 > RUNS['slight']['first_15ms_Nmm_s']
    assert RUNS['flat']['first']['torque_Nmm'] < 0 and RUNS['flat']['peak_mm'] < .001
    assert RUNS['reverse']['guide_max_angle_deg'] > 45. and RUNS['reverse']['peak_mm'] < .001
    for name in ('aim-left','aim-right','diagonal','left','slip','across'):
        assert RUNS[name]['loss_after_1mm_ms'] > 0
    for suffix in ('','-time','-mesh','-hard','-fine'):
        assert RUNS['carry'+suffix]['after_exit']['min_normal_N'] > 0.
        assert RUNS['slip'+suffix]['first_loss_s'] > RUNS['slip'+suffix]['free_at_s']
        assert RUNS['slip'+suffix]['hold'] is None
        assert RUNS['catch'+suffix]['hold']['clearance_mm'] > 0.
    assert RUNS['carry']['after_exit']['backing_peak_N'] > 1.
    assert RUNS['return']['patch_peak_N'] > 12.
    for trial in RUNS.values():
        if 'withdrawal' not in trial:
            continue
        w = trial['withdrawal']
        net = w['mean_ring_N']+w['mean_backing_N']+w['mean_guide_N']-w['weight_N']
        assert net == pytest.approx(w['net_from_momentum_N'],abs=1e-4)
    bad = {**RUNS,'miss':RUNS['hang']}
    with pytest.raises(ValueError):
        study.controls(bad)


def test_discriminators_have_positive_and_negative_controls():
    assert screens.rocker(.5,.6)['through_vertical']
    assert screens.rocker(.5,.6)['yaw_fraction'] < .09
    assert not screens.rocker(4,.6)['through_vertical']
    assert screens.strap(0.)['payout_mm'] == 0.
    assert screens.strap(13.)['payout_mm'] == pytest.approx(13*np.pi)
    assert screens.toggle(26/2**.5)['input_per_output_N'] == pytest.approx(1.)
    assert screens.screen()['slider'] == dict(angles=72,forward=35,reversible=70)


def test_entire_gauges_and_missing_pose_controls(monkeypatch):
    placements = list(support.placements())
    assert len(placements) == len(VIEW['hulls']) == 360
    assert {(f.width,f.length,f.x,f.y,f.yaw) for _,f in placements} == {
        (h['width'],h['length'],h['x'],h['y'],h['yaw']) for h in VIEW['hulls']}
    assert min(h['residual'] for h in VIEW['hulls']) >= 2.
    required = list(product([f for family,f in placements if family in ('bank','disc')],seating.TURN))
    seating.coverage(required)
    with pytest.raises(ValueError):
        seating.coverage(required[:-1]+[required[0]])
    rectangle = seating.Face(65,100,0,-15,0)
    assert seating.measure(rectangle,6.5) == 6500.
    original = seating.Face.gauge
    monkeypatch.setattr(seating.Face,'gauge',lambda self,z:original(replace(self,width=56,length=0),z))
    with pytest.raises(ValueError):
        seating.measure(rectangle,6.5)


def test_nominal_fill_is_not_a_height_pass():
    support_data = REPORT['support']
    assert support_data == VIEW['support']
    assert support_data['solid_above_cm3'] > 5.11
    assert 0. < support_data['limit_deg'] < 1.
    for name,witness in support_data['witnesses'].items():
        one,two = witness['states']
        assert one['tilt_deg'] > 0. > two['tilt_deg']
        assert one['load_y'] < witness['crest'] < two['load_y']
        for state in (one,two):
            assert state['intersection_mm3'] < 1e-6 and state['lower_001_mm3'] > 0.
        if name == 'full':
            assert one['rise_mm'] < .65 < two['rise_mm']
        else:
            assert min(one['tilt_deg'],-two['tilt_deg']) > .5
    assert VIEW['trials']['flat']['overlay']['min_sample_mm'] < 0.
