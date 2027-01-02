"""Exploration can change a design, never an acceptance decision."""
from dataclasses import replace
import json
from pathlib import Path
import shlex
import subprocess
import sys

import pytest

from execution.experiment import Control, Experiment, Limit, Span
from execution.identity import digest, fingerprint
from product_verification import CalculationInconclusive, Status

ROOT = Path(__file__).resolve().parents[1]


def example():
    reader = (ROOT/'execution/README.md').read_text().split('## Try to disprove a design')[1]
    return reader.split('```python')[1].split('```')[0]


def fixture():
    return Experiment(
        question='Can the runner clear the crown?', mode='calculation', action='Traverse the track',
        assumptions='Rigid runner, parabolic track. Dimensions in mm.',
        design={'raise_mm': (0, 1, 2)}, vary={'x': Span(-1, 1), 'loaded': (False, True)},
        nominal={'x': -1, 'loaded': False},
        limits={'gap': Limit('mm', minimum=.4, parts=('track', 'runner')),
                'height': Limit('mm', maximum=1.5)},
        measure=lambda d, x, loaded: {'gap': x*x + d['raise_mm'] + (0 if loaded else .5),
                                      'height': d['raise_mm']},
        objective='gap', confirm=({'x': .03, 'loaded': True},))


def test_interior_interaction_local_boundary_matched_design_and_held_out_check():
    calls, measurements = [], []
    spec = fixture()

    def build(**d):
        calls.append(d)
        return d

    def read(d, **at):
        measurements.append((d, at))
        return spec.measure(d, **at)

    control = Control('Bare runner at crown', Status.FAIL, {'raise_mm': 0}, {'x': 0, 'loaded': True})
    study = replace(spec, build=build, measure=read, controls=(control,)).run()
    assert len(calls) == 3 and len(measurements) == 3*(study['conditions'] + 1)
    assert study['choice'] == {'raise_mm': 1}  # taller still would break the height limit
    assert study['nominal_sample']['status'] == 'PASS'
    failed = study['counterexample']
    assert failed['at'] == {'x': -.5, 'loaded': True}
    assert study['neighbour']['at']['x'] == -.75 and study['changed'] == ['x']
    assert study['margin_per_input']['gap'] == pytest.approx(-1.25)
    assert study['same_conditions']['at'] == failed['at']
    assert study['same_conditions']['design'] == study['choice']
    assert {r['at']['x'] for r in study['samples'] if r['at']['loaded']} >= {-.75, .75, .5, -.5}
    assert [r['status'] for r in study['confirmation']] == ['FAIL', 'PASS', 'FAIL']
    assert study['try_next'] == {'x': -.625, 'loaded': True}


def test_dependency_cannot_hide_a_bad_case_or_recycle_confirmation():
    spec = fixture()
    reduced = replace(spec, feasible=lambda raise_mm, x, loaded: x != 1)
    assert reduced.run()['choice'] == {'raise_mm': 1}
    biased = replace(spec, feasible=lambda raise_mm, x, loaded: not (loaded and raise_mm == 1 and x == 0))
    assert biased.run()['choice'] is None
    assert replace(spec, feasible=lambda **kw: False).run()['conditions'] == 0
    assert replace(spec, feasible=lambda **kw: kw['x'] != .03).run()['choice'] is None
    assert replace(spec, confirm=()).run()['choice'] is None
    with pytest.raises(ValueError, match='untested'):
        replace(spec, confirm=(spec.nominal,)).run()
    with pytest.raises(ValueError, match='confirmation'):
        replace(spec, confirm=({'x': -.5, 'loaded': True},)).run()
    with pytest.raises(ValueError, match='untested'):
        replace(spec, controls=(Control('Known', Status.FAIL, {'raise_mm': 0}, spec.confirm[0]),)).run()
    seeded = replace(spec, extra=4, seed=42)
    assert seeded.run() == seeded.run()
    assert seeded.run()['samples'] != replace(seeded, seed=45).run()['samples']


def test_missing_bad_calibration_and_invalid_solve_are_not_design_failures():
    spec = fixture()
    disputed = Control('Observed working', Status.PASS, {'raise_mm': 0}, {'x': 0, 'loaded': True})
    for controls in ((), (disputed,)):
        result = replace(spec, mode='simulation', controls=controls).run()
        assert result['choice'] is None and result['calibration'] == 'inconclusive'
        assert {a['status'] for a in result['alternatives']} == {'INCONCLUSIVE'}
    known = replace(disputed, at=spec.nominal)
    assert replace(spec, mode='simulation', controls=(known,)).run()['choice'] == {'raise_mm': 1}

    def invalid(*args, **kw):
        raise CalculationInconclusive('Outside contact law')

    for method, status in [(lambda d, **kw: {'height': 0}, 'UNKNOWN'), (invalid, 'INCONCLUSIVE')]:
        result = replace(spec, measure=method).run()
        assert result['choice'] is None
        assert {a['status'] for a in result['alternatives']} == {status}
    for bad in (True, 'PASS', float('nan'), float('inf')):
        with pytest.raises(ValueError, match='finite'):
            replace(spec, measure=lambda d, **kw: {'height': bad}).run()


def test_control_between_samples_is_compared_and_must_fail_for_the_right_reason():
    def measure(d, x):
        return {'gap': (x-.25)**2 + .05*d['lift'], 'height': d['lift']}

    working = Control('Runs free', Status.PASS, {'lift': 0}, {'x': 0})
    broken = Control('Catches', Status.FAIL, {'lift': 0}, {'x': .25}, criterion='gap')
    spec = replace(fixture(), mode='simulation', measure=measure, design={'lift': (0, 1)},
                   limits={'gap': Limit('mm', minimum=.04), 'height': Limit('mm', maximum=1)},
                   vary={'x': Span(0, 1)}, nominal={'x': 0}, confirm=({'x': .9},),
                   objective='height', controls=(working, broken))
    result = spec.run()
    assert result['choice'] == {'lift': 1}
    assert [r['status'] for r in result['samples'] if r['at'] == broken.at] == ['FAIL', 'PASS']
    for wrong in ({'height': 2}, {'height': 2, 'gap': 1}):
        invalid = replace(spec, measure=lambda d, x: wrong if x == .25 and not d['lift'] else measure(d, x))
        refused = invalid.run()
        assert refused['calibration'] == 'inconclusive' and refused['choice'] is None
    separate = replace(spec, controls=(working, replace(broken, at={'x': -.1}, expected=Status.PASS,
                                                       criterion=None))).run()
    assert all(r['at']['x'] >= 0 for r in separate['samples'])


def test_instrument_types_cannot_wrap_to_a_passing_margin():
    import numpy as np

    for value in (np.uint8(0), np.int8(-127)):
        study = replace(fixture(), measure=lambda d, **at: {'gap': value},
                        limits={'gap': Limit('items', minimum=4)}).run()
        assert study['choice'] is None and study['counterexample']['margins']['gap'] == int(value)-4
    with pytest.raises(ValueError, match='finite'):
        Limit('N', maximum=1e308).margin(-1e308)


def test_discrete_conditions_can_be_reserved():
    reserved = {'x': 1, 'loaded': True}
    spec = replace(fixture(), vary={'x': (-1, 0, 1), 'loaded': (False, True)}, confirm=(reserved,))
    result = spec.run()
    assert all(r['at'] != reserved for r in result['samples'])
    assert result['conditions'] == 5 and result['choice'] == {'raise_mm': 1}
    assert [r['at'] for r in result['confirmation']] == [reserved]*3


def test_unsampled_between_agreeing_outcomes_and_failed_confirmation():
    def trough(design, x):
        return {'gap': (x + .5)**2}

    spec = replace(fixture(), design={}, vary={'x': Span(-1, 1)}, nominal={'x': -1},
                   measure=trough, limits={'gap': Limit('mm', minimum=.1)}, confirm=({'x': .1},))
    result = spec.run()
    assert result['alternatives'][0]['status'] == 'PASS'
    assert result['try_next'] == {'x': -.5}
    assert spec.run(probe=result['try_next'])['counterexample']['status'] == 'FAIL'
    pin = Control('Reproduced intermediate miss', Status.FAIL, {}, result['try_next'])
    assert replace(spec, controls=(pin,)).run()['choice'] is None
    result = replace(spec, confirm=(result['try_next'],)).run()
    assert result['choice'] is None and result['confirmation'][0]['status'] == 'FAIL'
    with pytest.raises(ValueError):
        spec.run(probe={'x': True})


def test_recorded_measurements_need_the_actual_observation():
    measured = {0: .6, 1: .8, 2: .4}
    study = replace(fixture(), mode='measurement', design={}, vary={'x': Span(0, 2)},
                    nominal={'x': 0}, confirm=({'x': .7},), limits={'gap': Limit('mm', minimum=.4)},
                    measure=lambda _, x: {'gap': measured.get(x)})
    missing = study.run()
    assert missing['choice'] is None and missing['confirmation'][0]['status'] == 'UNKNOWN'
    measured[.7] = .3
    assert study.run()['confirmation'][0]['status'] == 'FAIL'
    measured[.7] = .5
    assert study.run()['confirmation'][0]['status'] == 'PASS'


def test_neutral_board_drops_annotations_and_uses_the_same_scale(monkeypatch):
    import cadquery as cq
    from cad_inspection import Arrow, Camera, Inspection, View, review
    from cad_inspection.first_look import board
    from cad_inspection.render import prepare
    from cad_inspection.shading import panel_scales

    shape = cq.Workplane().box(3, 4, 5)
    arrow = Arrow((0, 0, 0), (1, 0, 0), 'Try here')
    item = Inspection(shape, View(Camera.named('top'), annotations=(arrow,)), 'A cue', 'The answer')
    captured = []

    def shade(meshes, views):
        captured.extend(views)
        return b'png', None

    monkeypatch.setattr(review, '_shading', shade)
    result = board(shape, [], [{'name': 'reply'}], {'reply': (item, prepare(item), None)})
    assert result == b'png'
    assert captured[0]['title'] == '01' and 'arrows' not in captured[0] and 'hits' not in captured[0]
    assert captured[0]['neutral']
    scales = panel_scales([captured[0], dict(captured[0], frame=True)],
                          [(None, (80, 60, 10)), (None, (10, 10, 10))], 600, 400)
    assert scales[0] == scales[1]


def test_neutral_assembly_samples_the_path_without_selecting_the_failure(monkeypatch):
    import cadquery as cq
    from assembly_geometry import Configuration, Join, Move, PairRequirement
    from cad_inspection import AssemblyStep, Camera, View, assembly_inspections, review
    from cad_inspection.first_look import board
    from cad_inspection.render import prepare

    shape = cq.Workplane().box(1, 1, 1)
    kit = cq.Assembly(name='kit').add(shape, name='peg').add(shape.translate((-3, 0, 0)), name='ear')
    step = AssemblyStep(Join('peg', 'ear', [Move((12, 0, 0), 8)]),
                        View(Camera.named('top')), 'The answer', 'Move the peg')
    check = assembly_inspections(Configuration.explicit(kit, name='ready'), {'fit': step},
                                 title='Example', assumptions='Rigid',
                                 requirement=PairRequirement('No overlap', max_overlap_mm3=0))['fit']()
    poses = check.answer.poses
    assert check.answer.status == 'failed' and poses[len(poses)//2].status == 'passed'
    captured = []
    monkeypatch.setattr(review, '_shading', lambda _, panels: (captured.extend(panels) or b'png', None))
    board(kit, [], [{'name': 'fit'}], {'fit': (check.inspection, prepare(check.inspection), check)})
    assert len(captured) == 3 and all('hits' not in p for p in captured)
    moved, = [p for p in captured[1]['parts'] if 'placement' in p]
    assert moved['placement'] == poses[len(poses)//2].delta


def run(*args, expected=0):
    proc = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    assert proc.returncode == expected, proc.stderr + proc.stdout
    return json.loads(proc.stdout)


def evaluate(path, *args, **kwargs):
    return run('evaluate_model.py', path, '--summary', *args, **kwargs)


def test_ordinary_entry_point_countercheck_renaming_and_history(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'data'))
    source = tmp_path/'sweep.py'
    source.write_text(example())
    report = tmp_path/'answer.json'
    summary = evaluate(source, '--report', report)
    assert 'geometry' not in summary and 'acceptance' not in summary
    assert summary['experiment']['choice'] == {'preload': 1.5}
    assert 'samples' not in summary['experiment'] and json.loads(report.read_text())['experiment']['samples']
    for command in ('reproduce', 'countercheck'):
        check = run(*shlex.split(summary['decision'][command]))
        assert check['experiment']['choice'] is None
        assert len(check['experiment']['samples']) == 3
        assert check['decision']['state'] == 'open'
        assert '--probe' not in check['decision']['command']
        if command == 'reproduce':
            assert 'Control' in check['decision']['next']
    history = run('-m', 'execution.history', '--model', source)
    assert [r['source_sha256'] for r in history] == [digest(source)]*3
    first, replay, last = (r['exploration'] for r in history)
    assert first['counterexample_sha256'] == replay['probe_sha256']
    assert last['probe_sha256'] == first['try_next_sha256'] == fingerprint(check['experiment']['probe'])
    assert 'probe' not in last and 'observations' not in last and 'choice' not in first

    renamed = source.rename(tmp_path/'final.py')
    renamed.write_text("import json\nexperiment = json.load(open('answer.json'))\n")
    forged = evaluate(renamed, expected=1)
    assert not forged['ok'] and 'saved report' in forged['errors'][0]['message']
    source_code = example().replace('return {', '1/0\n    return {')
    renamed.write_text(source_code)
    failure = evaluate(renamed, expected=1)
    assert failure['errors'][0]['stage'] == 'experiment' and 'experiment' not in failure
    renamed.write_text(source_code.replace('1/0', 'return {}'))
    missing = evaluate(renamed)
    assert missing['ok'] and missing['experiment']['choice'] is None


def test_history_does_not_save_free_text_and_incomplete_rows_are_not_reused(tmp_path, monkeypatch):
    from evaluate_model import _experiment_summary, _measure, _record_experiment

    def observe(d, x):
        if x == 'confidential setting':
            raise CalculationInconclusive('confidential reason')
        return {'height': 5}

    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path))
    spec = replace(fixture(), vary={'x': ('confidential setting', 'other')}, nominal=None,
                   measure=observe, confirm=())
    report = dict(ok=True, file_path='rough.py', source_sha256='example', timings_seconds={},
                  reuse={'identity': 'current'},
                  decision={'run_id': 'example', 'state': 'open'})
    cache = {}
    for x in spec.vary['x']:
        _measure(spec, report, pytest.fail, {'x': x}, cache)
        assert not cache
        _record_experiment(report)
        assert 'confidential' not in (tmp_path/'runs/example.json').read_text()
    assert _experiment_summary(spec.run())['first_incomplete']['reason'] == 'confidential reason'


def test_no_form_for_a_spacer_and_no_promotion_from_an_image(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'data'))
    path = tmp_path/'rough.py'
    plain = "import cadquery as cq\nresult = cq.Workplane().circle(8).circle(3.1).extrude(5)\n"
    path.write_text(plain)
    assert 'decision' not in evaluate(path)
    path.write_text(plain + 'result = [result, result.translate((20,0,0))]\n')
    assert '--first-look' in evaluate(path)['decision']['command']
    path.write_text(plain + """from cad_inspection import Camera, Inspection, PoseSeries, View
def at(x):
    return Inspection(result.translate((x,0,0)), View(Camera.named('top')), 'The secret answer')
inspections = {'travel': PoseSeries(at, 'x', 'mm', (0., 1.))}
""")
    normal = evaluate(path)
    assert normal['decision']['state'] == 'open'
    assert '--first-look' in normal['decision']['command']
    board = run(*shlex.split(normal['decision']['command']))
    assert 'inspections' not in board and 'review' not in board and 'secret' not in json.dumps(board)
    image = Path(board['review_image']['path'])
    assert image.name == '01.png' and digest(image) == board['review_image']['sha256']
    assert board['decision']['opened'] == 'unknown'
    assert not list(tmp_path.rglob('*.html'))
    path.write_text(path.read_text() + "inspections['broken'] = lambda: 1/0\n")
    failed = evaluate(path, '--first-look', '--compare', 'all', expected=1)
    assert failed['errors'] and 'inspections' not in failed and 'secret' not in json.dumps(failed)
    recipe = example()
    path.write_text(path.read_text() + recipe.replace("mode='calculation'", "mode='calculation', view='travel'"))
    assert evaluate(path)['experiment']['choice'] is None
    revealed = evaluate(path, '--compare', 'travel')
    assert revealed['review']['ok'] and revealed['experiment']['choice'] is None
    assert revealed['decision']['state'] == 'open'


def test_same_worker_reuses_only_current_complete_measurements(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'data'))
    path = tmp_path/'read.py'
    data = tmp_path/'preload.txt'
    data.write_text('0')
    path.write_text(example().replace(".4*travel", ".4*travel + float(open('preload.txt').read())"))
    args = ('--reuse', '--dependency', str(data))
    first = evaluate(path, *args)
    repeat = evaluate(path, *args)
    assert not first['reuse']['experiment'] and repeat['reuse']['experiment']
    assert repeat['experiment'] == first['experiment']
    data.write_text('12')
    changed = evaluate(path, *args)
    assert changed['reuse']['identity'] != first['reuse']['identity']
    assert not changed['reuse']['experiment'] and changed['experiment']['choice'] is None
    with pytest.raises(SystemExit):
        from evaluate_model import main
        main([str(path), '--probe', 'null'])


def test_changed_picture_invalidates_report_without_overwriting_evidence(tmp_path, capsys):
    from argparse import Namespace
    from evaluate_model import emit_report

    png, report = tmp_path/'01.png', tmp_path/'old.json'
    report.write_text('earlier evidence')
    png.write_bytes(b'original')
    trial = dict(ok=True, errors=[], decision={'state': 'candidate'}, experiment={'choice': {}},
                 review_image={'path': str(png), 'sha256': digest(png)})
    png.write_bytes(b'replaced')
    emit_report(trial, Namespace(report=report, summary=False))
    assert not json.loads(capsys.readouterr().out)['ok']
    assert trial['experiment']['choice'] is None and trial['decision']['state'] == 'open'
    assert report.read_text() == 'earlier evidence'
