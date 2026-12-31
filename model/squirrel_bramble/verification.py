"""Bramble, with the shared shorter Flex stem and a new sculpted body."""
from dataclasses import replace
from functools import cache
import json
from pathlib import Path

from model.squirrel_lookout_flex.verification import bed_case, digest, read, status, tested_inputs
from product_verification import Check, Evidence, Status, cli
from product_verification.acceptance import denials, reviewed

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
FLEX = ROOT.parent/'squirrel_lookout_flex'
VARIANTS = ('bramble',)


def make_plan(variant):
    plan, candidate, fixtures = reviewed(ROOT, variant)

    @cache
    def current():
        return tested_inputs(candidate['inputs']) == candidate['tested_sha256']

    @cache
    def note(name, folder=ROOT):
        return read(folder/'notes'/(name+'.json'))

    @cache
    def gravity():
        # Reopen both STEP files and resolve actual contact normals.
        from model.squirrel_bramble.mechanics import balance
        return balance(note('beds'))

    def check(family, key, report, summary, test, folder=ROOT):
        targets = (('squirrel.'+family, key),)
        required = fixtures.get('/'.join(targets[0]), {}).get('cases', ())
        reference = f'model/{folder.name}/notes/{report}'

        def run():
            if not current():
                yield Evidence(key, targets, Status.INCONCLUSIVE, 'Inputs changed. Repeat affected checks.',
                               reference, plan.scope)
                return
            result, rows = test()
            outcome = result if isinstance(result, Status) else status(result)
            observed = [row['fixture'] for row in rows]
            if any(row['status'] != Status.PASS for row in rows):
                outcome = Status.FAIL
            elif any(case not in observed for case in required):
                outcome = Status.INCONCLUSIVE
            yield Evidence(key, targets, outcome, summary, reference, plan.scope, tuple(rows))

        return Check(key, targets, run)

    def form():
        data, skin = note('form'), note('skin')
        body = note('beds')['body']

        def shape(path):
            return path.read_bytes().split(b'DATA;', 1)[1]

        old = ROOT.parent/'squirrel_lookout'
        gaps = {(r['id'], r['x_mm']): r['gap_mm'] for r in note('sweep')['backGap']}
        return (data['control_vertices']-data['edges']+data['quads'] == 2
                and data['additional_samples'] >= 330000 and data['boundary_max_mm'] < 1e-8
                and skin['sliced']['crossings'] == skin['viewer']['crossings'] == 0
                and skin['stl_sha256'] == body['stl_sha256']
                and data['max_mm'] < .02 and body['surfaces']['BSPLINE'] >= 1400
                and body['surfaces']['PLANE'] < 30 and body['solids'] == 1
                and shape(ROOT/'body.step') != shape(FLEX/'body.step') == shape(old/'body.step')
                and all(gaps['bramble', x] > 0 for x in (-12.03, .03, 8.03))), ()

    def stance():
        bounds = gravity()['continuous_bounds']
        return (len(bounds) == 6 and len({r['tail_g'] for r in bounds}) == 3
                and max(r['tail_g'] for r in bounds) >= note('beds')['tail']['orca']['plate_estimates'][0]['filament_g']
                and min(r['paw_margin_mm'] for r in bounds) > 0), ()

    def film():
        source = read(REPO/'docs/objects/flick.json')
        model = read(REPO/'docs/objects/lookout-flex.json')
        frames = [n for n, _ in model['poses']]
        return (all(model[k] == source[k] for k in ('poses', 'print', 'travel', 'rest', 'pitch'))
                and frames == note('playback')['pairs'] == list(range(1070, 1087))
                and all(gravity()['cases'][str(n)]['bends_deg'] == b for n, b in model['poses'])), ()

    def captive():
        # Bramble changes the body. The three inter-link bounds and
        # physical pin geometry depend only on the unmodified brush.
        pins, old = note('pins', FLEX), note('envelope', FLEX)
        envelope, sweep = note('envelope'), note('sweep')
        pairs = [r for k, r in old['seated'].items() if not k.startswith('body / ')]
        pairs.extend(envelope['seated'].values())
        return (digest(FLEX/'tail.step') == note('beds')['tail']['delivered_step_sha256']
                and len(pins) == 3 and all(
                    pins[name]['stops_deg'] == [0., stop] and pins[name]['gap_on_bed_mm'] >= .3
                    and min(pins[name]['blocked_mm3'][k] for k in ('below', 'above', 'through_bed', 'out_of_ring')) > 0
                    for name, stop in [('lower', 34), ('middle', 88), ('tip', 132)])
                and len(pairs) == 6 and envelope['obstruction_detected']
                and min(r['least_bound_mm'] for r in pairs) >= 1.5
                and sweep['frames'] >= 1086 and sweep['maxPlaneOffset'] < .02
                and sweep['tests'] >= 9000 and sweep['seamWitnesses'] > 0
                and len(sweep['blocked']) == 7 and min(sweep['blocked'].values()) > 0), ()

    def load():
        full = gravity()
        rows = []
        for key in ('1076', '1078', 'upright_stress', 'all_stops'):
            r = full['cases'][key]
            yes = (r['no_heel'] == r['no_ledge'] == 'impossible' and r['sole_N'] > full['weight_N']
                   and min(r['each_journal_N']) > 0 and r['moment_Nmm'] > 0)
            rows.append(dict(fixture=dict(parts=len(note('beds')['tail']['feed']), bends_deg=r['bends_deg']),
                             status=status(yes), weight_N=full['weight_N'], **r))
        return json.loads(json.dumps(full)) == note('load') and len(full['cases']) == 20, rows

    def shared():
        profile, plates, parent = note('stem'), note('beds'), note('acceptance', FLEX)
        # Re-evaluate completeness and identity of the two-body claim
        # rather than taking the parent label as a third-body result.
        expected = reviewed(FLEX, 'flex')
        other = denials(*expected, parent['report'], claim='print')
        fit = profile['seated_overlap_mm3'] == profile['tilted_overlap_mm3'] == 0
        return (not other and parent['acceptance'] == dict(claim='print', decision='PASS', reasons=[])
                and profile['body_sha256'] == plates['body']['step_sha256'] == digest(ROOT/'body.step')
                and profile['shared_sha256'] == digest(FLEX/'tail.step') == plates['tail']['delivered_step_sha256']
                and profile['shared_sha256'] != profile['original_sha256']
                and profile['differences_below_x30_mm3'] == [0, 0]
                and 0 < profile['shared_span_mm'] < .5*profile['original_span_mm']
                and fit and abs(profile['seated_gap_mm']) < 1e-6 and profile['tilted_gap_mm'] >= .15
                and profile['full_tail_g'] == gravity()['tail_g']
                and profile['upright'] == gravity()['cases']['upright_stress']
                and profile['least_paw_margin_mm'] > 0 and note('sweep')['stance'] == 'bramble'), ()

    def escape():
        latch = note('root')
        gate = latch['gate']
        return (abs(latch['seated_gap_mm']) < 1e-6 and latch['seated_overlap_mm3'] == 0
                and min(latch['blocked_mm3'][k] for k in ('reverse_1_deg', 'flick_pitch', 'lift_like_flick',
                                                          'pull_back', 'draw_without_rock')) > 0
                and gate['reduced_margin_through_3_deg_mm'] > 0
                and gate['planar_margin_through_5p5_deg_mm'] > 0 > gate['release_witness_mm']), ()

    def path():
        build, root = note('installation'), note('root')
        poses = build['draw_mm_turn_deg_overlap_mm3']
        return (build['guide_sha256'] == digest(ROOT/'assembly_guide.py')
                and build['separated_start'] and len(poses) == 23 and poses[15] == [0, 21, 0]
                and all(v == 0 for _, _, v in poses) and min(root['gap_at_0_3p5_6p5_mm']) >= .15
                and root['lateral_mm'] == [-.15, .15]
                and len(note('envelope')['removal']) == 3
                and min(r[k] for r in note('envelope')['removal'].values() for k in ('rock_mm', 'slide_mm')) > 1.5
                and root['extracted_gap_mm'] >= 8 and note('sweep')['removalSamples'] >= 301
                and min(root['blocked_mm3'][k] for k in ('off_centre', 'folded_tip')) > 0), ()

    def playback():
        app, build = note('playback'), note('installation')
        hands = [note('hold-'+h)['Key'] for h in ('260', '340')]
        return (app['assembly'] == f"reviews/squirrel-bramble-{build['revision']}.html"
                and digest(REPO/'docs'/app['assembly']) == build['review_sha256']
                and app['entry'] == dict(model='bramble', position='Seated', at='3')
                and app['phone']['width'] <= 390 and app['passed'] == ['use', 'build', 'video', 'tour']
                and all(app['movies'][k]['codec_name'] == 'h264' for k in ('whole', 'remove', 'assembly'))
                and all(app['feedback'][k]['notes'] == 2 for k in ('use', 'seat', 'build'))
                and all(r['poses'] >= 57 and r['native']['poses'] == 2*r['poses'] and r['slip'] < .025
                        and max(r['maxGap'], r['support']['maxGap']) <= .26
                        and r['support']['maxSlip'] <= r['support']['travelError'] <= .001
                        and r['native']['bodyGap'] > 0
                        and not any(side['flagged'] for side in r['native']['coordination'].values())
                        for r in hands)), ()

    def relief():
        data = note('relief', FLEX)
        return (len(data['grooves']) == 9 and all(
            min(c['to_key_mm'], c['extra_guard_mm'], c['edge_mm']) > 0 and .4 <= c['first_coverage_mm'] < 1.
            for c in data['grooves']) and data['webs']['ledge']['section_mm2'] >= 5.6
            and data['webs']['shank']['section_mm2'] >= 22
            and data['interface_samples'] > 0 and max(data['nearest_interface_edge_mm']) < .2), ()

    def beds():
        parts = note('beds')
        body, tail, old = parts['body'], parts['tail'], note('beds', FLEX)['tail']
        repeat = note('repeat')
        setup = body['settings']
        report = body['orca']
        shape = report['cad']
        match = (tail['delivered_step_sha256'] == old['step_sha256'] and tail['stl_sha256'] == old['stl_sha256']
                 and tail['critical_regions_only'] and setup == tail['settings'] == old['settings']
                 and tail['orca']['plate_estimates'] == old['orca']['plate_estimates']
                 and tail['support_bounds_mm'] == old['support_bounds_mm']
                 and tail['orca']['temperatures']['q2c_starts'][0]['verified'] and tail['orca']['notice_count'] == 0
                 and all(v == old['build'][k][name] for k, row in tail['feed'].items() for name, v in row.items()))
        case = dict(file='body.step', solids=body['solids'], nozzle_mm=float(setup['nozzle_diameter'][0]),
                    layer_mm=float(setup['layer_height']), trees=setup['enable_support']=='1')
        yes = (shape['source_sha256'] == digest(ROOT/'body.py')
               and repeat['stl_sha256'] == body['stl_sha256'] and repeat['paths'] > 0
               and repeat['original_gcode_sha256'] == report['primary_gcode_sha256']['plate_1.gcode']
               and repeat['same_placements_and_feeds'] and repeat['fresh']
               and shape['step_sha256'] == body['step_sha256'] == digest(ROOT/'body.step')
               and shape['stl_sha256'] == body['stl_sha256'] and not body['enclosed_voids']
               and body['max_coordinate_error_mm'] <= .06 and body['max_relative_volume_error'] <= .0035
               and body['adaptive']['volume_difference_fraction'] < .001 and body['part_g'] > 0
               and max(body['adaptive']['size_mm']) < 256 and body['body']['least_build_margin_mm'] > 0
               and report['placement'] == 'center' and report['temperatures']['q2c_starts'][0]['verified']
               and report['support_probe']['generated'] and report['notice_count'] == 0
               and bool(report['primary_gcode_sha256']) and setup['support_type'] == 'tree(auto)'
               and body['support_lines_in_socket_box'] == 0 and body['support_bounds_mm']['Support interface'][1][0] < 14)
        return match, (dict(fixture=case, status=status(yes), step_sha256=body['step_sha256'],
                            part_g=body['part_g'], support_review=report['review_required'],
                            identical_paths_and_feeds=repeat['same_placements_and_feeds'],
                            first_job=repeat['original_only'], repeat_job=repeat['fresh_only']), bed_case('tail', old))

    def stock():
        sections, ears = note('sections'), note('ears')
        boxes = sections['stock']
        return (ears['step_sha256'] == digest(ROOT/'body.step')
                and all(len(ears[side]) == 9 and min(r['thickness_mm'] for r in ears[side]) > 1.5
                        for side in ('near', 'far'))
                and all(boxes[k]['missing_mm3'] == 0 for k in ('floor', 'left', 'right'))
                and boxes['floor']['size_mm'][2] >= 2.4 and min(boxes[k]['size_mm'][1] for k in ('left', 'right')) >= 3
                and sections['muzzle']['bands'] > 0 and sections['chin']['auxiliary'] > 0
                and sections['pins']['auxiliary'] == sections['stops']['auxiliary'] == 0), ()

    def coverage():
        measured, sections = note('support'), note('sections')
        original, closer = measured['original'], measured['closer']
        if (original['gcode_sha256'] != note('repeat')['original_gcode_sha256']
                or original['support_lines_in_socket_box']
                or original['spacing_mm'] != .5 or closer['spacing_mm'] != .25
                or original['gcode_sha256'] == closer['gcode_sha256']
                or original['angle_deg'] != 30 or closer['angle_deg'] != 45
                or original['including_interface'] != sections['including_interface']
                or original['including_tree_base'] != sections['including_tree_base']):
            return False, ()
        # A separate diagnostic slice cannot clear a flag on the primary job.
        # Project each flagged sample onto the nearest lower bead. A 0.08 mm
        # spacing can overstate the gap on equal-width lines by up to 0.04 mm.
        for key, point in [('including_tree_base', 'full_point'), ('nose_with_base', 'nose_point')]:
            if original[key]['max_flag_mm'] > .04 or (
                    original[point] is not None and original[point]['edge_gap_mm'] > .04):
                return Status.INCONCLUSIVE, ()
        return True, ()

    def settled():
        bands = note('checkpaths')
        trials = bands['settling']
        if len(trials) != 7 or [t['sections'] for t in trials] != [57]+[171]*6:
            return Status.INCONCLUSIVE, ()
        for t in trials:
            for case in ('upright_stress', 'all_stops', '1076', '1078', 'as_printed'):
                r = t['cases'][case]
                if r['status'] != 'possible' or r.get('without_front') != 'impossible':
                    return Status.INCONCLUSIVE, ()
        return (Status.PASS if bands['seats'][0]['zero_friction'] == 'possible'
                else Status.INCONCLUSIVE), ()

    def passage():
        rings, bands = note('beds')['tail']['radial_gaps_mm'], note('checkpaths')
        seat = bands['seats']
        return (len(rings) == 3 and min(r[t][0] for r in rings for t in ('same', 'adjoining')) > .2
                and bands['section_count'] == 57 and len(bands['cases']) == 3 and all(
                    b['least_draw_gap_mm'] > .14 and max(b['pull_first_mm'], b['rear_1_deg_mm']) < -.05
                    and min(b['turn_gap_mm'][str(i)] for i in range(3, 22)) > 0 for b in bands['cases'])
                and len(bands['settling']) == 7
                and [t['sections'] for t in bands['settling']] == [57]+[171]*6
                and all(abs(t['least_gap_mm']) < 1e-6 for t in bands['settling'])
                and len(seat) == 9 and max(abs(r['angle_deg']) for r in seat) <= 5.5
                and all(abs(r['net_gap_mm']) < 1e-6 for r in seat)
                and seat[0]['friction_case'] == 'possible' and seat[0]['assumed_friction'] == .03), ()

    return replace(plan, checks=(
        check('bramble', 'form', 'form.md', 'Cage, curved STEP, matching scale and profile comparison', form),
        check('bramble', 'stance', 'load.json', 'Whole working range with nominal and extra tail weight', stance),
        check('motion', 'film', 'playback.json', 'All 17 film frames and measured bends', film),
        check('motion', 'captive', 'envelope.json', 'Three bearings, travel limits, pull and clearance controls', captive),
        check('capture', 'load', 'load.json', 'Shared tail on the reopened body, rigid gravity balance without friction', load),
        check('capture', 'escape', 'root.json', 'Blocked pitch, pull and lift with reduced journal control', escape),
        check('capture', 'shared', 'stem.json', 'Same shorter Flex stem, unchanged socket, fitted and tilted', shared),
        check('capture', 'settled', 'checkpaths.json', 'Full brush on centred and off-centre sliced contacts', settled),
        check('release', 'path', 'installation.json', 'First assembly, slide and turn with the open brush', path),
        check('release', 'playback', 'playback.json', 'Desktop, mobile, exports and separate grip study', playback),
        check('bed', 'relief', 'relief.json', 'Original underside, guard material and bearing clearance', relief, FLEX),
        check('print', 'beds', 'beds.json', 'Two Q2C PETG jobs, tree placement and exact body feed replay', beds),
        check('print', 'stock', 'sections.json', 'Stock at both journals and floor, chin and slot sections', stock),
        check('print', 'muzzle', 'support.json', 'Check exterior wall coverage under the muzzle and chest.', coverage),
        check('print', 'passage', 'checkpaths.json', 'Nominal bands and nine seat solutions. Assumed friction 0.03', passage)))


if __name__ == '__main__':
    raise SystemExit(cli(make_plan, VARIANTS))
