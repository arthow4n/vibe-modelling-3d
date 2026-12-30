"""Portable display data must follow the actual CAD checks and leave exports alone."""
from base64 import b64decode
import gzip
import json
from pathlib import Path
import subprocess
import sys

import cadquery as cq
import numpy as np
from PIL import Image
import pytest

from assembly_geometry import Configuration, PairRequirement
from cad_inspection import Camera, PoseSeries, Section, View, motion_inspection
from cad_inspection import review
from cad_inspection.render import prepare
from evaluate_model import REPO_ROOT, _inspection_summary


def payload(document):
    encoded = document.split(b'id="data">', 1)[1].split(b'</script>', 1)[0]
    return json.loads(encoded)


def points(data, part):
    record = data['meshes'][part['mesh']]
    raw = gzip.decompress(b64decode(record['data']))
    xyz = np.frombuffer(raw, '<f4', count=record['vertices']*3).reshape(-1, 3)
    ids = np.frombuffer(raw, '<u4', offset=xyz.nbytes)
    assert ids.size % 3 == 0 and ids.max() < len(xyz)
    if 'placement' in part:
        p = np.asarray(part['placement'])
        return xyz @ p[:, :3].T + p[:, 3]
    return xyz


def test_legacy_named_scene_escaping_and_egl_failure(monkeypatch):
    box = cq.Workplane().box(1, 2, 3)
    name = '</script><img src="bad">'
    monkeypatch.setattr(review.subprocess, 'run', lambda *a, **k: subprocess.CompletedProcess(
        a, -1, stdout=b'', stderr=b'graphics unavailable'))
    html, image, report = review.build(Path('legacy.py'), box, [(box, name, '#12ab34')], [], {})
    assert image is None and 'graphics unavailable' in report['warning']
    assert name.encode() not in html and b'<script src=' not in html
    editor = html.split(b'id="sketch-editor">', 1)[1].split(b'</script>', 1)[0]
    assert b'function portableCapture(' in editor and b'function openSketch(' in editor
    assert b'\nimport ' not in editor and b'REVIEW_SKETCH' not in html
    assert b'function setMeasuring(' in html and b'REVIEW_SELECTION' not in html
    assert payload(html)['scenes'][0]['parts'] == [dict(name=name, mesh=0, color='#12ab34')]


def test_nested_assembly_world_coordinates(monkeypatch):
    monkeypatch.setattr(review, '_shading', lambda *_: (None, 'unavailable'))
    part = cq.Workplane().box(8, 6, 4)
    nested = cq.Assembly(name='kit').add(part, name='end', loc=cq.Location((5, 0, 0)), color=cq.Color('red'))
    assembly = cq.Assembly(name='root', loc=cq.Location((0, 10, 0))).add(nested, loc=cq.Location((1, 2, 0)))
    data = payload(review.build(Path('fixture.py'), assembly, [], [], {})[0])
    entry, = data['scenes'][0]['parts']
    assert entry['name'] == 'kit/end' and entry['color'] == '#ff0000'
    assert points(data, entry).min(0) == pytest.approx((2, 9, -2))


@pytest.mark.parametrize('moves_across', [False, True])
def test_actual_poses_and_cut_plane(moves_across, tmp_path, monkeypatch):
    monkeypatch.setattr(review, '_shading', lambda *_: (None, 'unavailable'))
    part = cq.Workplane().box(2, 2, 2)
    root = cq.Assembly(name='root', loc=cq.Location((0, 2, 0)))
    parent = cq.Assembly(part, name='lever', loc=cq.Location((3, -2, 0)))
    parent.add(part, loc=cq.Location((6, 0, 0)), name='child')
    root.add(parent)
    root.add(part, name='end', loc=cq.Location((0, 1, 0)))
    state = Configuration.explicit(root, name='fixture')
    calls = []

    def transform(turn):
        calls.append(turn)
        return cq.Location((0, 0, .5 if moves_across and turn else 0), (0, 0, 1), turn)

    checked = motion_inspection(
        state, 'lever', 'end', PairRequirement('Free rotation', max_overlap_mm3=0),
        samples=(0, 90), parameter='angle', units='deg', transform=transform,
        view=View(Camera((1, 2, 3)), section=Section((0, 0, 0), (0, 0, 2), 'cutaway')),
        select='first_unsuccessful', purpose='Turn the lever')
    drawing = tmp_path/'fixed.png'
    drawing.write_bytes(b'original')
    inspection = checked.inspection
    retained = {'lever': (inspection, prepare(inspection), checked)}
    html = review.build(Path('fixture.py'), root, [], [dict(name='lever', path=drawing)], retained)[0]
    data = payload(html)
    scene, = data['scenes']
    assert b64decode(scene['drawing']) == b'original'
    assert scene['purpose'] == 'Turn the lever'
    assert calls == [0, 90]
    ev = scene['evidence']
    assert ev['moving'] == 'lever' and ev['selected'] == 1
    assert [r['status'] for r in ev['results']] == ['passed', 'failed']
    pieces = {p['name']: points(data, p) for p in scene['parts']}
    assert pieces['lever/child'].mean(0) == pytest.approx((9, 0, 0))
    observed = np.array(ev['matrices']) @ [*pieces['lever'].mean(0), 1]
    assert np.allclose(observed, [(3, 0, 0), (0, 3, .5 if moves_across else 0)])
    if moves_across:
        assert scene['cut'] is None
    else:
        assert scene['plane'] == [0, 0, 1, 0]
        for p in scene['cut']:
            coords = points(data, p)
            assert coords.max(0)[2] == pytest.approx(0, abs=1e-6)
            assert coords.min(0) == pytest.approx(pieces[p['name']].min(0), abs=1e-6)

    compact = _inspection_summary(dict(ok=True, selected_sample=90, evidence=checked.answer.to_dict()))
    assert compact['ok'] and compact['check']['status'] == 'failed'
    assert compact['check']['first_nonpassing'] == dict(sample=90, status='failed')
    assert compact['check']['requirement']['max_overlap_mm3'] == 0


def call(source, *options):
    return subprocess.run([sys.executable, str(REPO_ROOT/'evaluate_model.py'), str(source),
                           '--review', '--summary', *options], text=True, capture_output=True)


def test_assembly_review_publication_and_source_change(tmp_path, monkeypatch):
    """Same endpoints, different paths. Check the actual evaluator, pictures and links."""
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'execution'))
    source = tmp_path/'latch.py'
    source.write_text((REPO_ROOT/'examples/quarter_turn.py').read_text())

    def evaluate(*options):
        run = call(source, '--reuse', *options)
        assert run.returncode == 0, run.stderr+run.stdout
        summary = json.loads(run.stdout)
        assert summary['ok']
        return summary, payload(Path(summary['review']['path']).read_bytes())

    plain, _ = evaluate()
    assert 'quarter_turn.py' in plain['assembly']['note']
    assert 'walkthrough' not in plain['review']
    receipt = tmp_path/'answer.json'
    summary, data = evaluate('--compare', 'all', '--report', str(receipt))
    assert summary['assembly']['steps'] == {'key': 'passed'}
    assert summary['assembly']['trials'] == {'key-trial': 'failed'}
    assert summary['review']['scenes'] == ['key', 'key-trial']
    assert summary['review']['walkthrough'] == dict(link='#play=all', steps=['key'])
    assert data['walkthroughs'] == [['key']]
    full_html = Path(summary['review']['path']).read_bytes()
    player = (b'function assembleTimeline(', b'function assemblyMP4(', b'function videoControls(',
              b'worker-src blob:', b'media-src blob:')
    assert all(feature in full_html for feature in player)
    assert 'poses' not in summary['inspections'][1]['check']
    link = summary['inspections'][1]['check']['maximum_sampled_overlap']['link']
    good, bad = [s['assembly'] for s in data['scenes']]
    assert 'crossbar' in good['overview']
    assert good['fade'] == 'fixed' and len(good['cues']) == len(good['moves']) == 2
    assert good['finish_axes'][2][2] < 0 and 'underneath' in good['finish_note']
    assert bad['poses'][0]['status'] == bad['poses'][-1]['status'] == 'passed'
    assert bad['trial_of'] == 'key' and bad['moving'] == ['key'] and bad['fixed'] == ['plate']
    peak = bad['maximum_sampled_overlap']
    assert link == f"#view=key-trial&sample={peak['sample']}"
    assert peak['overlap_mm3'] == pytest.approx(132)
    hits = bad['poses'][peak['sample']]['hits']
    assert len(hits) == 2  # both sides of the slot, at the actual obstructed pose
    bounds = np.vstack([points(data, hit) for hit in hits])
    assert np.abs(bounds[:, 1]).min() == pytest.approx(3.5)
    assert np.abs(bounds[:, 2]).max() <= 2
    assert len(good['frames']) > len(good['poses'])
    assert good['frames'][-1] == bad['frames'][-1]
    for guide, row in zip((good, bad), json.loads(receipt.read_text())['inspections'], strict=True):
        for shown, recorded in zip(guide['poses'], row['evidence']['poses'], strict=True):
            assert guide['frames'][shown['frame']] == recorded['delta']
            assert shown['pairs'][0]['overlap_mm3'] == recorded['pairs'][0]['overlap_mm3']
        if 'review_image' in summary:
            stills = [p for p in guide['poses'] if p.get('still')]
            assert len(stills) == 3 and stills[0]['frame'] == 0
            assert all(b64decode(p['still']).startswith(b'\x89PNG') for p in stills)
    partial, trial = evaluate('--compare', 'key-trial')
    assert 'walkthroughs' not in trial and 'walkthrough' not in partial['review']
    trial_html = Path(partial['review']['path']).read_bytes()
    assert all(feature not in trial_html for feature in player)
    assert partial['assembly']['steps'] == {'key': 'not_evaluated'}
    assert partial['inspections'][0]['evidence_reused']
    source.write_text(source.read_text().replace('box(20, 7, 10)', 'box(20, 4, 10)'))
    changed, _ = evaluate('--compare', 'key')
    assert not changed['inspections'][0]['evidence_reused']
    assert changed['assembly']['steps'] == {'key': 'failed'}
    assert changed['review']['revision'] != summary['review']['revision']
    assert changed['review']['walkthrough']['steps'] == ['key']  # A failed path is still worth watching.


def test_walkthrough_rejects_mixed_parts_and_missing_joins():
    def step(name, meshes, trial_of=None):
        return dict(name=name, parts=[dict(name=k, mesh=v) for k, v in meshes.items()],
                    assembly=dict(steps=['sleeve', 'seat'], trial_of=trial_of))
    a = step('sleeve', {'stem': 0, 'sleeve': 1})
    b = step('seat', {'stem': 0, 'sleeve': 1, 'frame': 2})
    other = step('seat-trial', {'stem': 0, 'sleeve': 3, 'frame': 2}, 'seat')
    assert review._walkthroughs([a, other]) == []
    assert review._walkthroughs([b, other, a]) == [['sleeve', 'seat']]
    assert review._walkthroughs([step('sleeve', {'stem': 0, 'sleeve': 3}), b]) == []
    assert review._walkthroughs([step('sleeve', {'collar': 1}), b]) == []


def test_forming_after_insertion_requires_an_unchanged_receiver_and_a_clear_result(monkeypatch):
    from assembly_geometry import Join, Move
    from cad_inspection import AssemblyStep, assembly_inspections
    from evaluate_model import _assembly_coverage
    monkeypatch.setattr(review, '_shading', lambda *_: (None, 'unavailable'))

    def kit(width, receiver=3):
        body = cq.Assembly(name='kit')
        body.add(cq.Workplane().box(width, 1, 1), name='pin')
        body.add(cq.Workplane().box(1, 1, 1).translate((receiver, 0, 0)), name='ear')
        body.add(cq.Workplane().box(1, 1, 1).translate((-5, 0, 0)), name='frame')
        return Configuration.explicit(body, name='stock')

    def steps(before, after):
        view = View(Camera.named('top'))
        move = Move((0, -4, 0), 2)
        plan = dict(pin=AssemblyStep(Join('pin', 'ear', [move]), view, 'Slide', 'Insert',
                                     as_inserted=before, forming='Form a second head.'),
                    seat=AssemblyStep(Join('ear', 'frame', [move]), view, 'Fit', 'Fit to frame'))
        return assembly_inspections(after, plan, title='Kit', assumptions='Heat untested.',
                                    requirement=PairRequirement('Running fit', min_gap_mm=1))

    with pytest.raises(ValueError, match='receiving parts'):
        steps(kit(1, receiver=4), kit(2))['pin']()
    with pytest.raises(ValueError, match='Form one loose part'):
        steps(None, kit(2))
    for width, status in [(2, 'passed'), (4, 'failed')]:
        ready = kit(width)
        checks = {k: recipe() for k, recipe in steps(kit(1), ready).items()}
        retained = {k: (s.inspection, prepare(s.inspection), s) for k, s in checks.items()}
        rows = [dict(name=k, guide=s.guide, evidence=s.answer.to_dict(), instruction=s.caption)
                for k, s in checks.items()]
        assert _assembly_coverage(rows)['steps']['pin'] == status
        assert _inspection_summary(rows[0])['formed_fit'][0]['status'] == status
        html, _, _ = review.build(Path('fixture.py'), ready.assembly(), [], rows, retained)
        data = payload(html)
        entry, result = data['scenes']
        assert entry['assembly']['status'] == 'passed'
        assert entry['assembly']['formed_mesh'] == next(p['mesh'] for p in result['parts'] if p['name'] == 'pin')
        assert entry['assembly']['formed_mesh'] != next(p['mesh'] for p in entry['parts'] if p['name'] == 'pin')
        assert ('walkthroughs' in data) == (status == 'passed')


def test_assembly_steps_are_lazy_complete_and_keep_world_placements(monkeypatch):
    from cad_inspection import AssemblyStep, assembly_inspections
    from assembly_geometry import Join, Move
    monkeypatch.setattr(review, '_shading', lambda *_: (None, 'unavailable'))
    part = cq.Workplane().box(1, 1, 1)
    kit = cq.Assembly(name='kit', loc=cq.Location((12, 0, 0)))
    for i, name in enumerate(('post', 'washer', 'screw')):
        kit.add(part, loc=cq.Location((i*3, 0, 0)), name=name)
    config = Configuration.explicit(kit, name='ready')
    view = View(Camera.named('top'), colors=(('post', '#123456'),))
    def plan(v, *, assumptions='Clamped on the bench.', **options):
        move = Move((0, -6, 0), 2)
        steps = dict(join=AssemblyStep(Join('washer', 'screw', [move]), view, 'Slide', 'Start the washer'),
                     fit=AssemblyStep(Join('screw', 'post', [move]), v, 'Fit', 'Bring both over', **options))
        return assembly_inspections(config, steps, title='Kit', assumptions=assumptions,
                                    requirement=PairRequirement('Running fit', min_gap_mm=1))
    with pytest.raises(ValueError, match='complete'):
        plan(View(view.camera, components=('washer',)))
    with pytest.raises(ValueError, match='assumptions'):
        plan(view, assumptions='')
    with pytest.raises(ValueError, match='cue'):
        plan(view, cues=('One', 'Two'))
    with pytest.raises(ValueError, match='cue'):
        plan(view, cues=(' ',))
    with pytest.raises(ValueError, match='Fade'):
        plan(view, fade='everything')
    recipes = plan(view)
    assert callable(recipes['join'])
    step = recipes['fit']()
    item = step.inspection
    retained = {'fit': (item, prepare(item), step)}
    data = payload(review.build(Path('fixture.py'), kit, [], [dict(name='fit')], retained)[0])
    scene, = data['scenes']
    guide = scene['assembly']
    assert 'walkthroughs' not in data
    assert guide['fixed'] == ['post'] and guide['moving'] == ['screw', 'washer']
    assert guide['steps'] == ['join', 'fit'] and len(guide['poses'][0]['pairs']) == 2
    for i, name in enumerate(('post', 'washer', 'screw')):
        mesh = next(p for p in scene['parts'] if p['name'] == name)
        center = points(data, mesh).mean(0)
        assert center == pytest.approx((12+3*i, 0, 0))
        if i:
            assert np.asarray(guide['frames'][0]) @ [*center, 1] == pytest.approx((12+3*i, 6, 0))


@pytest.mark.parametrize('bad', [(1,), (1, 1), (2, 1), (0, float('nan')), (False, 1), '12'])
def test_pose_series_input_is_unambiguous(bad):
    with pytest.raises(ValueError):
        PoseSeries(lambda t: None, 'Opening', 'mm', bad)


@pytest.mark.parametrize('bad', [(1.5,), (1, 1), (2, 1), (False,), '12'])
def test_stills_must_be_an_ordered_subset(bad):
    with pytest.raises(ValueError, match='subset'):
        PoseSeries(lambda t: None, 'Time', 'ms', (0, 1, 2), stills=bad)


def test_pose_series_preserves_common_frame_and_input():
    from cad_inspection.shading import frames
    seq = PoseSeries(lambda t: None, 'Travel', 'mm', np.arange(2))
    assert json.loads(json.dumps(seq.samples)) == [0, 1]
    # Crop in the view plane, preserve the subject's depth for the camera.
    scenes = [dict(series=dict(name='push'), axes=np.eye(3), parts=[dict(mesh=0)],
                   frame=[(t, 0, 0), (t+1, 2, 3)]) for t in seq.samples]
    meshes = [(np.array([[-10, -20, -40], [10, 20, 40]]),)]
    for center, span in frames(scenes, meshes):
        assert center == pytest.approx((1, 1, 0))
        assert span == pytest.approx((2, 2, 80))


def test_review_enlarges_details_without_renormalizing_objects_or_actions():
    from cad_inspection.shading import frames, panel_scales
    wide, short = [dict(axes=np.eye(3), parts=[dict(mesh=i)]) for i in range(2)]
    meshes = [(np.array([[0, 0, 0], [d, 5, 1]]),) for d in (100, 25)]
    a = dict(short, series=dict(name='push'), frame=[(0, 0, 0), (10, 4, 1)])
    b = dict(a, frame=[(10, 0, 0), (20, 4, 1)])
    scenes = [wide, short, a, b]
    assert panel_scales(scenes, list(frames(scenes, meshes)), 648, 328) == [6, 6, 30, 30]
    b['frame'] = None
    assert panel_scales(scenes, list(frames(scenes, meshes)), 648, 328) == [6]*4


def test_board_preserves_a_tall_view_and_its_internal_section(tmp_path):
    from io import BytesIO
    from cad_inspection import Frame, Inspection, Region
    # 5.03 * (430 / 5.03) slightly exceeds 430 px. Rounding the crop up
    # by one would sample just the last scanline of the shaded image.
    body = cq.Workplane().box(2, 3, 1).cut(cq.Workplane().box(1, 1, .5))
    frame = Frame(Region.around((0, 0, 0), (4, 5.03, 1)))
    rows, retained = [], {}
    for name, section in [('outside', None), ('pocket', Section((0, 0, 0), (0, 0, 1), 'planar'))]:
        view = View(Camera.named('top'), frame=frame, section=section, colors=(('subject', '#173a31'),))
        item = Inspection(body, view, purpose='Find the enclosed pocket')
        retained[name] = (item, prepare(item), None)
        drawing = tmp_path/(name+'.png')
        drawing.write_bytes(b'original')
        rows.append(dict(name=name, path=drawing))
    _, image, details = review.build(Path('pocket.py'), body, [], rows, retained)
    if not image:
        assert 'Traceback' not in details['warning'], details['warning']
        pytest.skip(details['warning'])  # no EGL
    with Image.open(BytesIO(image)) as picture:
        # At mid-height the exterior is solid. Its section has four
        # edges on this line, including both edges of the hidden pocket.
        center = np.asarray(picture)[picture.height//2, :, 0] < 150
        face, section = np.split(center, 2)
        assert face[len(face)//2]
        assert not section[len(section)//2]
        assert np.count_nonzero(np.diff(section)) == 8


def test_pose_names_cannot_shadow_ordinary_inspections():
    from cad_inspection.evaluation import evaluate
    recipe = PoseSeries(lambda t: None, 'Travel', 'mm', (0, 1))
    with pytest.raises(ValueError, match='conflicts'):
        evaluate({'push': recipe, 'push-01': lambda: None}, None, {'inspect': ['push']},
                 {}, {}, {}, None, None)


def test_review_does_not_revisit_a_live_assembly_after_the_last_pose(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'execution'))
    source = tmp_path/'travel.py'
    source.write_text('''import cadquery as cq
from cad_inspection import Anchor, Arrow, Camera, Inspection, PoseSeries, View
result = cq.Workplane().box(6,4,2)
fixture = cq.Assembly(name="fixture").add(result, name="arm")
def at(x):
    fixture.objects["arm"].loc = cq.Location((x,0,0))
    view = View(Camera.named("front"), annotations=(Arrow(Anchor("arm", (0,0,0)), (0,0,4)),))
    return Inspection(fixture, view, purpose="Follow the arm")
inspections = {"arm": PoseSeries(at, "Shift", "mm", (-10,0,12))}
''')
    run = call(source, '--inspect', 'all')
    assert run.returncode == 0, run.stderr+run.stdout
    data = payload(Path(json.loads(run.stdout)['review']['path']).read_bytes())
    assert len(data['meshes']) == 1
    for x, scene in zip((-10, 0, 12), data['scenes'], strict=True):
        assert points(data, scene['parts'][0]).mean(0) == pytest.approx((x, 0, 0))
        assert scene['arrows'][0]['start'] == [x, 0, 0]


def test_pose_series_checks_actual_shapes_and_follows_drawing_anchors(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'execution'))
    source = tmp_path/'squeeze.py'
    source.write_text('''import cadquery as cq
from assembly_geometry import Configuration, PairRequirement
from cad_inspection import Anchor, Arrow, Camera, PoseSeries, View, pair_inspection
result = cq.Workplane().box(1,1,1)
def squeeze(t):
    # Both bodies move and one changes shape. Endpoints clear, middle overlaps.
    a = cq.Assembly(name="a").add(result, name="first", loc=cq.Location((t,0,0)))
    a.add(cq.Workplane().box(1+t,1,1), name="second", loc=cq.Location((4-t,0,0)))
    pose = Configuration.explicit(a, name="trial")
    arrow = Arrow(Anchor("first", (0,0,0)), (0,0,2), "Look here")
    return pair_inspection(pose, "first", "second", PairRequirement("No overlap", max_overlap_mm3=0),
        view=View(Camera.named("front"), annotations=(arrow,)), purpose=f"Check {t}")
def broken(t):
    if t == 2:
        raise RuntimeError("intermediate pose failed")
    return squeeze(t)
inspections = {"push": PoseSeries(squeeze, "Travel", "mm", (0,2,4), stills=(0,4)),
               "bad": PoseSeries(broken, "Travel", "mm", (0,2,4), stills=(0,4))}
''')
    run = call(source, '--inspect', 'push', '--reuse')
    assert run.returncode == 0, run.stderr+run.stdout
    r = json.loads(run.stdout)
    assert r['available_inspections'] == ['push', 'bad']
    assert [row['series']['value'] for row in r['inspections']] == [0, 2, 4]
    assert [row['check']['status'] for row in r['inspections']] == ['passed', 'failed', 'passed']
    assert r['inspections'][1]['purpose'].startswith('Check 2')
    path = Path(r['review']['path'])
    data = payload(path.read_bytes())
    scenes = data['scenes']
    assert [s['series']['name'] for s in scenes] == ['push']*3
    for t, s in zip((0, 2, 4), scenes):
        first, second = [points(data, p) for p in s['parts']]
        assert first.mean(0) == pytest.approx((t, 0, 0))
        assert second.mean(0) == pytest.approx((4-t, 0, 0))
        assert np.ptp(second, axis=0)[0] == pytest.approx(1+t)
        assert s['arrows'][0]['start'] == [t, 0, 0]
        assert s['evidence']['pair']['overlap_mm3'] == pytest.approx(1 if t==2 else 0)
    rerun = json.loads(call(source, '--inspect', 'push', '--reuse').stdout)
    assert all(row['reused'] for row in rerun['inspections'])
    # A problem between two chosen pictures must reach both the agent
    # and the owner, also when reusing an existing detailed inspection.
    quick = json.loads(call(source, '--compare', 'push', '--reuse').stdout)
    assert quick['review']['stills'] == ['push-01', 'push-03']
    assert [row['check']['status'] for row in quick['inspections']] == ['passed', 'failed', 'passed']
    assert all(row['recipe_reused'] and 'path' not in row for row in quick['inspections'])
    original = path.read_bytes()
    assert payload(original)['scenes'] == [dict(s, drawing=None) for s in scenes]
    failed = call(source, '--compare', 'bad', '--reuse')
    r = json.loads(failed.stdout)
    assert failed.returncode == 1 and 'review' not in r and path.read_bytes() == original
    assert r['inspections'][1]['series']['value'] == 2 and not r['inspections'][1]['ok']


def test_compare_handles_mixed_views_and_preserves_every_pose(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'execution'))
    source = tmp_path/'swing.py'
    source.write_text('''import cadquery as cq
from cad_inspection import Camera, Frame, Inspection, Label, PoseSeries, Region, Section, View
result = cq.Workplane().box(8,4,2)
def at(t):
    child = cq.Assembly(name="link").add(result, name="end", loc=cq.Location((5,0,0)))
    root = cq.Assembly(name="root").add(child, loc=cq.Location((3,1,2), (0,0,1), t))
    return Inspection(root, View(Camera.named('top')), purpose='Find the end')
def detail(**kw):
    return Inspection(result, View(Camera.named('top'), **kw), purpose='Look inside')
inspections = {
    'arm': PoseSeries(at, 'Swing', 'deg', (0,90,180), stills=(90,)),
    'cut': lambda: detail(section=Section((0,0,0),(0,0,1),'planar')),
    'label': lambda: detail(annotations=(Label((0,0,0),'Here'),)),
    'empty': lambda: detail(frame=Frame(Region.around((70,0,0),(2,2,2))))}
''')
    full = tmp_path/'full.json'
    run = subprocess.run([sys.executable, str(REPO_ROOT/'evaluate_model.py'), str(source),
                          '--compare', 'arm', '--compare', 'cut', '--compare', 'label',
                          '--reuse', '--summary', '--report', str(full)], text=True, capture_output=True)
    assert run.returncode == 0, run.stderr+run.stdout
    r = json.loads(run.stdout)
    assert [row['name'] for row in r['inspections']] == ['arm-02', 'cut', 'label']
    assert len(json.loads(full.read_text())['inspections']) == 5
    assert 'inspection_sheet' not in r and 'path' not in r['inspections'][0]
    data = payload(Path(r['review']['path']).read_bytes())
    assert [bool(s['drawing']) for s in data['scenes']] == [False]*3 + [True, True]
    for row in r['inspections'][1:]:
        assert Path(row['path']).is_file() and Path(row['svg_path']).is_file()
    if 'review_image' in r:
        assert b64decode(data['fallback']) == Path(r['review_image']['path']).read_bytes()
    entries = [s['parts'][0] for s in data['scenes'][:3]]
    assert len({p['mesh'] for p in entries}) == 1
    for p, position in zip(entries, [(8,1,2),(3,6,2),(-2,1,2)], strict=True):
        assert p['name'] == 'link/end'
        assert points(data, p).mean(0) == pytest.approx(position)
    detailed = json.loads(call(source, '--inspect', 'arm', '--reuse').stdout)
    assert detailed['inspection_sheet']['ok']
    assert all(row['recipe_reused'] and Path(row['path']).is_file() for row in detailed['inspections'])
    assert 'outside' in json.loads(call(source, '--compare', 'empty').stdout)['errors'][0]['message']
    assert call(source, '--compare', 'arm', '--inspect', 'arm').returncode == 2


def test_managed_review_publication_reuse_and_failed_inspection(tmp_path, monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path/'execution'))
    source = tmp_path/'example.py'
    source.write_text('''import cadquery as cq
from cad_inspection import Camera, View, Inspection
result = cq.Workplane().box(8, 6, 4)
show_object(cq.Workplane().box(90, 90, 90), name="reference")
def good():
    return Inspection(result, View(Camera.named('front')), purpose='Inspect the rim')
def bad():
    raise RuntimeError('damaged')
inspections = {'rim': good, 'bad': bad}
''')
    folder = tmp_path/'renders'/'scratch'
    path = folder/'example_review.html'
    run = call(source, '--isolated', '--mesh')
    assert run.returncode == 0, run.stderr+run.stdout
    report = json.loads(run.stdout)
    assert 'report_path' not in report and not list(tmp_path.glob('*.json'))
    assert report['review']['path'] == str(path)
    data = payload(path.read_bytes())
    item, = data['scenes'][0]['parts']
    assert np.ptp(points(data, item), axis=0) == pytest.approx([8, 6, 4])
    if 'review_image' in report:
        picture = folder/'example_review.png'
        assert report['review_image']['path'] == str(picture)
        assert b64decode(data['fallback']) == picture.read_bytes()
        # A nonempty render has four views. Front and right must preserve
        # the same mm-to-pixel scale, including a narrower side silhouette.
        with Image.open(picture) as image:
            w, h = image.width//2, image.height//2
            pixels = np.asarray(image)
            assert pixels[:h, :w].min() < 150
            profile = (pixels[h+65:, :, 0] < 185).sum(axis=0) > 10
            assert profile[:w].sum()/profile[w:].sum() == pytest.approx(8/6, abs=.04)
    else:
        assert 'warning' in report['review']  # hosts without EGL keep the HTML
    mesh = source.parent / '.execution' / source.with_suffix('.stl').name
    exports = {p: p.read_bytes() for p in (source.with_suffix('.step'), mesh)}
    for _ in range(2):
        run = call(source, '--inspect', 'rim', '--reuse')
        assert run.returncode == 0, run.stderr+run.stdout
        result = json.loads(run.stdout)
        assert result['review']['scenes'] == ['rim']
        assert result['review']['revision'] != report['review']['revision']
        assert result['inspections'][0]['ok']
        assert payload(path.read_bytes())['scenes'][0]['axes'][2] == [0, -1, 0]
    saved = path.read_bytes()
    failed = call(source, '--inspect', 'bad', '--reuse')
    assert failed.returncode == 1 and 'review' not in json.loads(failed.stdout)
    assert saved == path.read_bytes()
    for p, original in exports.items():
        assert p.read_bytes() == original
    for args in [('--list-inspections',), ('--dependency', str(path)), ('--slice-existing', str(mesh))]:
        assert call(source, *args).returncode == 2
    assert saved == path.read_bytes()


def test_compact_surface_shows_outside_even_when_inner_area_is_larger():
    # A thin, closed rectangular cavity around a narrow internal pillar.
    block = cq.Workplane().box(40, 40, 40)
    core = cq.Workplane().box(39, 39, 39).cut(cq.Workplane().box(20, 2, 45))
    shape = block.cut(core).val()
    shells = shape.Shells()
    assert len(shells) == 2 and max(s.Area() for s in shells) > 40 * 40 * 6
    xyz, faces = review.compact_surface(shape)
    assert len(xyz) == 24 and set(xyz) == {-2000, 2000}
    assert len(faces) == 36 and max(faces) == 7
    with pytest.raises(ValueError):
        review.compact_surface(cq.Compound.makeCompound([shape, shape.translate((60, 0, 0))]))
