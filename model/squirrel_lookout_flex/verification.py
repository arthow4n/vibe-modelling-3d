"""Lookout Flex. Reopen STEP contacts and check the matching retained measurements."""
from dataclasses import replace
from functools import cache
from hashlib import sha256
import json
from pathlib import Path

from product_verification import Check, Evidence, Status, cli
from product_verification.acceptance import reviewed

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
VARIANTS = ('flex',)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def tested_inputs(files):
    """Retained results must not follow edits just because the CLI ran again."""
    identity = sha256()
    for path in sorted(files):
        identity.update((path+' '+digest(REPO/path)+'\n').encode())
    return identity.hexdigest()


def status(ok):
    return Status.PASS if ok else Status.FAIL


def bed_case(key, plate):
    profile = plate['settings']
    report = plate['orca']
    setup = dict(file=key+'.step', solids=plate['solids'], nozzle_mm=float(profile['nozzle_diameter'][0]),
                 layer_mm=float(profile['layer_height']), trees=profile['enable_support']=='1')
    shape = report['cad']
    build = plate['build']
    yes = (
        plate['name'] == key and len(build) == len(plate['adaptive']) == setup['solids']
        and not plate['enclosed_voids'] and plate['max_coordinate_error_mm'] <= .06
        and plate['max_relative_volume_error'] <= .0035
        and max(p['volume_difference_fraction'] for p in plate['adaptive']) < .001
        and shape['source_sha256'] == digest(ROOT/(key+'.py'))
        and shape['step_sha256'] == plate['step_sha256'] == digest(ROOT/setup['file'])
        and shape['stl_sha256'] == plate['stl_sha256']
        and profile['printer_model'] == 'Qidi Q2C' and profile['filament_type'] == ['PETG']
        and profile['wall_loops'] == '2' and profile['sparse_infill_density'] == '7%'
        and profile['sparse_infill_pattern'] == 'adaptivecubic'
        and report['placement'] == 'center' and report['temperatures']['q2c_starts'][0]['verified']
        and report['support_probe']['generated'] and report['notice_count'] == 0
        and setup['trees'] == (key in ('tail', 'flick_body'))
        and (not setup['trees'] or profile['support_type'] == 'tree(auto)')
        and (key != 'flick_body' or (
             plate['support_bounds_mm']['Support interface'][1][2] >= 5.8
             and max(b[1][0] for b in plate['support_bounds_mm'].values()) < 0))
        and (key != 'tail' or (plate['critical_regions_only']
             and plate['support_bounds_mm']['Support interface'][1][2] == 8.4
             and plate['support_bounds_mm']['Support'][1][1] < 29.))
        and min(p['least_build_margin_mm'] for p in build.values()) > 0
        and plate['part_g'] > 0 and bool(report['primary_gcode_sha256'])
        and max(plate['size_mm']) < 256)
    return dict(fixture=setup, status=status(yes), step_sha256=plate['step_sha256'],
                size_mm=plate['size_mm'], part_g=plate['part_g'], support_review=report['review_required'])


def make_plan(variant):
    plan, candidate, fixtures = reviewed(ROOT, variant)

    @cache
    def current():
        return tested_inputs(candidate['inputs']) == candidate['tested_sha256']

    @cache
    def read_case(name, body):
        if body == 'flick_body' and name not in ('pins', 'relief', 'flick'):
            return read(ROOT/'notes/flick'/(name+'.json'))
        return read(ROOT/'notes'/(name+'.json'))

    @cache
    def gravity(body):
        # A fresh load case, including actual normals on the two STEP solids.
        from model.squirrel_lookout_flex.load import load
        return load(read_case('beds', body))

    def check(family, key, report, summary, test):
        target = (('squirrel.'+family, key),)
        required = fixtures.get('/'.join(target[0]), {}).get('cases', ())
        reference = f'model/{ROOT.name}/notes/{report}.json'

        def run():
            if not current():
                yield Evidence(key, target, Status.INCONCLUSIVE, 'Inputs changed. Repeat affected measurements.',
                               reference, plan.scope)
                return
            valid, rows = True, []
            for body in ('body', 'flick_body'):
                passed, results = test(body, lambda name: read_case(name, body))
                valid = valid and passed
                rows.extend(dict(r, body=body) for r in results)
            observed = [row['fixture'] for row in rows]
            valid = valid and all(case in observed for case in required)
            valid = valid and all(row['status'] == Status.PASS for row in rows)
            yield Evidence(key, target, status(valid), summary, reference, plan.scope, tuple(rows))

        return Check(key, target, run)

    def original(body, note):
        span = read(ROOT/'notes/measure.json')[body]
        stance = 'lookout-flex' if body == 'body' else 'flick-flex'
        if note('sweep')['stance'] != stance:
            return False, ()
        if not 0 < span['after_mm'] < .5*span['before_mm']:
            return False, ()
        gaps = {(r['id'], r['x_mm']): r['gap_mm'] for r in note('sweep')['backGap']}
        if body == 'flick_body':
            shape = note('beds')['body']
            return (all(gaps[stance, x] > 0 for x in (-12.03, .03, 8.03))
                    and shape['name'] == body and shape['stl_sha256'] != read_case('beds', 'body')['body']['stl_sha256']
                    and note('beds')['tail'] == read_case('beds', 'body')['tail']
                    and note('root')['gate'] == read_case('root', 'body')['gate']
                    and note('installation')['review_sha256'] != read_case('installation', 'body')['review_sha256']), ()
        old = ROOT.parent/'squirrel_lookout'
        shared = read(old/'beds.json')['plates']['body']['stl_sha256']
        def shape(path):
            return path.read_bytes().split(b'DATA;', 1)[1]
        return (shared == note('beds')['body']['stl_sha256']
                and shape(ROOT/'body.step') == shape(old/'body.step')
                and all(gaps['lookout-flex', x] > gaps['flick', x] > 0
                        for x in (-12.03, .03, 8.03))), ()

    def stance(body, note):
        bounds = gravity(body)['continuous_bounds']
        return (len(bounds) == 4 and {r['tail_mass_factor'] for r in bounds} == {1., 1.05}
                and min(r['paw_margin_mm'] for r in bounds) > 0), ()

    def film(body, note):
        source = read(REPO/'docs/objects/flick.json')
        model = read(REPO/'docs/objects/lookout-flex.json')
        frames = [n for n, _ in model['poses']]
        return (all(model[k] == source[k] for k in ('poses', 'print', 'travel', 'rest', 'pitch'))
                and frames == note('playback')['pairs'] == list(range(1070, 1087))
                and all(gravity(body)['cases'][str(n)]['bends_deg'] == tuple(b) for n, b in model['poses'])), ()

    def captive(body, note):
        pins, envelope, sweep = map(note, ('pins', 'envelope', 'sweep'))
        return (len(pins) == 3 and all(
            pins[name]['stops_deg'] == [0., stop] and pins[name]['gap_on_bed_mm'] >= .3
            and min(pins[name]['blocked_mm3'][k] for k in ('below', 'above', 'through_bed', 'out_of_ring')) > 0
            for name, stop in [('lower', 34), ('middle', 88), ('tip', 132)])
            and len(envelope['seated']) == 6 and envelope['rejected_obstructed_pivot']
            and min(r['least_bound_mm'] for r in envelope['seated'].values()) >= 1.5
            and sweep['frames'] >= 1086 and sweep['maxPlaneOffset'] < .02
            and len(sweep['blocked']) == 7 and min(sweep['blocked'].values()) > 0), ()

    def load(body, note):
        full = gravity(body)
        rows = []
        for id in ('1076', '1078', 'upright_stress', 'all_stops'):
            r = full['cases'][id]
            yes = (r['no_heel'] == r['no_ledge'] == 'impossible' and r['sole_N'] > full['weight_N']
                   and min(r['each_journal_N']) > 0 and r['gravity_moment_Nmm'] > 0
                   and r['peak_rise_on_rock_mm'] > 0)
            rows.append(dict(fixture=dict(parts=len(note('beds')['tail']['build']),
                                          bends_deg=list(r['bends_deg'])), status=status(yes),
                             weight_N=full['weight_N'], **r))
        return json.loads(json.dumps(full)) == note('load') and len(full['cases']) == 20, rows

    def escape(body, note):
        old, latch = note('flick'), note('root')
        gate = latch['gate']
        case = old['loads']['upright_stress']
        return (old['max_pitch_draw_interference_mm3'] == 0 and old['straight_2mm_interference_mm3'] > 0
                and old['other_links_box_margin_mm'] > 0 and case['height_change_mm'] < 0
                and case['angles_deg'] == list(gravity(body)['cases']['upright_stress']['bends_deg'])
                and min(latch['blocked_mm3'][k] for k in ('reverse_1_deg', 'flick_pitch', 'lift_like_flick',
                                                          'pull_back', 'draw_without_rock')) > 0
                and gate['reduced_margin_through_3_deg_mm'] > 0
                and gate['planar_margin_through_5p5_deg_mm'] > 0 > gate['release_witness_mm']), ()

    def path(body, note):
        build, root = note('installation'), note('root')
        poses = build['draw_mm_turn_deg_overlap_mm3']
        return (build['separated_start'] and len(poses) == 23 and poses[15] == [0, 21, 0]
                and all(v == 0 for _, _, v in poses) and min(root['gap_at_0_3p5_6p5_mm']) >= .15
                and min(r[k] for r in note('envelope')['removal'].values() for k in ('rock_mm', 'slide_mm')) > 1.5
                and root['extracted_gap_mm'] >= 8 and note('sweep')['removalSamples'] >= 301
                and min(root['blocked_mm3'][k] for k in ('off_centre', 'folded_tip')) > 0), ()

    def playback(body, note):
        app, build = note('playback'), note('installation')
        hands = [note('hold-'+h)['Key'] for h in ('260', '340')]
        return (app['assembly'].startswith('reviews/squirrel-'+('lookout' if body == 'body' else 'flick')+'-flex-')
                and digest(REPO/'docs'/app['assembly']) == build['review_sha256']
                and app['entry']['model'] == ('lookout-flex' if body == 'body' else 'flick-flex')
                and app['entry']['position'] == 'Seated' and app['entry']['at'] == '3'
                and app['phone']['width'] <= 390 and app['passed'] == ['use', 'build', 'video', 'tour']
                and all(app['movies'][k]['codec_name'] == 'h264' for k in ('whole', 'remove', 'assembly'))
                and all(app['feedback'][k]['notes'] == 2 for k in ('use', 'seat', 'build'))
                and all(r['poses'] >= 57 and r['native']['poses'] == 2*r['poses'] and r['slip'] < .025
                        and max(r['maxGap'], r['support']['maxGap']) <= .26
                        and not any(side['flagged'] for side in r['native']['coordination'].values())
                        for r in hands)), ()

    def relief(body, note):
        data = note('relief')
        return (len(data['grooves']) == 9 and all(
            min(c['to_key_mm'], c['extra_guard_mm'], c['edge_mm']) > 0 and .4 <= c['first_coverage_mm'] < 1.
            for c in data['grooves']) and data['webs']['ledge']['section_mm2'] >= 5.6
            and data['webs']['shank']['section_mm2'] >= 22), ()

    def beds(body, note):
        support = note('relief')
        return (support['interface_samples'] > 0 and max(support['nearest_interface_edge_mm']) < .2,
                [bed_case(k, note('beds')['tail' if k == 'tail' else 'body']) for k in (body, 'tail')])

    def passage(body, note):
        rings, bands, seat = note('beds')['tail']['radial_gaps_mm'], note('bands'), note('seat')
        return (len(rings) == 3 and min(r[t][0] for r in rings for t in ('same', 'adjoining')) > .2
                and bands['section_count'] == 57 and all(
                    b['least_draw_gap_mm'] > .14 and max(b['pull_first_mm'], b['rear_1_deg_mm']) < -.05
                    and min(b['turn_gap_mm'][str(i)] for i in range(3, 22)) > 0 for b in bands['cases'])
                and len(seat) == 9 and max(abs(r['angle_deg']) for r in seat) <= 5.5
                and all(abs(r['net_gap_mm']) < 1e-6 for r in seat)
                and seat[0]['friction_case'] == 'possible' and seat[0]['assumed_friction'] == .03), ()

    return replace(plan, checks=(
        check('lookout', 'original', 'sweep', 'Both exposed spans, Lookout identity, back gaps and common tail', original),
        check('lookout', 'stance', 'load', 'Independent joint bounds and 5% heavier brush over the paws', stance),
        check('motion', 'film', 'playback', 'Flick poses, measured frames and matching CAD playback', film),
        check('motion', 'captive', 'pins', 'Printed spacing, both stops, axial pulls and other pairs', captive),
        check('capture', 'load', 'load', 'Full STEP contact reactions and gravity. Rigid links, no friction', load),
        check('capture', 'escape', 'root', 'Downhill Flick route, blocked pitch and reduced journal gate', escape),
        check('release', 'path', 'installation', 'Open links, slide down the flats and turn into the seat', path),
        check('release', 'playback', 'playback', 'Phone and desktop review, exports and separate grip study', playback),
        check('bed', 'relief', 'relief', 'Nine shallow cutouts clear the spindles and lower ledge', relief),
        check('print', 'beds', 'beds', 'Matched STEP beds and reviewed Q2C support paths', beds),
        check('print', 'passage', 'seat', 'Open bands and exit. Centred slice balance assumes friction 0.03', passage)))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
