"""Read scope-bound assembly, handling, movie and toolpath measurements."""
import json
import re
import subprocess
import sys

from model.pixel_bridge.contract import ROOT
from model.pixel_bridge.receipts import ASSEMBLY, B, PROFILES, digest, read
from product_verification import Status


def build(record=None, *, published=ASSEMBLY, configuration='bridge_case', angle=60.5):
    if record is None:
        record = read('assembly')
    steps = record['steps']
    route = ['wheel','hoop','cover','dummy','wrap','port']
    assert record['link'] == dict(link='#play=all', steps=route)
    assert record['revision'] in published
    assert set(steps) == set(route + ['hoop-trial'])
    fitted = ['plate']
    count = pairs = 0
    for name, part, needed in zip(route, ('rotor','ring','shield','dummy','sleeve','cable'),
                                   (13,45,11,15,21,10), strict=True):
        row = steps[name]
        assert row['status'] == 'passed'
        assert row['moving'] == [part] and row['prior'] == fitted
        assert row['configuration'] == ('stretched' if name == 'wrap' else configuration)
        assert len(row['overlap_mm3']) >= needed and max(row['overlap_mm3']) <= 1.e-5
        count += len(row['overlap_mm3'])
        pairs += len(fitted)*len(row['overlap_mm3'])
        fitted.append(part)
    assert abs(steps['hoop']['moves'][1]['turn_deg']-angle) < 1.e-6
    wrong = steps['hoop-trial']
    assert wrong['status'] == 'failed' and wrong['moving'] == ['ring']
    assert wrong['prior'] == ['plate','rotor'] and len(wrong['overlap_mm3']) >= 45
    assert max(wrong['overlap_mm3']) > 1 and wrong['peak']['second'] == 'rotor'
    return dict(steps=route, poses=count, pairs=pairs, blocked=wrong['peak'],
                rim_opening_percent=[6, 2.8], reference_only=['dummy','cable'])


def approach():
    record = read('handling')
    approach = {(row['head'],row['z']):row['drive'] for row in record['first']}
    assert min(approach[h,1.15] for h in (-15,0,15)) > 0
    assert approach[0,3.8] < 0 and approach[-25,1.15] < 0
    probes = record['probes']
    diagonal = probes['diagonals']
    assert [row['heading'] for row in diagonal] == [-15,15]
    assert all(row['minDrive'] > 0 and row['count'] >= 56 and row['largestStep'] < 1.2
               for row in diagonal)
    low = probes['straight']
    assert [row['x'] for row in low['survey']] == [-4.34,1.66,7.66]
    aim = [row['result'][low['angles'].index(0)] for row in low['survey']]
    assert min(aim) > 0
    assert all(row['result'][low['angles'].index(-180)] == 'rotor' for row in low['survey'])
    reach = record['reach']
    steer = reach['steering']
    assert steer['count'] >= 91 and steer['palmar'] > 0 and steer['twist'] < 0
    both = read('contact')
    assert both['poses'] == 136 and both['tilt'] == 8
    assert both['driverError'] < .001 and both['largestStep'] < 1.2
    assert min(both['fixedGap'], both['minSkinDrive']) > 0
    assert [i for r in both['ranges'] for i in range(r['from'],r['end']+1)] == list(range(96))
    bent = read('entry')
    assert [row['heading'] for row in bent] == [0,-15,15]
    for row in bent:
        assert row['count'] == 136 and row['contacts'] == 96 and row['crossings'] == 0
        assert min(row[k] for k in ('bound','drive','opposite','body_gap_mm','joint_stop_deg',
                                     'back','nail_mm')) > 0
        assert row['error'] <= .001 and row['largest_arm_step_deg'] < 7
        assert row['first']['nailGap'] >= row['nail_mm'] and row['first']['drive'] > 0
    conflicts = {}
    if reach['open'] < 0:
        conflicts['first_touch_mm'] = reach['open']
    if steer['alternate'] < 0:
        conflicts['swivel_recovery_mm'] = steer['alternate']
    if reach.get('strict'):
        conflicts['first_scene'] = reach['strict']
    flags = [row['strict'] for row in bent if row.get('strict')]
    if flags:
        conflicts['bent_scenes'] = flags
    status = Status.FAIL if conflicts else Status.PASS
    return status, dict(conflicts=conflicts, trials=record['first'], straight_drives=aim,
                        diagonals=diagonal, conditional_steering=steer,
                        first_of_either_envelope=both, bent_entries=bent)


def transfer():
    record = read('handling')
    reach, probes = record['reach'], record['probes']
    assert reach['count'] >= 533 and reach['contacts'] >= 299
    assert reach['guide'] and reach['blocked'] and record['lost_mm'] > .1
    assert min(reach[k] for k in ('drive','opposite','body_gap_mm','joint_stop_deg','back')) > 0
    assert reach['error'] <= .001 and reach['largest_arm_step_deg'] < 7
    assert reach['free']['margin'] > 0 and reach['free']['drive'] > 0
    assert 0 <= reach['crossings'] <= reach['count']
    assert (reach['bound'] < 0) == bool(reach['crossings'])
    rigid = [probes['straight']['rigid'], probes['inclined']]
    for trials in rigid:
        assert [row['z'] for row in trials] == [.65,1.15,2.15,3.8]
        assert all(row['clearance'] > 0 and not row['skinCrosses'] for row in trials)
        assert trials[0]['opens'] and not trials[-1]['opens']
    # Neither a re-seated finger nor a different opening ending at 95°
    # can certify a collision during the actual load transfer.
    blocked = (reach['crossings'] or min(reach['open'],reach['clamped'],reach['bound']) < 0
               or reach.get('strict'))
    status = Status.FAIL if blocked else Status.PASS
    return status, dict(articulated_skin=reach, alternate_fingers=rigid,
                        lost_contact_mm=record['lost_mm'],
                        reason='Conflicting hand geometry on the complete carry path' if blocked else None)


def hold():
    record = read('handling')
    loads = record['loads']
    result = {}
    for drag in ('None','0.15'):
        poor, grip, _ = loads['6_contacts_drag_'+drag]
        assert poor == 'impossible' and loads['2_contacts_drag_'+drag][1] == 'impossible'
        assert len(grip['contact_N']) == 6 and max(grip['contact_N']) <= 12
        assert min(grip['contact_N']) >= -.00001 and grip['contact_N'][0] >= .4
        assert (grip['backing_N'] > 0) == (drag == '0.15')
        result[drag] = grip
    # The statics solver was supplied contacts from the six-point side
    # grip. Equilibrium on overlapping bodies cannot qualify that hold.
    gap = record['reach']['clamped']
    status = Status.INCONCLUSIVE if gap < 0 else Status.PASS
    return status, dict(weight_N=2.943, friction=.50, free_joints=2,
                        lost_sides='impossible', friction_025='impossible', backing=result,
                        loaded_pose_gap_mm=gap,
                        reason='Load-bearing pose intersects the case' if gap < 0 else None)


def slice_check(data=None, *, prefix=B+'bridge'):
    if data is None:
        data = read('beds')
    results = {}
    assert set(data['beds']) == {'full','rim'}
    for job, material, solids in (('full','PETG',4), ('rim','TPU',1)):
        settings = data['settings'][job]
        bed = data['beds'][job]
        orca, cmd, run = bed['orca'], bed['commands'], bed['run']
        assert settings['printer_model'] == 'Qidi Q2C' and settings['nozzle_diameter'] == ['0.4']
        assert settings['filament_type'] == [material] and settings['layer_height'] == '0.2'
        if job == 'rim':
            assert '95A' in settings['filament_settings_id'][0]
        files = [0,2,1] if job == 'full' else [0,4,3]
        for name, n in zip(('printer','process','filament'),files,strict=True):
            assert orca['profiles'][name] == dict(file=PROFILES[n],sha256=digest(PROFILES[n]))
        assert not run['log_notices'] and not orca['review_required'] and not orca['notice_count']
        assert run['placement'] == 'center' and run['support_probe']['ok']
        assert not run['support_probe']['generated'] and run['primary_gcode_sha256']
        assert all(run[k] == orca[k] for k in ('support_probe','plate_estimates','placement',
                                               'slicer_version','primary_gcode_sha256'))
        assert orca['temperatures']['q2c_starts'][0]['verified']
        assert bed['solids'] == solids and bed['max_coordinate_error_mm'] <= .005
        assert bed['max_relative_volume_error'] <= .001
        assert bed['step_sha256'] == orca['cad']['step_sha256'] == digest(prefix+'_'+job+'.step')
        assert bed['stl_sha256'] == orca['cad']['stl_sha256'] == run['input_sha256']
        assert orca['cad']['source_sha256'] == digest(prefix+'_'+job+'.py')
        assert min(cmd[k] for k in ('chain_starts','edge_mm','least_start_overlap_mm')) > 0
        if job == 'full':
            assert min(cmd[k] for k in ('boss_running_mm','flange_running_mm','journal_room_mm',
                                         'axial_room_mm')) > 0
            assert cmd['pivot_start_span_mm'] < .35
            assert cmd['arch_span_mm'] < 2.5 and cmd['roof_stations'] >= 322
            assert cmd['roof_layers_min'] >= 8 and cmd['roof_centre_layers'] >= 9
            assert cmd['fixed_lands_layers'] == 28 and cmd['land_stations'] >= 78
            if prefix == B+'bridge':
                assert cmd['track_width_mm'] > 4.4 and cmd['rest_layers'] == 12
            else:
                assert prefix == 'model/pixel_roll/roll'
                assert min(cmd[k] for k in ('arm_side_mm','loaded_cam_clearance_mm','cam_floor_mm')) > 0
                assert cmd['cam_layers'] >= 9 and cmd['rest_layers'] == 10
        else:
            assert cmd['land_min_mm'] > 0 and cmd['front_bias_min_mm'] > 0
            assert cmd['key_web_min_mm'] > .6 and max(cmd['mic_span_mm'],cmd['front_span_mm']) < .5
        results[job] = dict(commands=cmd, estimate=run['plate_estimates'][0],
                            gcode=run['primary_gcode_sha256'])
    return results


def run_tests(args, require):
    completed = subprocess.run(args,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    if completed.returncode or not all(re.search(pattern, completed.stdout) for pattern in require):
        raise AssertionError('Failed or missing controls\n'+completed.stdout[-1500:])
    return completed.stdout


def use():
    movies = read('movies')
    assert set(movies) == {'use','assembly'}
    assert movies['use']['file'] == 'pixel-bridge.html' and movies['assembly']['file'] == ASSEMBLY
    for movie in movies.values():
        assert movie['captions'] and movie['silent'] and movie['codec'] == 'avc1'
        assert movie['width'] == 1280 and movie['height'] == 720
        assert movie['seconds'] > 8 and movie['changed'] > 400
    output = run_tests(['node','--test','--test-reporter=tap','tests/pixel-bridge.test.mjs',
                        'tests/bridge-browser.test.mjs'],
                       [r'# pass 7\b', r'# fail 0\b', r'# skipped 0\b', r'# todo 0\b',
                        'exact folded Arc link','180 complete contact faces','marked and annotated'])
    return dict(movies=movies, live=[line.strip() for line in output.splitlines()
                                    if line.strip().startswith('ok ')])


def regression():
    from model.pixel_bridge.contract import reviewed
    from model.pixel_bridge.verification import current_scope, make_plan
    old, denied = reviewed().assess(make_plan('arc'), variant='arc', scope=current_scope('arc'))
    assert all(denied['pixel.seat',key] == 'FAIL' for key in ('bank','discs','balance','height'))
    evidence = {row['id']:json.loads(row['summary']) for row in old['evidence']}
    measurements = evidence['pixel.seat.bank']['interference_mm3']
    assert not measurements['D56 @ 0,0 / 0deg turn 0']
    turns = sum(measurements['D56 @ 0,0 / 0deg turn 6'].values())
    shifted = sum(measurements['D56 @ 0,-2 / 0deg turn 0'].values())
    assert .46 < turns < .47 and .78 < shifted < .79
    assert sum(measurements['65x100 @ 0,0 / 0deg turn 0'].values()) > 1000
    balance = evidence['pixel.seat.balance']
    assert balance['at_zero'][0]['land']['centre_mm'] < -25
    assert balance['tilt'][-1]['tilt_deg'] > 1.9
    output = run_tests([sys.executable,'-m','pytest','-q','tests/test_pixel_contract.py'],
                       [r'\b16 passed\b'])
    return dict(arc=balance, spin_mm3=turns, shifted_mm3=shifted, controls=output.splitlines()[-1])
