"""Integration checks for the command's file and artifact contract."""
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageChops
import pytest
import cadquery as cq
from evaluate_model import render, view_transform

COMMAND = Path(__file__).resolve().parents[1] / "evaluate_model.py"


def call(path, *args):
    return subprocess.run([sys.executable, str(COMMAND), str(path), *args],
                          text=True, capture_output=True, timeout=30)


@pytest.mark.parametrize('isolation',[(),('--isolated',)])
def test_sibling_import_exports_and_view(tmp_path,isolation):
    (tmp_path / "dimensions.py").write_text("WIDTH = 13\n")
    source = tmp_path / "piece.py"
    source.write_text("import cadquery as cq\nfrom dimensions import WIDTH\n"
                      "result = cq.Workplane('XY').box(WIDTH, 7, 3)\n")
    run = call(source, *isolation, "--views", "front", "--output-dir", "renders", "--export")
    assert run.returncode == 0, run.stderr + run.stdout
    data = json.loads(run.stdout)
    assert data["ok"] and data["geometry"]["valid"]
    assert all(item["ok"] for item in data["exports"] + data["views"])
    assert (tmp_path / "renders/piece_front.png").stat().st_size > 0
    assert (tmp_path / "piece.step").stat().st_size > 0
    assert [item["format"] for item in data["exports"]] == ["STEP"]
    assert not list(tmp_path.rglob("*.stl"))

    png = call(source, *isolation, "--views", "front", "--output-dir", "renders")
    assert png.returncode == 0, png.stderr + png.stdout
    image = Image.open(tmp_path / "renders/piece_front.png").convert("RGBA")
    assert image.getpixel((0, 0)) == (255, 255, 255, 255)
    assert image.getextrema()[0][0] < 255  # visible model strokes

    # A second worker must read the changed sibling source, not stale bytecode.
    (tmp_path / "dimensions.py").write_text("raise RuntimeError('fresh sibling loaded')\n")
    rerun = call(source, *isolation, "--views", "none")
    assert rerun.returncode != 0
    assert "fresh sibling loaded" in json.loads(rerun.stdout)["errors"][0]["message"]


def test_build_error_cannot_claim_old_artifacts(tmp_path):
    source = tmp_path / "broken.py"
    source.write_text("raise ValueError('bad geometry')\n")
    old = tmp_path / "broken.step"
    old.write_text("old output")
    run = call(source, "--views", "none", "--export")
    assert run.returncode != 0
    data = json.loads(run.stdout)
    assert not data["ok"] and data["errors"][0]["stage"] == "build"
    assert data["exports"] == [] and old.read_text() == "old output"
    assert not (tmp_path / "broken.stl").exists()


@pytest.mark.parametrize('limit',[None,.123])
def test_cad_deadline_is_only_explicit(tmp_path,monkeypatch,capsys,limit):
    import evaluate_model
    from execution import cad
    source=tmp_path/'piece.py';source.write_text('result = None\n')
    requests=[]
    def dispatched(request,**kwargs):
        requests.append(request)
        return {'ok':True,'errors':[],'exports':[],'views':[]}
    monkeypatch.setattr(cad,'execute',dispatched)
    arguments=[str(source)] + ([] if limit is None else ['--timeout',str(limit)])
    assert evaluate_model.main(arguments)==0
    assert requests[0]['timeout']==limit
    assert json.loads(capsys.readouterr().out)['ok']


@pytest.mark.parametrize("failed", [False, True])
def test_report_retains_native_success_or_failure_with_summary(tmp_path, failed):
    source = tmp_path / "piece.py"
    source.write_text("raise ValueError('bad geometry')\n" if failed else
                      "import cadquery as cq\nresult = cq.Workplane('XY').box(3, 4, 5)\n")
    destination = tmp_path / "notes" / "review.json"
    run = call(source, "--views", "none", "--report", str(destination), "--summary")
    native = json.loads(destination.read_text())
    summary = json.loads(run.stdout)
    assert run.returncode == (1 if failed else 0)
    assert native["ok"] == summary["ok"] == (not failed)
    assert native["errors"] == summary["errors"]
    assert summary["report_path"] == str(destination)
    assert native["timings_seconds"] == summary["timings_seconds"]


def test_saved_report_matches_default_stdout(tmp_path):
    source = tmp_path / "broken.py"
    source.write_text("raise ValueError('retain the native error')\n")
    destination = tmp_path / "review.json"
    run = call(source, "--views", "none", "--report", str(destination))
    assert run.returncode == 1
    assert json.loads(destination.read_text()) == json.loads(run.stdout)


def test_changed_revision_cannot_replace_current_report(tmp_path,capsys):
    from argparse import Namespace
    from execution.identity import cad_identity
    from evaluate_model import emit_report
    source=tmp_path/'part.py';source.write_text('result = 1\n')
    identity=cad_identity(source)
    destination=tmp_path/'review.json';destination.write_text('newer evidence')
    source.write_text('result = 2\n')
    report={'ok':True,'errors':[]}
    emit_report(report,Namespace(report=destination,summary=True,
        _publication=(source,(),None,identity)))
    assert destination.read_text()=='newer evidence'
    assert not report['ok'] and report['errors'][0]['stage']=='report'
    assert 'report_path' not in json.loads(capsys.readouterr().out)


def test_changed_export_cannot_replace_current_report(tmp_path, capsys):
    from argparse import Namespace
    from execution.identity import digest
    from evaluate_model import emit_report

    mesh = tmp_path / "part.stl"
    mesh.write_bytes(b"sliced mesh")
    export = {"path": str(mesh), "ok": True, "sha256": digest(mesh)}
    destination = tmp_path / "review.json"
    destination.write_text("newer evidence")
    mesh.write_bytes(b"newer mesh")
    report = {"ok": True, "exports": [export], "errors": []}
    emit_report(report, Namespace(report=destination, summary=True))
    assert destination.read_text() == "newer evidence"
    assert not report["ok"] and "Export changed" in report["errors"][0]["message"]
    assert "report_path" not in json.loads(capsys.readouterr().out)


def test_custom_layout_uses_private_mesh_and_records_exporter(tmp_path):
    from execution.identity import digest
    from execution.print_mesh import artifact_bytes, mesh_path
    from evaluate_model import diagnostic_mesh, cad_versions, TESSELLATION

    shape = cq.Workplane("XY").box(1, 2, 3)
    step = tmp_path / "part.step"
    cq.exporters.export(shape, str(step))
    mesh = diagnostic_mesh(shape, step, __file__)
    assert mesh == mesh_path(step) and not step.with_suffix(".stl").exists()
    assert artifact_bytes(step.with_suffix(".stl")) == mesh.read_bytes()
    assert json.loads(mesh.with_suffix(".mesh.json").read_text()) == {
        "step_sha256": digest(step), "stl_sha256": digest(mesh),
        "versions": cad_versions(), "tessellation": TESSELLATION, "exporter_sha256": digest(__file__),
    }


def test_summary_keeps_slice_review_status_and_full_saved_settings(tmp_path, monkeypatch, capsys):
    import evaluate_model
    existing = tmp_path / "piece.stl"
    existing.write_text("mock slice input")
    destination = tmp_path / "notes" / "review.json"
    probe = {"ok": True, "generated": True, "supported_plates": [1]}
    monkeypatch.setattr(evaluate_model, "review", lambda *a, **kw: {
        "review_required": True, "support_probe": probe,
        "log_notices": ["Review support placement"], "effective_settings": {"wall_loops": "2"}})
    code = evaluate_model.main(["--slice-existing", str(existing),
                                "--report", str(destination), "--summary"])
    summary = json.loads(capsys.readouterr().out)
    native = json.loads(destination.read_text())
    assert code == 2 and native["ok"] and summary["ok"]
    assert summary["slice"]["review_required"] and summary["slice"]["support_probe"] == probe
    assert summary["slice"]["log_notices"] == ["Review support placement"]
    assert "effective_settings" not in summary["slice"]
    assert native["slice"]["effective_settings"] == {"wall_loops": "2"}
    assert summary['slice']['setup_selection'] == native['slice']['setup_selection']


@pytest.mark.parametrize('supplied', [False, True])
def test_slice_setup_is_complete_and_its_origin_is_visible(tmp_path, monkeypatch, capsys, supplied):
    import evaluate_model
    existing = tmp_path/'piece.stl'
    existing.write_text('mock slice input')
    calls = []
    def reviewed(model, printer, process, filament, *, placement, bed, **kwargs):
        assert bed == ("Textured PEI Plate" if supplied else None)
        calls.append((printer, process, filament, placement))
        return {'review_required': False}
    monkeypatch.setattr(evaluate_model, 'review', reviewed)
    arguments = ['--slice-existing', str(existing)]
    if supplied:
        arguments += ['--slice-printer', 'printer.json', '--slice-process', 'process.json',
                      '--slice-filament', 'filament.json', '--slice-placement', 'preserve',
                      '--slice-bed', 'Textured PEI Plate']
    assert evaluate_model.main(arguments) == 0
    selection = json.loads(capsys.readouterr().out)['slice']['setup_selection']
    assert selection['profiles'] == ('supplied' if supplied else 'diagnostic_reference')
    assert selection['placement'] == ('explicit' if supplied else 'default_center')
    expected = (Path('printer.json'), Path('process.json'), Path('filament.json'), 'preserve') if supplied else (
        evaluate_model.DEFAULTS['printer'], evaluate_model.DEFAULTS['process'],
        evaluate_model.DEFAULTS['filament'], 'center')
    assert calls == [expected]


@pytest.mark.parametrize('provided', [('printer',), ('process',), ('filament',),
                                     ('printer', 'process'), ('printer', 'filament'), ('process', 'filament')])
def test_partial_slice_setup_is_rejected_before_computation(tmp_path, monkeypatch, provided):
    import evaluate_model
    monkeypatch.setattr(evaluate_model, 'review', lambda *a, **k: pytest.fail('partial setup reached slicer'))
    arguments = ['--slice-existing', str(tmp_path/'piece.stl')]
    for name in provided:
        arguments += ['--slice-'+name, str(tmp_path/(name+'.json'))]
    with pytest.raises(SystemExit) as error:
        evaluate_model.main(arguments)
    assert error.value.code == 2


def test_report_write_failure_preserves_completed_stage_status(tmp_path, capsys, monkeypatch):
    from argparse import Namespace
    from evaluate_model import emit_report
    destination = tmp_path / "review.json"
    destination.write_text("previous report")
    def reject_replace(*args):
        raise OSError("report replacement failed")
    monkeypatch.setattr(Path, "replace", reject_replace)
    report = {"ok": True, "geometry": {"valid": True}, "errors": []}
    emit_report(report, Namespace(report=destination, summary=True))
    output = json.loads(capsys.readouterr().out)
    assert not output["ok"] and output["errors"][0]["stage"] == "report"
    assert output["geometry"]["valid"] and "report_path" not in output
    assert destination.read_text() == "previous report"
    assert list(tmp_path.iterdir()) == [destination]


def test_report_cannot_replace_repository_profile_from_another_working_directory(tmp_path, monkeypatch):
    import evaluate_model
    profile = evaluate_model.REPO_ROOT / evaluate_model.DEFAULTS["printer"]
    original = profile.read_bytes()
    source = tmp_path / "piece.py"
    source.write_text("raise AssertionError('must reject before building')\n")
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit) as error:
        evaluate_model.main([str(source), "--report", str(profile)])
    assert error.value.code == 2 and profile.read_bytes() == original


@pytest.mark.parametrize("options", [
    ["--report", "piece.py"], ["--report", "profile.json", "--slice"]])
def test_report_options_reject_input_collision(tmp_path, options):
    source = tmp_path / "piece.py"
    original = "import cadquery as cq\nresult = cq.Workplane('XY').box(3, 4, 5)\n"
    source.write_text(original)
    profile = tmp_path / "profile.json"
    profile.write_text("original profile")
    options = [str(tmp_path / item) if item in ("piece.py", "profile.json") else item for item in options]
    if "--slice" in options:
        options += ["--slice-printer", str(profile)]
    run = call(source, *options)
    assert run.returncode == 2 and not run.stdout
    assert source.read_text() == original and profile.read_text() == "original profile"


@pytest.mark.parametrize('view', ['front', 'back', 'left', 'right', 'isometric', 'isometric_back'])
def test_render_keeps_vertical_pillar_and_top_cap_upright(view):
    """Actual PNG geometry catches sideways side views and inverted/rolled iso."""
    import io
    pillar = cq.Workplane('XY').box(4, 4, 60, centered=False)
    cap = cq.Workplane('XY').box(18, 18, 3, centered=False).translate((-7, -7, 60))
    shape = pillar.union(cap).val()
    png = Image.open(io.BytesIO(render(shape, view, 800, 600, False))).convert('RGB')
    ink = ImageChops.difference(png, Image.new('RGB', png.size, 'white'))
    bounds = ink.getbbox()
    assert bounds is not None
    x0, y0, x1, y1 = bounds
    assert y1-y0 > 2*(x1-x0), 'Z pillar is rolled sideways'
    third = (y1-y0)//3
    upper = ink.crop((x0, y0, x1, y0+third)).getbbox()
    lower = ink.crop((x0, y1-third, x1, y1)).getbbox()
    assert upper[2]-upper[0] > 2*(lower[2]-lower[0]), 'Top cap is not at the top'


def test_view_frame_preserves_bed_axes_and_source_geometry():
    top = view_transform('top')
    assert top.multiply(cq.Vector(1, 0, 0)).toTuple() == pytest.approx((1, 0, 0))
    assert top.multiply(cq.Vector(0, 1, 0)).toTuple() == pytest.approx((0, 1, 0))
    shape = cq.Workplane('XY').box(7, 5, 11, centered=False).val()
    before = [v.toTuple() for v in shape.Vertices()]
    render(shape, 'isometric', 800, 600, False)
    assert [v.toTuple() for v in shape.Vertices()] == before


def test_default_skips_views_and_geometry_reuse_invalidates_inputs(tmp_path):
    sibling=tmp_path/'dimension.py';sibling.write_text('WIDTH=3\n')
    data=tmp_path/'data.txt';data.write_text('5')
    source=tmp_path/'reuse.py'
    source.write_text('import cadquery as cq\nfrom dimension import WIDTH\n'
                      'result=cq.Workplane("XY").box(WIDTH,4,int(open("data.txt").read()))\n')
    first=json.loads(call(source,'--reuse','--dependency',str(data)).stdout)
    second=json.loads(call(source,'--reuse','--dependency',str(data)).stdout)
    assert first['ok'] and first['views']==[] and first['exports']==[]
    assert not first['reuse']['geometry'] and second['reuse']['geometry']
    sibling.write_text('WIDTH=6\n')
    changed=json.loads(call(source,'--reuse','--dependency',str(data)).stdout)
    assert changed['ok'] and not changed['reuse']['geometry']
    data.write_text('8')
    changed_data=json.loads(call(source,'--reuse','--dependency',str(data)).stdout)
    assert changed_data['ok'] and not changed_data['reuse']['geometry']


@pytest.mark.parametrize("order, declaration", [
    (("small", "large"), "bare"),
    (("large", "small"), "bare"),
    (("small", "large"), "dependency"),
    (("large", "small"), "sidecar"),
])
def test_geometry_reuse_selects_the_entry_even_with_identical_inputs(tmp_path, order, declaration):
    from execution.identity import digest

    # These entry points have identical bytes. Only the chosen path sets the width.
    data = tmp_path / "height"
    options = ["--reuse"]
    height = "5"
    if declaration != "bare":
        data.write_text("5")
        height = "int(Path('height').read_text())"
        if declaration == "dependency":
            options += ["--dependency", str(data)]
        else:
            options = []
            # Both declarations cover the same files, including one another.
            for name in order:
                (tmp_path / f"{name}.execution.json").write_text(json.dumps(dict(
                    schema_version=1, deterministic=True,
                    inputs=["height", "small.execution.json", "large.execution.json"])))
    for name in order:
        (tmp_path / f"{name}.py").write_text(
            "import cadquery as cq\nfrom pathlib import Path\n"
            "width = 3 if Path(__file__).stem == 'small' else 9\n"
            f"result = cq.Workplane('XY').box(width, 4, {height})\n")

    def build(name, flags, hit):
        source = tmp_path / f"{name}.py"
        cmd = [COMMAND, source, "--mesh", "--threads", "1", "--summary", *flags]
        report = json.loads(subprocess.check_output(cmd))
        assert report["ok"] and report["source_sha256"] == digest(source)
        step, mesh = report["exports"]
        assert all(e["sha256"] == digest(e["path"]) for e in (step, mesh))
        reuse = report["reuse"]
        assert reuse["geometry"] is hit
        # A fresh STEP has a new creation timestamp in its header.
        entities = Path(step["path"]).read_bytes().split(b"DATA;", 1)[1]
        return reuse["identity"], reuse["artifact_identity"], entities, mesh["sha256"]

    first = {name: build(name, options, False) for name in order}
    assert all(a != b for a, b in zip(first["small"], first["large"], strict=True))
    for name in order:
        assert build(name, options, True) == first[name]
    for name in order:
        assert build(name, [*options, "--fresh"], False) == first[name]


def test_declared_geometry_tracks_new_modules_and_transitive_edits_with_unchanged_mtime(tmp_path):
    import os
    from execution.identity import digest

    source = tmp_path / "part.py"
    source.write_text("import cadquery as cq\nfrom builder import width\n"
                      "result = cq.Workplane('XY').box(width, 4, 5)\n")
    source.with_suffix(".execution.json").write_text(json.dumps(dict(
        schema_version=1, deterministic=True, inputs=[])))
    (tmp_path / "builder.py").write_text(
        "from importlib import import_module\nfrom pathlib import Path\n"
        "override = max(Path().glob('width_*.py'), default=None)\n"
        "width = import_module(override.stem).WIDTH if override else 3\n")
    helper = tmp_path / "dimensions.py"
    helper.write_text("WIDTH = 6\n")

    def build(width, hit, *options):
        command = [COMMAND, source, "--mesh", "--threads", "1", "--summary", *options]
        report = json.loads(subprocess.check_output(command))
        assert report["ok"] and report["source_sha256"] == digest(source)
        assert report["reuse"]["geometry"] is hit
        step, mesh = report["exports"]
        assert all(e["sha256"] == digest(e["path"]) for e in (step, mesh))
        assert cq.importers.importStep(step["path"]).val().BoundingBox().xlen == pytest.approx(width)
        return report["reuse"]["identity"], mesh["sha256"]

    original = build(3, False)
    assert build(3, True) == original
    # Nothing previously imported changed. Even a trace of those imports would miss this.
    (tmp_path / "width_custom.py").write_text("from dimensions import WIDTH\n")
    override = build(6, False)
    before = helper.stat()
    helper.write_text("WIDTH = 9\n")
    os.utime(helper, ns=(before.st_atime_ns, before.st_mtime_ns))
    edited = build(9, False)
    identities, meshes = zip(original, override, edited, strict=True)
    assert len(set(identities)) == len(set(meshes)) == 3
    assert build(9, False, "--fresh") == edited


def test_cad_inputs_include_unrelated_python_and_lockfile(tmp_path, monkeypatch):
    from execution import identity

    monkeypatch.setattr(identity, "ROOT", tmp_path)
    source = tmp_path / "model" / "part.py"
    source.parent.mkdir()
    source.touch()
    other = tmp_path / "other.py"
    lock = tmp_path / "uv.lock"
    other.write_text("a = 1")
    lock.write_text("version = 1")
    original = identity.cad_identity(source)
    other.write_text("a = 2")
    assert identity.cad_identity(source) != original
    other.write_text("a = 1")
    assert identity.cad_identity(source) == original
    lock.write_text("version = 2")
    assert identity.cad_identity(source) != original


def test_cad_rejects_an_entry_different_from_the_guarded_source():
    from execution.coordinator import run_cad

    request = {"source": "a.py", "cad": {"file_path": "b.py"}}
    with pytest.raises(ValueError, match="CAD entry"):
        run_cad(request, None, lambda: False, None)


def test_reused_exports_are_identity_bound_and_restore_tampered_output(tmp_path):
    source=tmp_path/'piece.py';source.write_text('import cadquery as cq\nresult=cq.Workplane("XY").box(3,4,5)\n')
    first=json.loads(call(source,'--reuse','--export').stdout)
    step=tmp_path/'piece.step';original=step.read_bytes();step.write_text('tampered')
    second=json.loads(call(source,'--reuse','--export').stdout)
    assert first['ok'] and second['ok'] and second['reuse']['geometry']
    assert all(e['reused'] for e in second['exports']) and step.read_bytes()==original


def test_changed_source_during_build_cannot_overwrite_artifacts(tmp_path):
    source=tmp_path/'slow.py';source.write_text('import cadquery as cq,time\nopen("started","w").write("yes")\ntime.sleep(.7)\nresult=cq.Workplane("XY").box(3,4,5)\n')
    previous=tmp_path/'slow.step';previous.write_text('previous')
    process=subprocess.Popen([sys.executable,str(COMMAND),str(source),'--export'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    import time
    deadline=time.monotonic()+15
    while not (tmp_path/'started').exists() and time.monotonic()<deadline:time.sleep(.02)
    assert (tmp_path/'started').exists()
    source.write_text('raise ValueError("new revision")\n')
    stdout,stderr=process.communicate(timeout=10)
    assert process.returncode==1 and not json.loads(stdout)['ok']
    assert previous.read_text()=='previous' and not (tmp_path/'slow.stl').exists()


def test_automatic_artifacts_preserve_script_side_effects_and_dynamic_inputs(tmp_path,monkeypatch):
    monkeypatch.setenv('ENGINEERING_DATA',str(tmp_path/'records'))
    source=tmp_path/'dynamic.py'
    source.write_text('import cadquery as cq\nfrom pathlib import Path\np=Path("count")\np.write_text(str(int(p.read_text())+1 if p.exists() else 1))\nresult=cq.Workplane("XY").box(int(Path("size").read_text()),4,5)\n')
    (tmp_path/'size').write_text('3')
    first=json.loads(call(source,'--export').stdout)
    second=json.loads(call(source,'--export').stdout)
    assert first['ok'] and second['ok'] and not second['reuse']['geometry']
    assert (tmp_path/'count').read_text()=='2'
    assert all(e['reused'] for e in second['exports'])
    (tmp_path/'size').write_text('7')
    third=json.loads(call(source,'--export').stdout)
    assert third['ok'] and not any(e['reused'] for e in third['exports'])
    assert third['reuse']['artifact_identity']!=second['reuse']['artifact_identity']


def test_declaration_automates_geometry_reuse_and_fresh_overrides(tmp_path):
    source=tmp_path/'declared.py'
    source.write_text('import cadquery as cq\nresult=cq.Workplane("XY").box(int(open("size").read()),4,5)\n')
    (tmp_path/'size').write_text('3')
    source.with_suffix('.execution.json').write_text(json.dumps(dict(schema_version=1,deterministic=True,inputs=['size'])))
    assert not json.loads(call(source).stdout)['reuse']['geometry']
    assert json.loads(call(source).stdout)['reuse']['geometry']
    assert not json.loads(call(source,'--fresh').stdout)['reuse']['geometry']
    (tmp_path/'size').write_text('7')
    assert not json.loads(call(source).stdout)['reuse']['geometry']


def test_unavailable_trace_and_cache_storage_preserves_cad(tmp_path,monkeypatch):
    target=tmp_path/'not_directory';target.write_text('occupied')
    monkeypatch.setenv('ENGINEERING_DATA',str(target))
    source=tmp_path/'shape.py';source.write_text('import cadquery as cq\nresult=cq.Workplane("XY").box(3,4,5)\n')
    report=json.loads(call(source,'--export').stdout)
    assert report['ok'] and all(e['ok'] for e in report['exports'])


def test_custom_environment_inputs_invalidate_geometry(tmp_path,monkeypatch):
    source=tmp_path/'environment.py';source.write_text('import cadquery as cq,os\nresult=cq.Workplane("XY").box(int(os.environ["ENGINEERING_DIMENSION"]),4,5)\n')
    monkeypatch.setenv('ENGINEERING_DIMENSION','3')
    assert not json.loads(call(source,'--reuse').stdout)['reuse']['geometry']
    assert json.loads(call(source,'--reuse').stdout)['reuse']['geometry']
    monkeypatch.setenv('ENGINEERING_DIMENSION','7')
    assert not json.loads(call(source,'--reuse').stdout)['reuse']['geometry']


def test_private_mesh_provenance_cache_and_stale_step(tmp_path, monkeypatch):
    from cad_inspection.exchange import compare
    from execution.identity import digest
    from execution.print_mesh import artifact_bytes, mesh_path, mesh_record

    monkeypatch.setenv('ENGINEERING_DATA', str(tmp_path / "records"))
    source = tmp_path / "part.py"
    source.write_text("import cadquery as cq\nresult = cq.Workplane('XY').box(3, 4, 5)\n")
    step = source.with_suffix(".step")
    legacy = source.with_suffix(".stl")
    mesh = mesh_path(source)
    record = mesh.with_suffix(".mesh.json")
    first = call(source, "--mesh", "--summary")
    assert first.returncode == 0, first.stderr + first.stdout
    report = json.loads(first.stdout)
    assert report["source_sha256"] == digest(source)
    assert all(report["versions"][k] for k in ("cadquery", "ocp", "python"))
    assert [item["sha256"] for item in report["exports"]] == [digest(step), digest(mesh)]
    assert not legacy.exists() and mesh.parent == tmp_path / ".execution"
    assert report["exports"][1]["role"] == "diagnostic"
    assert json.loads(record.read_text()) == mesh_record(report)
    assert mesh_record(report)["tessellation"] == {"linear_mm": .003, "angular_rad": .5, "relative": False}
    assert compare(step, mm=.04, fraction=.002)["stl_sha256"] == digest(mesh)
    mesh.write_bytes(b"damaged")
    with pytest.raises(ValueError, match="Stale diagnostic"):
        artifact_bytes(legacy)
    second = json.loads(call(source, "--mesh").stdout)
    assert all(item["reused"] for item in second["exports"])
    assert digest(mesh) == report["exports"][1]["sha256"]
    legacy.write_bytes(b"other mesh")
    with pytest.raises(ValueError, match="Conflicting"):
        artifact_bytes(legacy)
    assert compare(step, mm=.04, fraction=.002, mesh_path=mesh)["solids"] == 1
    legacy.unlink()
    source.write_text(source.read_text().replace("3, 4, 5", "5, 4, 3"))
    assert call(source, "--export").returncode == 0
    with pytest.raises(ValueError, match="Stale diagnostic"):
        compare(step, mm=.04, fraction=.002)


@pytest.mark.parametrize(("views", "mismatch"), [("none", False), ("front", False), ("none", True)])
def test_slice_uses_exact_export_and_guards_overlapping_views(tmp_path, monkeypatch, capsys, views, mismatch):
    import evaluate_model
    from execution.identity import digest
    from execution.print_mesh import mesh_path, mesh_record

    source = tmp_path / "part.py"
    source.write_text("import cadquery as cq\nresult = cq.Workplane('XY').box(3, 4, 5)\n")
    run = tmp_path / "run"
    run.mkdir()

    def reviewed(model, **kwargs):
        assert kwargs["keep_run"] and model.name == "part.stl"
        assert not source.with_suffix(".stl").exists()
        return dict(model=str(model), kept_run_directory=str(run), review_required=False,
                    input_sha256="0" * 64 if mismatch else digest(model))

    monkeypatch.setattr(evaluate_model, "review", reviewed)
    code = evaluate_model.main([str(source), "--slice", "--views", views, "--slice-keep-run"])
    report = json.loads(capsys.readouterr().out)
    if mismatch:
        assert code == 1 and not report["slice"]["ok"] and not report["ok"]
        assert "differs" in report["slice"]["message"]
        assert not (run / "cad.json").exists()
    else:
        assert code == 0 and report["ok"], report
        assert report["slice"]["model"] == str(mesh_path(source))
        assert report["slice"]["input_sha256"] == digest(mesh_path(source))
        assert json.loads((run / "cad.json").read_text()) == mesh_record(report)


def test_diagnostic_outputs_cannot_replace_dependencies_or_reports(tmp_path):
    import evaluate_model
    from execution.print_mesh import mesh_path

    source = tmp_path / "part.py"
    source.write_text("raise RuntimeError('should not run')")
    mesh = mesh_path(source)
    mesh.parent.mkdir()
    record = mesh.with_suffix(".mesh.json")
    for path in (mesh, record):
        path.write_text("input")
        with pytest.raises(SystemExit) as error:
            evaluate_model.main([str(source), "--mesh", "--dependency", str(path)])
        assert error.value.code == 2 and path.read_text() == "input"
    with pytest.raises(SystemExit):
        evaluate_model.main([str(source), "--mesh", "--report", str(record)])
    with pytest.raises(SystemExit):
        evaluate_model.main(["--slice-existing", str(mesh), "--mesh"])
    with pytest.raises(SystemExit):
        evaluate_model.main(["--slice-existing", str(source.with_suffix(".step"))])
