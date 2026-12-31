"""Evidence providers for Key under the *existing* Pixel family plan.

No independent inventory or override of user requirements. A passing
diagnostic (e.g. a nominal centre load) cannot answer a different question.
"""
from dataclasses import replace
from functools import cache
import json
import subprocess
import traceback

from product_verification import Check, Evidence, Status
from model.pixel_arc.verification import BANK, bank_evidence, rectangles
from model.pixel_bridge import fit as common
from model.pixel_bridge.contract import ROOT
from model.pixel_bridge.receipts import PROFILES, StaleReceipt, digest
from model.pixel_key import drive, fit, key, review, seat
from model.pixel_key.records import ASSEMBLY, K, read


def assembly():
    data = read('assembly')
    steps = data['steps']
    route = ['button','hoop','wheel','cover','dummy','wrap','port']
    assert data['link'] == dict(link='#play=all',steps=route)
    assert data['revision'] in ASSEMBLY and set(steps) == {*route, 'hoop-trial'}
    wheel = ['rotor','ring','key']
    joins = [(['key'],['ring']), (['ring','key'],['rotor']), (wheel,['plate'])]
    fitted = ['plate',*wheel]
    for name in ('shield','dummy','sleeve','cable'):
        joins.append(([name],fitted))
        fitted = [*fitted,name]
    count = pairs = 0
    for name, (moving,fixed), needed in zip(route,joins,(21,25,25,11,15,28,10),strict=True):
        row = steps[name]
        assert row['moving'] == moving and row['prior'] == fixed
        assert row['configuration'] == ('stretched' if name=='wrap' else 'key_case')
        assert row['status'] == 'passed'
        assert len(row['overlap_mm3']) >= needed and max(row['overlap_mm3']) <= 1.e-5
        count += len(row['overlap_mm3'])
        pairs += len(moving)*len(fixed)*len(row['overlap_mm3'])
    bad = steps['hoop-trial']
    assert bad['moving'] == ['ring','key'] and bad['prior'] == ['rotor']
    assert bad['status']=='failed' and bad['peak']['second']=='rotor'
    assert max(bad['overlap_mm3']) > 1 and bad['moves'][1]['turn_deg'] == 30
    return dict(steps=route, poses=count, pairs=pairs, blocked=bad['peak'],
                opening_percent=[6,2.8], reference_only=['dummy','cable'])


def sliced():
    data = read('beds')
    results = {}
    assert set(data['beds']) == {'full','rim'}
    for job, material, solids in (('full','PETG',5), ('rim','TPU',1)):
        prefix = K+'key_'+job
        settings = data['settings'][job]
        bed = data['beds'][job]
        orca, cmd, run = bed['orca'], bed['commands'], bed['run']
        assert settings['printer_model']=='Qidi Q2C' and settings['nozzle_diameter']==['0.4']
        assert settings['filament_type']==[material] and settings['layer_height']=='0.2'
        assert settings['sparse_infill_density']=='100%'
        assert int(settings['wall_loops'])==(4 if job=='full' else 2)
        if job == 'rim':
            assert '95A' in settings['filament_settings_id'][0]
        files = [0,2,1] if job == 'full' else [0,4,3]
        for name,n in zip(('printer','process','filament'),files,strict=True):
            assert orca['profiles'][name] == dict(file=PROFILES[n],sha256=digest(PROFILES[n]))
        assert not run['log_notices'] and not orca['review_required'] and not orca['notice_count']
        assert run['placement']=='center' and run['support_probe']['ok']
        assert not run['support_probe']['generated'] and run['primary_gcode_sha256']
        assert all(run[k]==orca[k] for k in ('support_probe','plate_estimates','placement',
                                              'slicer_version','primary_gcode_sha256'))
        assert orca['temperatures']['q2c_starts'][0]['verified']
        assert bed['solids']==solids and bed['max_coordinate_error_mm'] <= .005
        assert bed['max_relative_volume_error'] <= .001
        assert bed['step_sha256']==orca['cad']['step_sha256']==digest(prefix+'.step')
        assert bed['stl_sha256']==orca['cad']['stl_sha256']==run['input_sha256']
        assert orca['cad']['source_sha256']==digest(prefix+'.py')
        assert min(cmd[k] for k in ('chain_starts','edge_mm','least_start_overlap_mm')) > 0
        if job == 'full':
            assert cmd['roof_stations'] >= 322 and cmd['return_stations'] >= 20
            assert cmd['fixed_lands_layers']==28 and cmd['land_stations'] >= 78
            checks = {k:cmd[k]>0 for k in ('boss_running_mm','flange_running_mm','journal_room_mm',
                      'axial_room_mm','arm_side_mm','loaded_cam_clearance_mm','cam_floor_mm','return_gap_mm')}
            checks.update(pivot_start=cmd['pivot_start_span_mm']<.35, arch=cmd['arch_span_mm']<2.5,
                          roof=cmd['roof_layers_min']>=8 and cmd['roof_centre_layers']>=9,
                          pins=cmd['pin_layers']>=9)
        else:
            assert cmd['land_min_mm'] > 0 and cmd['front_bias_min_mm'] > 0
            assert cmd['key_web_min_mm'] > .6 and max(cmd['mic_span_mm'],cmd['front_span_mm']) < .5
        results[job] = dict(commands=cmd,estimate=run['plate_estimates'][0],
                            gcode=run['primary_gcode_sha256'])
    # A good slice alone would still lack a strength or wear measurement.
    return (Status.INCONCLUSIVE if all(checks.values()) else Status.FAIL),dict(checks=checks,jobs=results)


def approach():
    hand = read('handling')
    trial = read('alternatives')
    for branch, n in [('0',70),('15',70),('-15',70),('reverse',70)]:
        r = hand[branch]['reach']
        assert r['phases']['reach']['samples']==n and r['body_gap_mm']>0
    assert [t['s'] for t in trial['turns']] == list(range(0,360,5))
    assert len(trial['bends']) == 56
    starts = [t for t in trial['turns'] if t['touch'] and not t['errors']]
    free = [t['s'] for t in starts if t['after25']['min']>=0 and not t['after25']['crossings']]
    bends = [t for t in trial['bends'] if 'where' in t]
    cleared = [t for t in bends if t['worst']>=0]
    directed = [t for t in cleared if 'other' in t and not any(t['other'])]
    reverse = trial['turns'][36]
    assert len(hand['offset']['offsets'])==13
    bad = len(free)!=72 or any(hand[b]['reach']['rejected'] for b in ('-15','15','reverse','offset'))
    return (Status.FAIL if bad else Status.INCONCLUSIVE),dict(
        touch=len(starts), through_25_deg=free, reverse=reverse,
        contacts=len(bends), middle_clear=len(cleared), usable_curl=len(directed),
        approach={b:hand[b]['reach']['phases']['reach'] for b in ('0','15','-15','reverse')},
        offsets=hand['offset']['offsets'])


def transfer(ring):
    hand = read('handling')
    counts = {'0':489,'15':71,'-15':71,'reverse':165,'pinch':116,'offset':13}
    for branch,count in counts.items():
        r = hand[branch]['reach']
        assert r['count']==count==sum(p['samples'] for p in r['phases'].values())
        assert r['rejected']==sum(p['samples']-p['passed'] for p in r['phases'].values())
    c = hand['controls']
    assert min(c[k][g] for k in ('high','lost') for g in ('skin','rigid')) > 1
    assert max(c['broken'][g] for g in ('skin','rigid')) < 0
    assert len(c['transfer'])==23
    loss = [t for t in c['transfer'] if t['min']>.001]
    torque = drive.evaluate(ring,hand)
    phases = hand['0']['reach']['phases']
    assert [(k,v['samples']) for k,v in phases.items()] == [
        ('reach',70),('press',95),('transfer',23),('brace',20),('lift',37),('return',36),
        ('loosen',20),('relax',23),('lower',95),('leave',70)]
    for name,hands in torque['tests'].items():
        assert set(hands)=={'rigid','skin'}
        for result in hands.values():
            assert len(result['trials'])==4
            assert all(row['count']>370 for row in result['trials'].values())
    stall = [name for name,hands in torque['tests'].items()
             if any(row['stalls'] for side in hands.values() for row in side['trials'].values())]
    bad = bool(loss or stall) or any(hand[n]['reach']['rejected'] for n in counts)
    # Even with no intersections, finite sampling and a free return
    # without a driver cannot certify the entire path.
    return (Status.FAIL if bad else Status.INCONCLUSIVE),dict(
        attempts={b:hand[b]['reach'] for b in ('0','reverse','pinch')},
        unsupported=len(loss), stalled=stall, worst=max(loss,key=lambda t:t['min'],default=None),
        controls={k:c[k] for k in ('high','broken','lost')}, drive=torque)


def hold(plate=None):
    h = read('handling')['0']
    loads = h['loads']
    assert set(loads)=={'skin','rigid'}
    for phase,n in (('lift',37),('return',36)):
        row = h['reach']['phases'][phase]
        assert row['samples']==n and row['contacts']==4*n
    cases = []
    for trial in loads.values():
        assert [site['key'] for site in trial['sites']]==['ring','ring','ring','sleeve']
        results = trial['solutions']
        assert results['no_sides']=='impossible'
        cases.extend(results[f'{mu}_{backing}'] for mu in ('0.45','0.50')
                     for backing in ('None','0.15','-0.15'))
    failed = 'impossible' in cases or any(
        h['reach']['phases'][p]['passed']!=h['reach']['phases'][p]['samples'] for p in ('lift','return'))
    if plate is None:
        plate = key.plate().val()
    moment = drive.pitch_balance(plate, loads, read('alternatives')['brace'])
    adverse = any(item['minimum_Nmm_per_N']['0.5']>=0 for item in moment['signed'].values())
    status = Status.FAIL if failed or adverse else Status.INCONCLUSIVE
    return status,dict(weight_N=2.943,loads=loads,pitch=moment)


def same_ring(a, b):
    """Prove equal oriented patches despite OpenCascade's choice of diagonal.

    Vertices must match exactly. Each changed triangle must belong to a
    complete convex quad in both meshes with the same directed perimeter.
    Allow just the rounding noise in the exported 0.0000001 mm coordinates.
    """
    import numpy as np

    def tri(i,j,k):
        return min((i,j,k),(j,k,i),(k,i,j))

    def points(mesh):
        flat = mesh[0]
        return list(zip(flat[::3],flat[1::3],flat[2::3],strict=True))

    source = points(a)
    lookup = {p:i for i,p in enumerate(source)}
    assert len(source)==len(lookup)

    def faces(mesh):
        vertices = points(mesh)
        assert len(vertices)==len(source) and set(vertices)==set(lookup)
        index = [lookup[p] for p in vertices]
        assert all(type(i) is int and 0<=i<len(index) for i in mesh[1])
        ids = [index[i] for i in mesh[1]]
        faces = {tri(*t) for t in zip(ids[::3],ids[1::3],ids[2::3],strict=True)}
        assert len(faces)*3==len(ids)
        return faces

    left,right = faces(a),faces(b)
    old,new = left-right,right-left
    if not old and not new:
        return
    edges = {(i,j):k for t in old for i,j,k in (t,t[1:]+t[:1],t[2:]+t[:2])}
    assert len(edges)==3*len(old)
    quads = []
    for (i,j),k in edges.items():
        if i>=j or (j,i) not in edges:
            continue
        n = edges[j,i]
        if tri(j,k,n) in new and tri(i,n,k) in new:
            quads.append((i,j,k,n))
    assert 2*len(quads)==len(old)==len(new)
    assert {t for i,j,k,n in quads for t in (tri(i,j,k),tri(j,i,n))} == old
    assert {t for i,j,k,n in quads for t in (tri(j,k,n),tri(i,n,k))} == new
    i,j,k,n = (np.asarray(source)[quads]*.01).transpose(1,0,2)
    normals = []
    for x,y,z,w in ((i,j,k,n),(j,i,n,k),(j,k,n,i),(i,n,k,j)):
        vector = np.cross(y-x,z-x)
        length = np.linalg.norm(vector,axis=1)
        assert np.all(length>0)
        normal = vector/length[:,None]
        assert np.max(np.abs(np.sum(normal*(w-x),axis=1))) <= 2e-7
        normals.append(normal)
    assert all(np.all(np.sum(v*normals[0],axis=1)>1-1e-9) for v in normals)


def compare_view(measured, displayed):
    a,b = (record['meshes']['ring'] for record in (measured,displayed))
    same_ring(a,b)
    assert dict(measured,meshes=dict(measured['meshes'],ring=b))==displayed


def use():
    # Compare the meshes and contact sites directly, even if someone
    # refreshes the download receipt using an old scene.
    measured = review.record({name:q.val() for name,q in key.installed().items()})
    path = 'docs/objects/pixel-key.json'
    compare_view(measured,json.loads((ROOT/path).read_text()))
    model = digest(path)
    clips = read('movies')
    assert set(clips)=={'use','assembly'} and clips['assembly']['file']==ASSEMBLY
    assert clips['use']['file']=='pixel-key.html'
    for clip in clips.values():
        assert clip['captions'] and clip['silent'] and clip['codec']=='avc1' and clip['seconds']>8
        assert clip['changed']>400 and clip['bytes']>10000
    proc = subprocess.run(['node','--test','--test-reporter=tap','tests/key-browser.test.mjs'],capture_output=True,text=True)
    if proc.returncode or any(key not in proc.stdout for key in ('Key inspection','skipped 0','pass 5')):
        return Status.INCONCLUSIVE,dict(output=(proc.stdout+proc.stderr)[-1400:])
    return Status.PASS,dict(movies=clips,mesh=model,live='Key inspection and painted poses',hands='offline only')


def provide(plan, cases):
    if not __debug__:
        raise RuntimeError('Pixel CAD checks require assertions')
    checks = []

    @cache
    def fitted():
        return {name:q.val() for name,q in key.installed().items()}

    @cache
    def loose():
        return key.sleeve().val()

    @cache
    def study():
        return seat.study(fitted())

    @cache
    def route():
        return assembly()

    def alignment():
        trials = study()
        groups = trials['groups']
        ok = all(trials['baseline'][k] for k in ('bank','discs'))
        return (Status.PASS if ok else Status.FAIL),dict(
            groups=groups,poses=trials['poses'],heights_mm=trials['heights_mm'],
            gaps_mm=trials['nominal_gap_mm'],scope='Full flat faces, nominal seated position')

    def balance():
        trial = study()
        screening = trial['ridges']
        assert len(screening)==6 and sum(r['count'] for r in screening.values())==540
        fine = trial['fine']
        assert fine['covered']==fine['cells']==2500
        ok = all(trial['baseline'].values()) and trial['exact']['passes']
        ok = ok and fine['residual_mm']>=seat.s.SPEC['residual_margin_mm']
        ok = ok and all(e['tilt_deg']['value']<=seat.s.SPEC['max_tilt_deg'] and
            max(e[k]['value'] for k in ('rise_mm','reversal_mm'))<=seat.s.SPEC['max_face_rise_mm']
            for e in screening.values())
        return (Status.PASS if ok else Status.FAIL),trial

    def bulk():
        result = fit.bulk(fitted())
        assert result['opening_gauge_mm']==23
        ok = result['total_mm']<=17.60001 and result['total_cm3']<=5.11
        ok = ok and min(result['upright_gaps_mm'].values())>0 and not result['gauge_intrusions_mm3']
        return (Status.PASS if ok else Status.FAIL),result

    def stack():
        result = fit.stack(fitted(),loose())
        # The nominal eight-bearing stack alone cannot establish a secure
        # fit with a receding side pad or a different handset edge radius.
        uncertain = min(result['front_bias_mm'].values())<=0 or result['lateral_slack_at_020_mm']>0
        return (Status.INCONCLUSIVE if uncertain else Status.PASS),dict(fit=result,assembly=route())

    def motion():
        result = fit.motion(fitted())
        control = result['controls']
        assert min(control[n] for n in ('through_stop_mm3','through_latch_mm3','through_floor_mm3'))>0
        assert control['uncut_land_mm3']['30']>.8
        assert len(result['samples'])==27
        bad = any(r['rigid_spare_mm']<=0 for r in result['capture']) or any(
            max(r['ring_key'], r['ring_rotor'], r['key_rotor'])>1e-5 or r['tangency_mm']>1e-5
            for r in result['samples'])
        return (Status.FAIL if bad else Status.INCONCLUSIVE),dict(
            screen=result, unresolved='Separate arms, guide cocking and capture under off-axis load')

    def add(parent, name, measure, path):
        target = (('pixel.'+parent,name),)
        def run():
            try:
                status,data = measure()
                summary = json.dumps(data,sort_keys=True,allow_nan=False)
            except AssertionError as exc:
                frame = traceback.extract_tb(exc.__traceback__)[-1]
                status = Status.FAIL
                summary = f'{frame.name} line {frame.lineno} {frame.line} {exc}'
            except (StaleReceipt, FileNotFoundError, KeyError) as exc:
                status,summary = Status.INCONCLUSIVE, f'Incomplete evidence {exc}'
            yield Evidence(name,target,status,summary,K+path,plan.scope)
        checks.append(Check(name,target,run))

    checks.append(Check('bank',BANK,lambda:(bank_evidence(fitted(),rectangles(),plan.scope,cases),)))
    add('seat','alignment',alignment,'seat.py')
    add('seat','balance',balance,'seat.py')
    add('pickup','approach',approach,'alternatives.mjs')
    add('pickup','transfer',lambda:transfer(fitted()['ring']),'handling.py')
    add('pickup','hold',lambda:hold(fitted()['plate']),'handling.py')
    add('motion','retention',motion,'fit.py')
    add('profile','bulk',bulk,'fit.py')
    add('fit','stack',stack,'fit.py')
    add('protect','access',lambda:(Status.PASS,dict(
        guards=fit.guards(fitted()),openings=common.controls(fitted()))),'fit.py')
    add('make','kit',lambda:(Status.PASS,dict(
        parts=fit.kit(fitted(),loose()),assembly=route())),'fit.py')
    add('make','slice',sliced,'paths.py')
    add('review','use',use,'movie.mjs')
    return replace(plan,checks=tuple(checks))
