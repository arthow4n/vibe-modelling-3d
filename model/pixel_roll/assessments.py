"""Use opposing observations as well as the nominal pickup."""
from product_verification import Status
from model.pixel_bridge.assessments import run_tests
from model.pixel_roll.records import ASSEMBLY, read

# (poses, intended contacts) in forward and return order, including
# both ends of the 180 mm withdrawal and the separately supported turn.
FULL = dict(reach=(70,0), press=(121,121), brace=(20,40), lift=(37,185),
            **{'return':(36,180)}, loosen=(20,40), lower=(122,122),
            ease=(24,0), turn=(1,0), resume=(23,0), leave=(70,0))


def path(row, expected):
    reach = row['reach']
    phases = reach['phases']
    assert {k:(v['samples'],v['contacts']) for k,v in phases.items()} == expected
    assert reach['count'] == sum(n for n,_ in expected.values())
    assert reach['rejected'] == sum(p['samples']-p['passed'] for p in phases.values())
    assert min(reach[k] for k in ('opposite','clear','nail','joint_stop_deg','body_gap_mm')) > 0
    assert reach['largest_arm_step_deg'] < 7 and reach['jump'] < 5.01
    assert reach['error'] < .001
    contact = row['opening']
    assert contact['count'] == expected.get('press',expected.get('offset'))[0]
    assert min(contact[k] for k in ('alignment','side','min_drive_mm')) > 0
    assert contact['max_steering_mu'] < .5
    return reach['rejected'] == 0 and not reach['first']


def approach():
    record = read('handling')
    assert set(record) == {'0','-15','15','offset'}
    centre = record['0']
    trials = {}
    for name in ('0','-15','15','offset'):
        row = record[name]
        expected = dict(reach=(70,0),press=(1,1))
        if name == 'offset':
            assert row['offsets'] == list(range(-6,7))
            expected = dict(offset=(13,13))
        else:
            assert row['opening']['first'] == centre['opening']['first']
        trials[name] = dict(clear=path(row,FULL if name == '0' else expected),
                            rejected=row['reach']['rejected'], first=row['reach']['first'],
                            drive_mm=row['opening']['min_drive_mm'],
                            steering_mu=row['opening']['max_steering_mu'])
    tests = centre['controls']
    for surface in ('skin','rigid'):
        assert tests['high'][surface] > 2 and tests['broken'][surface] < -.5
    drift = read('drift')
    assert drift['degrees'] == list(range(180,-1,-2)) and len(drift['contact_gaps']) == 91
    assert sum(abs(g) > .001 for g in drift['contact_gaps']) == drift['disagreement']
    start = drift['start']['original']
    assert start['skin']['key'] == start['rigid']['key'] == 'ring'
    assert 0 <= start['skin']['travel'] < .001 and 0 <= start['rigid']['gap'] < .001
    reverse = drift['reversed']['original']
    conflict = (abs(reverse['skin']['travel']) > .001 or
                abs(reverse['rigid']['gap']) > .001 or
                reverse['skin']['key'] != 'ring' or reverse['rigid']['key'] != 'ring')
    collision = (conflict or drift['straight_misses'] or drift['crossings']
                 or drift['disagreement'] or drift['missed'])
    failed = collision or any(not t['clear'] for t in trials.values())
    # The crown sweep can disprove recovery. Clearance alone would still
    # need actual arm reach, contact and steering through the whole return.
    status = Status.FAIL if failed else Status.INCONCLUSIVE
    return status, dict(entered=trials, interruptions=tests, recovery=drift,
                        reason='The same hand has no verified return from a turned start.')


def transfer():
    centre = read('handling')['0']
    clear = path(centre,FULL)
    reach = centre['reach']
    assert 120 < centre['sweep_deg'] < 121 and centre['stroke_mm'] > .9
    assert all(centre['controls']['lost'][s] > 1 for s in ('skin','rigid'))
    result = read('resistance')
    assert result['samples'] == 482 and result['weight_N'] > 0
    # Neither sample clearance nor restoring the same coordinates proves
    # a contact-preserving path or a force that actually folds the bow.
    unresolved = ['No continuous bound between whole-hand samples',
                  'The reverse stroke has no verified closing force']
    for name in ('skin','rigid'):
        r = result[name]
        assert r['contacts'] == 2*result['samples']
        assert r['sticking']+r['sliding'] == result['samples'] and r['sliding'] > 0
        assert 0 <= min(r['pad_gap_mm']) <= max(r['pad_gap_mm']) < .001
        assert r['min_sliding_cone_mm'] > 0
        assert r['worst_torque']['pitch_Nmm'] > 0 and 0 < r['peak_N'] <= 12
        assert not r['negative_drive'] and not r['insufficient_at_12N']
        if abs(r['worst_yaw']['yaw_per_N_mm']) > 1.e-6:
            unresolved.append(name+' sliding friction turns the free swivel')
        if r['stalls_with_005_mm']:
            unresolved.append(name+' cannot overcome the journal drag sensitivity case')
    status = Status.FAIL if not clear else Status.INCONCLUSIVE if unresolved else Status.PASS
    return status, dict(path=reach, press=centre['opening'], torque=result, unresolved=unresolved,
                        lost=centre['controls']['lost'], stroke_mm=centre['stroke_mm'])


def hold():
    centre = read('handling')['0']
    reached = path(centre,FULL)
    loads = centre['loads']
    assert set(loads) == {'skin','rigid'}
    for row in loads.values():
        sites = row['sites']
        assert [p['key'] for p in sites] == ['ring']*4+['sleeve']
        solutions = row['solutions']
        for regime in ('None','0.15','-0.15'):
            for mu in ('0.45','0.50'):
                case = solutions[mu+'_'+regime]
                assert isinstance(case,dict), (regime,mu,case)
                f = case['contact_N']
                assert len(f) == 5 and min(f) >= -.00001 and max(f) <= 12.00001
                assert f[0] >= .4 and (case['backing_N'] > 0) == (regime != 'None')
        for shift in ('left','right','out','in'):
            assert isinstance(solutions[shift],dict), shift
        assert solutions['no_sides'] == solutions['no_corner'] == 'impossible'
        assert solutions['0.25_None'] == 'impossible'
    ok = reached and centre['reach']['loaded'] > 0
    return Status.PASS if ok else Status.INCONCLUSIVE, dict(
        weight_N=2.943, free_axes=2, grips=loads,
        scope='Measured clamped pose only. Does not establish the opening motion.')


def turn():
    reach = read('handling')['0']['reach']
    turn = reach['turn']
    assert reach['blocked'] and turn['clear'] > 0
    assert turn['ends'][0]*turn['ends'][1] < 0
    assert turn['arrested'] < 0 and turn['crossing'] > 0
    for name in ('ease','resume','turn'):
        assert reach['phases'][name]['passed'] == FULL[name][0]
    return dict(**turn,clamped_blocked=reach['blocked'])


def use():
    clips = read('movies')
    assert set(clips) == {'use','assembly'}
    assert clips['use']['file'] == 'pixel-roll.html' and clips['assembly']['file'] == ASSEMBLY
    for v in clips.values():
        assert v['captions'] and v['silent'] and v['codec'] == 'avc1'
        assert v['width'] == 1280 and v['height'] == 720
        assert v['seconds'] > 8 and v['changed'] > 400
    output = run_tests(['node','--test','--test-reporter=tap','tests/pixel-roll.test.mjs',
                        'tests/roll-browser.test.mjs'],
                       [r'# pass 10\b',r'# fail 0\b',r'# skipped 0\b',r'# todo 0\b',
                        'exact folded Arc link','180 complete contact faces','marked and annotated',
                        'the drive bar turns with the bow', 'every native target', 'missed pickup on the public controls'])
    return dict(movies=clips, live=[line.strip() for line in output.splitlines()
                                    if line.strip().startswith('ok ')])
