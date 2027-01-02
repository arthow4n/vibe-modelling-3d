"""Scope the small demonstrations to measurements and the actual archived inputs."""
import json
from math import pi
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
PILOTS = ROOT/'examples/experiments'


def run(name, tmp_path):
    path = tmp_path/'result.json'
    command = [sys.executable, 'evaluate_model.py', str(PILOTS/name), '--summary', '--report', path]
    proc = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr + proc.stdout
    report = json.loads(path.read_text())
    assert report['ok'] and 'acceptance' not in report
    return report


def test_freeboard_changes_the_cut_before_drawing(tmp_path):
    report = run('level.py', tmp_path)
    assert not report['views'] and 'geometry' not in report
    study = report['experiment']
    failed = study['counterexample']
    assert failed['values']['freeboard'] == pytest.approx(2.987092)
    assert study['nominal_sample']['values']['freeboard'] == pytest.approx(4.414163)
    assert study['margin_per_input']['freeboard'] == pytest.approx(-.641624)
    assert all(c['agrees'] for c in study['controls'])
    choice = study['choice']
    assert choice == {'diameter_mm': 47}
    # A local repair is insufficient. 45 mm clears this point, then fails others.
    assert study['same_conditions']['design'] == {'diameter_mm': 45}
    assert study['alternatives'][1]['status'] == 'FAIL'
    rows = study['samples']
    for key in ('marker_g', 'thickness_mm'):
        at = dict(failed['at'], **{key: study['nominal'][key]})
        assert next(r for r in rows if r['design'] == failed['design'] and r['at'] == at)['status'] == 'PASS'
    chosen = [r for r in rows if r['design'] == choice]
    original = next(row for row in chosen if row['at'] == failed['at'])
    assert original['values']['freeboard'] == pytest.approx(3.938636)
    assert all(r['status'] == 'PASS' for r in chosen)
    assert all(any(r['at'] == s['at'] for r in chosen) for s in rows if s['status'] == 'FAIL')
    checks = [r for r in study['confirmation'] if r['design'] == choice]
    assert checks and all(c['status'] == 'PASS' and all(r['at'] != c['at'] for r in chosen) for c in checks)
    # Independent check at 3 mm freeboard. Find payload capacity in grams.
    def capacity(diameter):
        return pi*((diameter-.5)/2)**2 * ((11.5-3)*.99 - 11.5*.09)/1000
    assert capacity(46) < 12 < capacity(47)
    assert study['alternatives'][2]['counts']['FAIL'] == 1  # do not round 2.99979 up


def test_same_pickup_frames_expose_an_invalid_access_shortcut(tmp_path):
    report = run('pickup.py', tmp_path)
    study = report['experiment']
    assert report['decision']['state'] == 'open' and '--compare after' in report['decision']['command']
    assert study['choice'] is None
    assert study['counterexample']['at'] == dict(phase='loaded return', mouth_mm=-58, front_mm=40)
    assert study['neighbour']['at']['front_mm'] == 47.5
    assert study['try_next']['front_mm'] == 46.25
    samples = {(r['design']['include_stem'], r['at']['phase']): r['values']['reserve']
               for r in study['samples'] if r['at']['front_mm'] == 40 and r['at']['mouth_mm'] == -58}
    assert samples[True, 'touch'] == pytest.approx(4.519307)
    assert samples[True, 'loaded return'] == pytest.approx(-6.87318)
    assert samples[False, 'loaded return'] == pytest.approx(14.12682)
    assert samples[True, 'cycle'] == pytest.approx(-16.702425)
    assert samples[False, 'cycle'] == pytest.approx(5.797567)
    # Check the displayed geometry independently of the height calculation.
    case = runpy.run_path(str(PILOTS/'pickup.py'))
    for moment, full, hits in [(3980, False, False), (case['touch'], True, False), (3980, True, True)]:
        parts = case['profile'](moment, full).subject.objects
        volume = parts['probe'].obj.intersect(parts['face'].obj).Volume()
        assert (volume > .001) == hits
    assert case['frames'][3980][13] > 7 and case['frames'][4799.8][13] == 0


def test_working_pickup_contradicts_proxy_but_collision_controls_still_discriminate(tmp_path):
    study = run('harbour.py', tmp_path)['experiment']
    assert study['calibration'] == 'inconclusive' and study['choice'] is None
    assert study['counterexample']['values']['opening_arm'] == pytest.approx(-8.176)
    assert study['alternatives'][0]['status'] == 'INCONCLUSIVE'
    controls = json.loads((ROOT/'model/pixel_harbour/notes/contact.json').read_text())['controls']
    assert controls['newctl/dense']['clearWithGap'] == 77
    assert controls['newctl/shift']['clear'] == 0 and controls['newctl/shift']['samples'] == 20


def test_unaligned_usb_access_distinguishes_blocked_closed_and_open():
    source = ROOT/'model/pixel_arc'
    current = subprocess.run(['node', source/'touch.mjs'], cwd=ROOT, capture_output=True, text=True, check=True)
    record = json.loads(current.stdout)
    archived = json.loads((source/'notes/touch.json').read_text())
    assert record['angles'] == archived['angles'] and record['survey'] == archived['survey']
    rows = [value for lane in record['survey'] for value in lane['result']]
    assert sum(type(v) is str for v in rows) == 29
    assert sum(v < 0 for v in rows if type(v) is not str) == 5
    assert sum(v > 0 for v in rows if type(v) is not str) == 20


def test_rolling_head_clears_the_corrected_pan():
    spec = runpy.run_path(str(PILOTS/'rail.py'))
    pan = spec['design'].rail_pan().val()
    for angle in (0, 15, 30, 45, 90):
        row = spec['roll'](pan, angle_deg=angle, advance_mm=.95, handle_mm=27)
        assert row['gap'] > .1 and row['overlap'] < .001
