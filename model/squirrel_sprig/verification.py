"""Sprig's independent sculpture and removable-flexible-tail obligations."""
from dataclasses import replace
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

from product_verification import Check, Evidence, Status, cli
from product_verification.acceptance import reviewed

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
DOCS = REPO/'docs'
VARIANTS = ('sprig',)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def identity(files):
    token = sha256()
    for path in sorted(files):
        token.update(f'{path} {digest(REPO/path)}\n'.encode())
    return token.hexdigest()


def measured(fixture, passed, **values):
    return dict(fixture=fixture, status=Status.PASS if passed else Status.FAIL, **values)


def make_plan(variant):
    plan, candidate, fixtures = reviewed(ROOT, variant)

    @cache
    def current():
        return identity(candidate['inputs']) == candidate['tested_sha256']

    @cache
    def read(name='evidence'):
        return json.loads((ROOT/'notes'/f'{name}.json').read_text())

    def check(family, key, report, summary, test, *, unresolved=False):
        target = ('squirrel.' + family, key)
        reference = f'model/squirrel_sprig/notes/{report}'
        required = fixtures.get('/'.join(target), {}).get('cases', ())

        def run():
            if not current():
                yield Evidence(key, (target,), Status.INCONCLUSIVE, 'Inputs changed. Repeat affected checks.',
                               reference, plan.scope)
                return
            rows = tuple(test())
            observed = [row['fixture'] for row in rows]
            outcome = Status.PASS
            if any(row['status'] == Status.FAIL for row in rows):
                outcome = Status.FAIL
            elif (not rows or unresolved or any(row['status'] != Status.PASS for row in rows)
                  or any(case not in observed for case in required)):
                outcome = Status.INCONCLUSIVE
            yield Evidence(key, (target,), outcome, summary, reference, plan.scope, rows)

        return Check(key, (target,), run)

    def form():
        from PIL import Image
        seen = set()
        for name in ('drink', 'kernel', 'updraft', 'turning', 'rill', 'sentry', 'dawn', 'eddy',
                     'sprig', 'final'):
            path = DOCS/'images/sprig'/f'{name}.webp'
            with Image.open(path) as im:
                im.load()
                stamp = digest(path)
                yield measured(name, im.size == (1500, 452) and stamp not in seen,
                               width=im.width, height=im.height, image_sha256=stamp)
                seen.add(stamp)

    def stance():
        info = read()
        yield measured('upright', min(info['body_only_margin_mm'], info['rest']['min_edge_mm']) > 0,
                       alone_mm=info['body_only_margin_mm'], with_brush_mm=info['rest']['min_edge_mm'])
        for action in ('tuck', 'open'):
            poses = info['states'][action]['poses']
            heavy = [p for p in read('retention')['samples'] if p['action'] == action]
            margins = [p['gravity']['min_edge_mm'] for p in poses]
            stress = [p['margin_heavier_mm'] for p in heavy]
            full = [i/8 for i in range(9)]
            valid = ([p['fraction'] for p in poses] == full == [p['fraction'] for p in heavy]
                     and min(margins + stress) > 0)
            yield measured(action, valid, margin_mm=min(margins), extra_quarter_mm=min(stress))

    def flight():
        info = read()
        for key in ('tuck', 'open'):
            rows = info['states'][key]['poses']
            gap = min(min(r['stem'], r['crown']) for r in rows)
            tilted = min(rows[-1]['forward'], rows[-1]['backward'])
            valid = len(rows) == 9 and gap > 0 and tilted > 0 and min(r['root'] for r in rows) > -1e-5
            yield measured(key, valid, moving_clearance_mm=gap, rocked_crown_mm=tilted,
                           end_mm=rows[-1]['swing'])
        g = read('geometry')
        sweep = [info['states'][key]['poses'][-1]['swing'][0] for key in ('tuck', 'open')]
        yield measured('sweep', sweep[1] > sweep[0] and g['tests'] == 36 and g['wrongWayHits'] > 0,
                       sweep_mm=sweep[1]-sweep[0], **g)

    def waist():
        def strain(case, section):
            samples = list(zip(case['curvature'], section['extreme'], section['neutral_offset'],
                               section['datum_distance'], strict=True))
            strain = max(abs(k) * radius for k, radius, _, _ in samples)
            valid = (len(samples) == 14 and abs(strain - case['peak_strain']) < 1e-10
                     and all(0 < radius <= bound + abs(offset) + 1e-8
                             for _, radius, offset, bound in samples))
            return strain, valid

        for key in ('tuck', 'open'):
            broad = read('alternatives')['fuller']
            old = broad['bend'][key]
            new = read()['states'][key]
            before, first = strain(old, broad['section'])
            after, second = strain(new, read()['section'])
            for a, b in zip(old['cases'], new['cases'], strict=True):
                ok = (first and second and before > after > 0 and
                      a['E_MPa'] == b['E_MPa'] and old['turn'] == new['turn'] and
                      a['touch_N'] > b['touch_N'] > 0 and b['seating_component_N'] > 0)
                yield measured([key, b['E_MPa']], ok, broad_N=a['touch_N'],
                               broad_strain=before, revised_strain=after, **b)

    def weight():
        d, test = read(), read('retention')
        g, e = test['geometry'], test['envelope']
        conditions = [d['rest'], *(p['gravity'] for s in d['states'].values() for p in s['poses'])]
        ok = (len(conditions) == 19 and all(r['equilibrium'] == 'possible' and
              r['without_sides'] == 'impossible' and r['seating_N'] > 0 for r in conditions))
        yield measured('full', ok, mass_g=d['plates']['tail']['model_grams'], **d['rest'])
        floor = min(row['rise_mm'] for row in test['samples'])
        guarded = (not any(g['residual_mm3'].values()) and g['depth_mm'] >= 18 and e['angle_bounded']
                   and e['norm_bound'] < e['sine_limit'] and floor > 0 and test['rest_rise_mm'] > 0)
        yield measured('nominal', guarded, rise_mm=test['rest_rise_mm'], sample_min_mm=floor,
                       work_mJ=test['work_floor_mJ'], **e)
        yield measured('horizontal', test['flat_guide_bound_mm'] <= 0, rise_mm=test['flat_guide_bound_mm'])

    def sensitivity():
        loose = read('retention')['enlarged']
        yield measured('loose', loose['clearance_mm'] == .35 and not loose['angle_bounded'], **loose)
        result = read()['rest']['without_seat']
        status = {'impossible': Status.PASS, 'possible': Status.FAIL, 'unresolved': Status.INCONCLUSIVE}
        yield dict(fixture='no stop', status=status[result], solver=result)

    def assembly():
        record = read()['assembly']
        guide = DOCS/'reviews'/f"squirrel-sprig-{record['revision']}.html"
        poses = record['poses']
        success = (record['separated'] and len(poses) == 19 and
                   digest(guide) == record['html_sha256'] and
                   digest(ROOT/'assembly_guide.py') == record['source_sha256'] and
                   all(x['status'] == 'passed' and x['overlap_mm3'] == 0 for x in poses))
        yield measured('refit', success, samples=len(poses), move=record['moves'], revision=record['revision'])
        for key in ('upside_down', 'off_axis', 'overtravel'):
            overlap = record[key + '_mm3']
            yield measured(key, overlap > 0, overlap_mm3=overlap)

    def access():
        r = read('access')
        for side, gaps, clearance in zip(('l', 'r'), r['per_hand'], r['self_mm'], strict=True):
            valid = min(*gaps.values(), clearance, r['between_mm']) >= 0
            yield measured(side, valid, self_mm=clearance, between_mm=r['between_mm'], **gaps)
        yield measured('paired', not r['independent_targets'], missed=len(r['independent_targets']))

    def playback():
        r = read('playback')
        views, notes = r['paintedViews'], r['feedback']
        order = ['tuck', 'open', 'rest', 'release', 'refit']
        expected = [('tuck', 0, 'three', False)]
        for step in order:
            look = 'wide' if step in ('release', 'refit') else 'three'
            expected.extend((step, at, look, True) for at in (1, 0, .27, .5, .73))
        expected.extend(('refit', .73, camera, True)
                        for camera in ('side', 'face', 'front', 'back', 'root', 'wide'))
        # Plus the ends of the full guide and the single action, and a
        # detached view at each of the two phone widths.
        expected += [('refit', 1, 'wide', False)] + [('release', 1, 'wide', False)] * 3
        observed = [(v['step'], v['at'], v['look'], v['colour']) for v in views]
        match = (r['catalog'] and r['html_sha256'] == digest(DOCS/'reviews/squirrel-sprig.html') and
                 r['actions'] == order and observed == expected and
                 all(len(v['sha256']) == 64 for v in views))
        yield measured('actions', match, count=len(views), order=r['actions'], browser=r['browser'])
        yield measured('feedback', len(notes) == 2 and all(v['marked'] and v['notes'] == 2 for v in notes),
                       readers=notes)
        yield measured('phones', {v['mode'] for v in r['mobile']} == {'build', 'inspect'}, screens=r['mobile'])
        for name in ('all', 'one', 'assembly'):
            v = r['videos'][name]
            yield measured(name, v['codec_name'] == 'h264' and int(v['nb_frames']) > 1, **v)

    def relief():
        from cadquery import importers
        tail = importers.importStep(str(ROOT/'tail.step')).val()
        flat = sum(f.Area() for f in tail.Faces()
                   if abs(f.BoundingBox().zmax) < .001 and abs(f.BoundingBox().zmin) < .001)
        info = read()['plates']['tail']
        yield measured('underside', flat > 0 and info['open_runs'] == 0 and info['support_layers'] == 0,
                       area_mm2=flat, open_runs=info['open_runs'], supports=info['support_layers'])

    def beds():
        from cadquery import importers
        for name in ('body', 'tail'):
            row = read()['plates'][name]
            path = ROOT/f'{name}.step'
            part = importers.importStep(str(path)).val()
            ex = row['exchange']
            o = ex['orca']
            actual = o['profiles']
            process = json.loads((REPO/actual['process']['file']).read_text())
            fixture = dict(file=path.name, solids=len(part.Solids()), layer_mm=float(process['layer_height']),
                           supports=bool(row['support_layers']), machine=actual['printer']['file'].split('/')[-1])
            ok = (digest(path) == ex['step_sha256'] == o['cad']['step_sha256'] and
                  digest(ROOT/f'{name}.py') == o['cad']['source_sha256'] and
                  ex['stl_sha256'] == o['cad']['stl_sha256'] and ex['max_coordinate_error_mm'] <= .03 and
                  ex['max_relative_volume_error'] <= .001 and abs(part.Volume()-ex['step_mm3']) < .01 and
                  part.isValid() and len(part.Solids()) == 1 and not ex['enclosed_voids'] and
                  any(f.geomType() == 'BSPLINE' for f in part.Faces()) and
                  all(digest(REPO/v['file']) == v['sha256'] for v in actual.values()) and
                  o['placement'] == 'center' and o['notice_count'] == 0 and o['support_probe']['ok'] and
                  o['temperatures']['q2c_starts'][0]['verified'] and process['wall_loops'] == '2' and
                  process['sparse_infill_density'] == '7%' and process['sparse_infill_pattern'] == 'adaptivecubic')
            yield measured(fixture, ok, step_sha256=ex['step_sha256'], stl_sha256=ex['stl_sha256'],
                           estimate=o['plate_estimates'][0], review_required=o['review_required'])

    def support():
        b = read()['plates']['body']
        earlier = read('alternatives')['supports']
        ok = (all(x['stl'] == b['exchange']['stl_sha256'] for x in earlier)
              and earlier[0]['channel']['in_socket_mm'] > 0 and b['channel']['close_to_socket_mm'] == 0
              and b['whole_open_runs'] == 0 and b['support_layers'] > 0)
        yield measured('trees', ok, rejected_mm=earlier[0]['channel']['in_socket_mm'],
                       retained_mm=b['channel']['close_to_socket_mm'], spans=b['open_runs'],
                       longest_mm=b['largest_open_mm'])

    def passage():
        p = read('passage')
        for name in ('rounded', 'box', 'shifted'):
            minimum = min(row['min_bound_mm'] for row in p[name])
            ids = {k: v['exchange']['orca']['primary_gcode_sha256']['plate_1.gcode']
                   for k, v in read()['plates'].items()}
            yield measured(name, ids == p['gcode'] and (minimum > 0 if name != 'shifted' else minimum < 0),
                           min_bound_mm=minimum, pitch_mm=p['pitch_mm'])

    return replace(plan, checks=(
        check('sprig', 'form', 'form.md', 'Nine independent clay studies and the delivered pair', form),
        check('sprig', 'stance', 'load.md', 'Level table under gravity, including a heavier brush', stance),
        check('motion', 'travel', 'load.md', 'Prescribed movement, clearance and wrong-way control', flight),
        check('motion', 'recovery', 'load.md', 'Force sensitivity leaves elastic return and creep open',
              waist, unresolved=True),
        check('capture', 'gravity', 'retention.json', 'Nominal rigid key with the full raised brush', weight),
        check('capture', 'settled', 'load.md', 'Play and contact under load remain unresolved',
              sensitivity, unresolved=True),
        check('release', 'path', 'evidence.json', 'Straight insertion, reverse and three rigid obstructions', assembly),
        check('release', 'hands', 'handling.md', 'Tested grasp fails before withdrawal', access),
        check('release', 'viewer', 'playback.json', 'Workshop, motion, marked readers and videos', playback),
        check('bed', 'relief', 'form.md', 'Retained contact strip with curved sides, separate TPU plate', relief),
        check('print', 'beds', 'print.md', 'Both reopened STEP files and exact Q2C mesh inputs', beds),
        check('print', 'support', 'print.md', 'Uncertain finish and removal under the forepaws and muzzle',
              support, unresolved=True),
        check('print', 'passage', 'passage.json', 'Side-wall bounds leave the lip and seating fit unresolved',
              passage, unresolved=True)))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
