#!/usr/bin/env python3
"""Evaluate CadQuery and run optional OrcaSlicer reviews from one command.

Run from the repository root with `./evaluate_model.py --help`.
Each invocation builds in a fresh child process. Model code has ordinary user
permissions and may itself write files; process isolation is not a sandbox.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback

if __name__=='__main__':
    from execution.bootstrap import ensure
    ensure()

from execution.telemetry import operation, span, child_environment
from execution.process import run as run_command
from execution.print_mesh import mesh_path, mesh_record

# Kept lightweight until a CAD worker imports the rendering package.
VIEWS = {
    "isometric": (1, -1, 1), "isometric_back": (-1, 1, 1),
    "front": (0, -1, 0), "back": (0, 1, 0),
    "left": (-1, 0, 0), "right": (1, 0, 0),
    "top": (0, 0, 1), "bottom": (0, 0, -1),
}
STL_LINEAR_TOLERANCE_MM = 0.003
STL_ANGULAR_TOLERANCE_RAD = 0.5
TESSELLATION = {"linear_mm": STL_LINEAR_TOLERANCE_MM,
                "angular_rad": STL_ANGULAR_TOLERANCE_RAD, "relative": False}
REPO_ROOT = Path(__file__).resolve().parent
PROFILE_DIR = Path(".codex/skills/orca-slicer-printability/profiles/qidi-q2c-petg")
DEFAULTS = {
    "printer": PROFILE_DIR / "qidi-q2c-0.4-nozzle.json",
    "process": PROFILE_DIR / "qidi-q2c-0.20-standard-adaptive-cubic-7.json",
    "filament": PROFILE_DIR / "generic-petg-qidi-q2c-0.4.json",
}


def selected_shape(value):
    import cadquery as cq
    shapes = []

    def collect(item):
        if isinstance(item, cq.Workplane):
            for part in item.vals():
                collect(part)
        elif isinstance(item, cq.Assembly):
            collect(item.toCompound())
        elif isinstance(item, cq.Shape):
            if not any(item.isSame(previous) for previous in shapes):
                shapes.append(item)
        elif isinstance(item, (list, tuple)):
            for part in item:
                collect(part)
        elif item is not None:
            raise TypeError(f"Expected a CadQuery shape, Workplane or Assembly; got {type(item).__name__}")

    collect(value)
    if not shapes:
        raise ValueError("No shape produced; assign result or call show_object(shape)")
    return shapes[0] if len(shapes) == 1 else cq.Compound.makeCompound(shapes)


@operation("cad.validation")
def geometry_data(shape):
    return {"valid": shape.isValid()}


def atomic_bytes(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=path.suffix, delete=False) as file:
        temporary = Path(file.name)
        try:
            file.write(data)
            file.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


@operation("cad.export")
def export(shape, item):
    import cadquery as cq
    path = Path(item["path"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=path.suffix, delete=False) as file:
        temporary = Path(file.name)
    try:
        if item["format"] == "STL":
            # Matching nominal tolerances cannot guarantee a GUI STEP import.
            if not shape.exportStl(str(temporary), tolerance=STL_LINEAR_TOLERANCE_MM,
                                   angularTolerance=STL_ANGULAR_TOLERANCE_RAD,
                                   relative=False):
                raise RuntimeError("STL export failed")
        else:
            cq.exporters.export(shape, str(temporary), exportType=item["format"])
        temporary.replace(path)
        return {"path": str(path), "ok": True}
    finally:
        temporary.unlink(missing_ok=True)


def cad_versions():
    import cadquery as cq
    import OCP
    return {"python": sys.version.split()[0], "cadquery": cq.__version__, "ocp": OCP.__version__}


def diagnostic_mesh(shape, step, exporter):
    """Mesh a custom print layout for a local check, using the evaluator settings."""
    from execution.identity import digest

    path = mesh_path(step)
    export(selected_shape(shape), {"format": "STL", "path": str(path)})
    record = {"step_sha256": digest(step), "stl_sha256": digest(path), "tessellation": TESSELLATION,
              "exporter_sha256": digest(Path(exporter)), "versions": cad_versions()}
    atomic_bytes(path.with_suffix(".mesh.json"), json.dumps(record, indent=2).encode())
    return path


def view_up(view):
    # Top/bottom look along Z, so Y is their screen-up reference.
    return (0, 1, 0) if view in ("top", "bottom") else (0, 0, 1)


def view_transform(view):
    """Rigid world-to-camera transform; Z stays upright in side/isometric views.

    CadQuery getSVG only accepts a projection direction and gp_Ax2 chooses its
    screen axes implicitly. Project a render-only copy into an explicit frame
    and use getSVG's identity top projection instead of inheriting camera roll.
    """
    from cad_inspection import Camera
    return Camera.named(view).matrix()


@operation("cad.render")
def render(shape, view, width, height, show_hidden):
    from cadquery.occ_impl.exporters.svg import getSVG
    projected = shape.transformShape(view_transform(view))
    svg = getSVG(projected, opts={"width": width, "height": height,
                                 "projectionDir": (0, 0, 1), "showHidden": show_hidden,
                                 "showAxes": False}).encode("utf-8")
    import cairosvg
    return cairosvg.svg2png(bytestring=svg, output_width=width, output_height=height,
                            background_color="#ffffff")


def evaluate_request(args, cache=None, progress=None):
    dependency_started=time.monotonic()
    import cadquery as cq
    import runpy
    from execution.artifacts import ArtifactCache
    from execution.identity import digest, fingerprint
    artifacts=ArtifactCache("cad")
    path = Path(args["file_path"])
    root = path.parent
    report = {"ok": False, "file_path": str(path), "errors": [],
              "views": [], "exports": [], "timings_seconds": {},
              "versions": cad_versions(),
              "source_sha256": digest(path)}
    report["timings_seconds"]["dependency_initialization"] = time.monotonic()-dependency_started
    log = io.StringIO()

    def error(stage, exc, **details):
        frames = traceback.extract_tb(exc.__traceback__)
        report["errors"].append({"stage": stage, "type": type(exc).__name__,
                                 "message": str(exc), **details,
                                 "file": getattr(exc, "filename", None) or (frames[-1].filename if frames else None),
                                 "line": getattr(exc, "lineno", None) or (frames[-1].lineno if frames else None),
                                 "traceback": "".join(traceback.format_exception(exc))[-8192:]})

    previous_cwd=Path.cwd();previous_path=sys.path.copy()
    with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        try:
            os.chdir(root)
            sys.path.insert(0, str(root))
            from execution.source import install
            install(path)
            outputs = []
            shown = []
            def show_object(obj, *unused, **options):
                outputs.append(obj)
                style = options.get('options')
                shown.append((obj, options.get('name'), style.get('color') if isinstance(style, dict) else None))
            before = time.monotonic()
            identity=args.get("identity")
            reused=cache is not None and cache.get("identity")==identity and 'shape' in cache
            experiment = None
            if reused:
                shape=cache["shape"]
                subject=cache['subject']
                shown=cache['shown']
                inspections=cache['inspections']
                experiment=cache.get('experiment')
                report["geometry"]=cache["geometry"].copy()
                report["reuse"]={"geometry":True,"identity":identity,
                    "origin_build_seconds":cache["build_seconds"]}
                report["timings_seconds"]["build"]=0.0
            else:
                with span("cad.construction"):
                    namespace = runpy.run_path(str(path), init_globals={"show_object": show_object}, run_name="__cqgi__")
                report["timings_seconds"]["build"] = time.monotonic() - before
                experiment = namespace.get('experiment')
                if experiment is not None:
                    from execution.experiment import Experiment
                    if type(experiment) is not Experiment:
                        raise TypeError('Declare an Experiment with a measurement function, not a saved report')
                if (experiment is not None and namespace.get('result') is None and not outputs
                        and not any(args.get(k) for k in ('exports','views','review','inspect',
                                                          'list_inspections','inspection_specs'))):
                    report['reuse'] = dict(identity=identity)
                    _measure(experiment, report, error, args.get('probe'), cache)
                    report['ok'] = not report['errors']
                    return report
                before=time.monotonic()
                with span("cad.selection"):
                    subject = namespace.get("result")
                    if subject is None:
                        subject = outputs
                    else:
                        shown = []  # never mix optional references into a selected result
                    shape = selected_shape(subject)
                    inspections = namespace.get('inspections')
                    if not isinstance(subject, (cq.Shape, cq.Workplane, cq.Assembly)):
                        subject = shape
                report["timings_seconds"]["selection"]=time.monotonic()-before
                before=time.monotonic()
                report["geometry"] = geometry_data(shape)
                report["timings_seconds"]["validation"]=time.monotonic()-before
                report["reuse"]={"geometry":False,"identity":identity}
                if cache is not None and report["geometry"]["valid"]:
                    cache.clear()
                    cache.update(identity=identity,shape=shape,subject=subject,shown=shown,inspections=inspections,
                        experiment=experiment,
                        inspection_results={},geometry=report["geometry"].copy(),
                        build_seconds=report["timings_seconds"]["build"])
            if not report["geometry"]["valid"]:
                raise ValueError("Selected geometry is invalid; exports and views skipped")
            if args.get('probe') is not None and experiment is None:
                raise ValueError('--probe needs an experiment on this entry')
            if experiment is not None and not args.get('list_inspections') and not args.get('first_look'):
                _measure(experiment, report, error, args.get('probe'), cache)
                if report['errors']:
                    return report
            elif experiment is None and not args.get('first_look'):
                from cad_inspection import PoseSeries
                from collections.abc import Mapping
                actions = ([name for name, item in inspections.items() if isinstance(item, PoseSeries)]
                           if isinstance(inspections, Mapping) else [])
                if actions or len(shown) > 1 or isinstance(shape, cq.Compound) and len(shape.Solids()) > 1:
                    report['untested'] = dict(actions=actions)
            artifact_identity=None
            if reused:artifact_identity=cache.get('artifact_identity')
            if (args['exports'] or args['views']) and artifact_identity is None:
                # Identify actual geometry, including dynamic script inputs, after validation.
                # Exclude triangulations added by previous exports from this identity.
                from OCP.BRepTools import BRepTools
                from OCP.TopTools import TopTools_FormatVersion
                import hashlib
                with span('cad.artifact_identity'):
                    serialized=io.BytesIO()
                    BRepTools.Write_s(shape.wrapped,serialized,False,False,TopTools_FormatVersion.TopTools_FormatVersion_VERSION_3)
                    artifact_identity=fingerprint({'brep':hashlib.sha256(serialized.getvalue()).hexdigest(),
                        'runtime':args.get('runtime'),'implementation':digest(__file__)})
                if cache is not None:cache['artifact_identity']=artifact_identity
            if artifact_identity:
                report['reuse']['artifact_identity']=artifact_identity
            for item in args["exports"]:
                try:
                    before=time.monotonic()
                    key={"identity":artifact_identity,"format":item["format"],"linear":STL_LINEAR_TOLERANCE_MM,
                         "angular":STL_ANGULAR_TOLERANCE_RAD}
                    data=artifacts.read(key) if not args.get('fresh') else None
                    if data is not None:
                        atomic_bytes(Path(item["path"]),data)
                        status={"path":item["path"],"ok":True,"reused":True}
                    else:
                        status={**export(shape,item),"reused":False}
                        if not args.get('fresh'):artifacts.store(key,Path(item["path"]).read_bytes())
                    status.update(format=item["format"], sha256=digest(item["path"]))
                    if item["format"] == "STL":
                        status.update(role="diagnostic", tessellation=TESSELLATION)
                    report["exports"].append(status)
                    report["timings_seconds"]["export_"+item["format"].lower()]=time.monotonic()-before
                except Exception as exc:
                    report["exports"].append({"path": item["path"], "ok": False})
                    error("export", exc, path=item["path"])
            if progress and report['exports'] and all(e['ok'] for e in report['exports']):
                progress({'event':'exports_ready','exports':report['exports']})
            for view in args["views"]:
                destination = Path(args["output_dir"]) / f'{path.stem}_{view}.png'
                try:
                    before=time.monotonic()
                    key={"identity":artifact_identity,"view":view,"width":args["width"],"height":args["height"],
                         "hidden":args["show_hidden"],
                         "camera_implementation":digest(REPO_ROOT/'cad_inspection/spec.py')}
                    data=artifacts.read(key) if not args.get('fresh') else None
                    reused_view=data is not None
                    if data is None:
                        data = render(shape, view, args["width"], args["height"], args["show_hidden"])
                        if not args.get('fresh'):artifacts.store(key,data)
                    report["timings_seconds"]["render_"+view]=time.monotonic()-before
                    atomic_bytes(destination, data)
                    report["views"].append({"view": view, "ok": True, "path": str(destination), "reused":reused_view,
                                            "camera": {"from_direction": VIEWS[view],
                                                       "up_direction": view_up(view)}})
                except Exception as exc:
                    report["views"].append({"view": view, "ok": False})
                    error("render", exc, view=view)
            retained = cache['inspection_results'] if cache is not None else {}
            if args.get('inspect') or args.get('list_inspections') or args.get('inspection_specs'):
                from cad_inspection.evaluation import evaluate as inspect_views
                before = time.monotonic()
                inspect_views(inspections, subject, args, report, artifacts, retained, atomic_bytes, error)
                report['timings_seconds']['inspections'] = time.monotonic()-before
            if args.get('review') or args.get('inspect'):
                assembly = _assembly_coverage(report.get('inspections', ()))
                if assembly:
                    report['assembly'] = assembly
                elif isinstance(subject, cq.Assembly) and sum(1 for _ in subject) > 1:
                    report['assembly'] = dict(note='No assembly path evaluated here. For separate physical parts, '
                        'see examples/quarter_turn.py and cad_inspection/README.md#assembly-from-loose-parts.')
            if args.get('review') and not report['errors']:
                before = time.monotonic()
                try:
                    target = Path(args['output_dir']) / f'{path.stem}_review.html'
                    scenes = report.get('inspections', ())
                    if args.get('first_look'):
                        from cad_inspection.first_look import board
                        image = board(subject, shown, scenes, retained)
                    else:
                        from cad_inspection.review import build
                        contents, image, details = build(path, subject, shown, scenes, retained)
                    if image:
                        picture = (target.parent / (path.stem+'_first') / '01.png'
                                   if args.get('first_look') else target.with_suffix('.png'))
                        atomic_bytes(picture, image)
                        report['review_image'] = dict(ok=True, path=str(picture), sha256=digest(picture))
                    if not args.get('first_look'):
                        atomic_bytes(target, contents)
                        report['review'] = dict(ok=True, path=str(target), **details)
                except Exception as exc:
                    error('review', exc)
                report['timings_seconds']['review'] = time.monotonic()-before
        except Exception as exc:
            error("build", exc)
        finally:
            if args.get('first_look'):
                for k in ('assembly', 'inspections', 'available_inspections'):
                    report.pop(k, None)
            os.chdir(previous_cwd)
            sys.path[:]=previous_path
    if report["errors"] and log.getvalue():
        report["diagnostics"] = log.getvalue()[:16384]
    report["ok"] = not report["errors"]
    return report


def _measure(experiment, report, error, probe, cache):
    """Keep at most one complete study in an explicitly deterministic worker."""
    start = time.monotonic()
    reuse = report['reuse']
    try:
        with span('cad.experiment'):
            key = reuse['identity'], json.dumps(probe, sort_keys=True, allow_nan=False)
            reuse['experiment'] = cache is not None and cache.get('measured') == key
            if reuse['experiment']:
                report['experiment'] = cache['study']
            else:
                study = experiment.run(probe=probe)
                json.dumps(study, allow_nan=False)
                report['experiment'] = study
                if (cache is not None and study['calibration'] != 'inconclusive'
                        and study['samples'] and all(row['status'] in ('PASS', 'FAIL') and not row['missing']
                            for row in (*study['samples'], *study['confirmation']))):
                    cache.update(measured=key, study=study)
    except Exception as exc:
        error('experiment', exc)
    report['timings_seconds']['experiment'] = time.monotonic()-start


def _next_experiment(report, args, source, run_id):
    """Keep the next useful test beside the evidence. Never consume a saved verdict."""
    untested = report.pop('untested', None)
    study = report.get('experiment')
    if not (study or untested or args.first_look):
        return
    command = ['./evaluate_model.py', os.path.relpath(source, REPO_ROOT), '--summary']
    for p in args._explicit_dependencies:
        command.extend(['--dependency', os.path.relpath(p, REPO_ROOT)])
    if args.output_dir != 'renders/scratch':
        command.extend(['--output-dir', args.output_dir])
    command.extend(arg for p in args.view_spec for arg in ('--view-spec', os.path.relpath(p, REPO_ROOT)))
    decision = dict(run_id=run_id, state='open')
    report['decision'] = decision
    picture = report.get('review_image', {})
    if picture:
        decision.update(image='generated', opened='unknown')
    if not report['ok']:
        decision['next'] = 'Resolve the command error before using the results.'
        if study:
            study['choice'] = None
        return
    if args.first_look:
        decision['next'] = ('Open 01.png. What happens next, what is hidden, and which angle or '
                            'measurement could prove your reading wrong? Then compare with the checks.')
        if args.compare:
            command.extend(arg for item in args.compare for arg in ('--compare', item))
        else:
            command.append('--review')
    elif study:
        view = study['view']
        if 'counterexample' in study:
            bad = study['counterexample']
            decision['reproduce'] = shlex.join([*command, '--probe', json.dumps(bad['at'])])
        if 'try_next' in study:
            decision['countercheck'] = shlex.join([*command, '--probe', json.dumps(study['try_next'])])
        if view:
            command.extend(['--compare', view])
            if not picture or not any(r.get('series', {}).get('name', r['name']) == view
                                      for r in report.get('inspections', [])):
                study['unresolved'].append('Inspect the named comparison on this revision.')
            # A generated view can help falsify a proposal. It cannot certify interpretation.
            study['choice'] = None
            decision['next'] = 'Open the comparison and test a competing explanation before choosing.'
        if study['unresolved']:
            decision['next'] = study['unresolved'][0]
        elif study['choice'] is not None:
            decision.update(state='candidate on tested conditions only',
                            next='Check the limiting case against the actual part. No release claim.')
        elif not view:
            decision['next'] = ('Reproduce the difference before changing the design.' if 'counterexample' in study
                                else 'Challenge the most uncertain assumption or measure the missing quantity.')
    else:
        actions = untested['actions']
        if actions:
            command.extend(['--compare', actions[0], '--first-look'])
            decision['next'] = ('What drives and supports the moving part between these poses? '
                                'Inspect the sequence and vary the most doubtful start or load.')
        else:
            command.extend(['--first-look'])
            decision['next'] = ('Can the loose parts reach these positions? Check the tightest move '
                                'with the earlier parts in place.')
        decision['help'] = 'execution/README.md#try-to-disprove-a-design'
    decision['command'] = shlex.join(command)


def _record_experiment(report):
    """Link explicit reports without retaining parameter values or tool output."""
    from collections import Counter
    from execution.identity import fingerprint
    from execution.telemetry import write_record
    decision = report.get('decision')
    if not decision or not decision['run_id'] or not report['ok']:
        return
    history = dict(state=decision['state'], identity=report.get('reuse', {}).get('identity'))
    if picture := report.get('review_image'):
        history.update(image_sha256=picture['sha256'], opened='unknown')
    if study := report.get('experiment'):
        history.update(question_sha256=fingerprint(study['question']), samples_sha256=fingerprint(study),
                       conditions=study['conditions'], calibration=study['calibration'],
                       counts=dict(Counter(r['status'] for r in study['samples'])))
        for key in ('choice', 'probe', 'try_next'):
            if study.get(key) is not None:
                history[key+'_sha256'] = fingerprint(study[key])
        if 'counterexample' in study:
            history['counterexample_sha256'] = fingerprint(study['counterexample']['at'])
    write_record(decision['run_id'], dict(exploration=history, model_sha256=fingerprint(report['file_path']),
                                          source_sha256=report['source_sha256']))


def worker(request, response):
    args=json.loads(Path(request).read_text())
    from execution.resources import apply_affinity
    from execution.lifecycle import watch_owner
    apply_affinity();watch_owner()
    from threadpoolctl import threadpool_limits
    from OCP.OSD import OSD_ThreadPool
    threads=int(os.environ.get('ENGINEERING_THREADS','1'))
    OSD_ThreadPool.DefaultPool_s(threads).Init(threads)
    with threadpool_limits(limits=threads):report=evaluate_request(args)
    Path(response).write_text(json.dumps(report,indent=2)+"\n")
    return 0 if report["ok"] else 1


def slicer_prefix():
    """Find OrcaSlicer from an explicit environment override or installed app."""
    command = os.environ.get("ORCASLICER_COMMAND")
    if command:
        prefix = shlex.split(command)
    elif host := shutil.which("orca-slicer") or shutil.which(str(Path.home() / ".local/bin/orca-slicer")):
        prefix = [host]
    else:
        prefix = ["flatpak", "run", "com.orcaslicer.OrcaSlicer"]
    if not prefix or not shutil.which(prefix[0]):
        raise FileNotFoundError(f"OrcaSlicer command is unavailable: {prefix}")
    return prefix


def _resolve_profile(value):
    path = Path(value).expanduser()
    if not path.is_absolute() and not path.exists() and (REPO_ROOT / path).exists():
        path = REPO_ROOT / path
    return path.resolve(strict=True)


# Orca 2.4.2 uses separate temperature tables, even for one filament.
BED_FIELDS = {
    "Cool Plate": "cool_plate_temp",
    "High Temp Plate": "hot_plate_temp",
    "Textured PEI Plate": "textured_plate_temp",
    "Engineering Plate": "eng_plate_temp",
    "Textured Cool Plate": "textured_cool_plate_temp",
    "Supertack Plate": "supertack_plate_temp",
}


def _q2c_start(run_dir, plate_id):
    """Read the Q2C start macro in the primary job. Never interpret firmware."""
    if not re.fullmatch(r"[0-9]+", str(plate_id)):
        return None
    try:
        with (run_dir / f"plate_{plate_id}.gcode").open("rb") as stream:
            lines = stream.read(128 * 1024).decode("ascii", "replace").splitlines()
        begin = lines.index("; EXECUTABLE_BLOCK_START")
        end = lines.index(";LAYER_CHANGE", begin)
    except (OSError, ValueError):
        return None
    commands = [line.partition(";")[0].strip() for line in lines[begin+1:end]]
    starts = [line for line in commands if line.startswith("PRINT_START")]
    if len(starts) != 1:
        return None
    match = re.fullmatch(r"PRINT_START\s+BED=([0-9]{1,3})\s+HOTEND=([0-9]{1,3})\s+EXTRUDER=0", starts[0])
    if not match:
        return None
    bed, nozzle = map(int, match.groups())
    return {"bed_c": bed, "hotend_c": nozzle}


def _temperatures(settings, run_dir, plates, requested):
    """Retain the actual table and check the single-material Q2C start against it."""
    bed = settings.get("curr_bed_type")
    field = BED_FIELDS.get(bed)
    evidence = {
        "requested": requested,
        "bed_type": bed,
        "bed_initial_c": settings.get(field + "_initial_layer") if field else None,
        "bed_c": settings.get(field) if field else None,
        "nozzle_initial_c": settings.get("nozzle_temperature_initial_layer"),
        "nozzle_c": settings.get("nozzle_temperature"),
    }
    notices = []
    if requested and bed != requested:
        notices.append(f"Requested {requested}, Orca selected {bed!r}")
    if settings.get("printer_model") == "Qidi Q2C":
        starts = []
        for plate in plates:
            start = _q2c_start(run_dir, plate)
            agrees = (start is not None
                      and evidence["bed_initial_c"] == [str(start["bed_c"])]
                      and evidence["nozzle_initial_c"] == [str(start["hotend_c"])])
            starts.append({"plate": plate, "print_start": start, "verified": agrees})
            if not agrees:
                notices.append(f"Plate {plate}: check Q2C PRINT_START against first-layer temperatures")
        evidence["q2c_starts"] = starts
    return evidence, notices


def _settings_summary(settings):
    keys = ("printer_model", "printer_variant", "nozzle_diameter", "printable_area",
            "printable_height", "bed_exclude_area", "filament_type", "filament_settings_id",
            "nozzle_temperature", "nozzle_temperature_initial_layer", "hot_plate_temp",
            "hot_plate_temp_initial_layer", "print_settings_id", "layer_height",
            "wall_loops", "line_width", "outer_wall_line_width", "inner_wall_line_width",
            "initial_layer_line_width", "brim_type", "brim_width", "brim_object_gap",
            "enable_support", "support_type", "support_threshold_angle",
            "bridge_no_support", "max_bridge_length", "filament_flow_ratio", "enable_arc_fitting",
            "sparse_infill_density", "sparse_infill_pattern")
    field = BED_FIELDS.get(settings.get("curr_bed_type"))
    keys += ("curr_bed_type",)
    if field:
        keys += (field, field + "_initial_layer")
    return {key: settings[key] for key in keys if key in settings}


def _log_notices(text):
    return [line.strip() for line in text.splitlines() if re.search(
        r"warning|error|detected print stability|long bridging|loose extrusions|consider enabling supports",
        line, re.I)]


def _plate_estimate(run_dir, plate_id):
    """Orca's primary plate totals, when present. No motion parsing or summing tools."""
    estimate = {"plate": plate_id, "filament_g": None, "normal_time": None}
    if not re.fullmatch(r"[0-9]+", str(plate_id)):
        return estimate
    try:
        with (run_dir / f"plate_{plate_id}.gcode").open("rb") as stream:
            size = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, size - 128 * 1024))
            lines = stream.read().decode("ascii", "replace").splitlines()
    except OSError:
        return estimate
    # Exclude custom G-code and embedded settings. Unsupported formats or
    # missing estimates leave the slice outcome and support evidence intact.
    start, end = "; EXECUTABLE_BLOCK_END", "; CONFIG_BLOCK_START"
    if lines.count(start) != 1 or lines.count(end) != 1:
        return estimate
    footer = lines[lines.index(start) + 1:lines.index(end)]

    def field(name):
        prefix = f"; {name} = "
        values = [line[len(prefix):].strip() for line in footer if line.startswith(prefix)]
        return values[0] if len(values) == 1 else ""

    grams = field("total filament used [g]")
    if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", grams) and math.isfinite(float(grams)):
        estimate["filament_g"] = float(grams)
    duration = field("estimated printing time (normal mode)")
    if duration and re.fullmatch(r"(?:[0-9]+d )?(?:[0-9]+h )?(?:[0-9]+m )?(?:[0-9]+s )?", duration + " "):
        estimate["normal_time"] = duration
    return estimate


def _support_roles(run_dir, sliced_plates):
    """Read only Orca's emitted line-type labels, not G-code motion."""
    expected_ids = {int(plate["id"]) for plate in sliced_plates}
    found_ids = set()
    supported = []
    for gcode in sorted(run_dir.glob("*.gcode")):
        match = re.fullmatch(r"plate_(\d+)", gcode.stem)
        if not match:
            raise ValueError(f"Unrecognized Orca G-code plate name: {gcode.name}")
        plate_id = int(match.group(1))
        if plate_id in found_ids:
            raise ValueError(f"Duplicate Orca G-code plate ID: {plate_id}")
        found_ids.add(plate_id)
        roles = set()
        saw_role = False
        with gcode.open(errors="replace") as lines:
            for line in lines:
                if line.startswith(";TYPE:"):
                    saw_role = True
                    role = line.partition(":")[2].strip()
                    if role.casefold().startswith("support"):
                        roles.add(role)
        if not saw_role:
            raise ValueError(f"Orca G-code has no line-type labels: {gcode.name}")
        if roles:
            supported.append({"plate": plate_id, "roles": sorted(roles)})
    if found_ids != expected_ids:
        raise ValueError(f"Orca reported plates {sorted(expected_ids)} but wrote G-code for {sorted(found_ids)}")
    return supported


def _auto_support_probe(command, run_dir, effective, primary_result, prepared=False):
    """Probe the same layout with Orca's automatic support enabled."""
    support_type = str(effective.get("support_type", ""))
    auto_type = (support_type if support_type.endswith("(auto)") else
                 "tree(auto)" if support_type.startswith("tree") else "normal(auto)")
    reuse_primary = (str(effective.get("enable_support", "0")) == "1"
                     and support_type == auto_type
                     and str(effective.get("bridge_no_support", "1")) == "0")
    if reuse_primary:
        probe_dir, probe_effective, probe_result = run_dir, effective, primary_result
    else:
        probe_dir = run_dir / "support_probe"
        probe_dir.mkdir(exist_ok=True)
        probe_command = command.copy()
        probe_command[probe_command.index("--outputdir") + 1] = str(probe_dir)
        effective_path = probe_dir / "effective-settings.json"
        probe_command[probe_command.index("--export-settings") + 1] = str(effective_path)
        probe_command.extend(("--enable-support=1", "--bridge-no-support=0",
                              f"--support-type={auto_type}"))
        (probe_dir / "command.json").write_text(json.dumps(probe_command, indent=2) + "\n")
        if not prepared:
            with (probe_dir / "slicer.log").open("w") as log:
                completed = run_command(probe_command, cwd=probe_dir, stdout=log,
                                           stderr=subprocess.STDOUT,
                                           check=False)
        else:
            completed=prepared.result()
        result_path = probe_dir / "result.json"
        if completed.returncode != 0 or not result_path.is_file():
            raise RuntimeError("Orca automatic-support probe failed; use --slice-keep-run for its log")
        probe_result = json.loads(result_path.read_text())
        if probe_result.get("return_code") != 0 or not probe_result.get("sliced_plates"):
            raise RuntimeError("Orca automatic-support probe did not complete a plate")
        if not effective_path.is_file():
            raise RuntimeError("Orca automatic-support probe did not export effective settings")
        probe_effective = json.loads(effective_path.read_text())
    if (str(probe_effective.get("enable_support")) != "1"
            or not str(probe_effective.get("support_type", "")).endswith("(auto)")
            or str(probe_effective.get("bridge_no_support")) != "0"):
        raise RuntimeError("Orca did not apply automatic-support probe settings")
    supported = _support_roles(probe_dir, probe_result["sliced_plates"])
    return {
        "ok": True,
        "generated": bool(supported),
        "supported_plates": supported,
        "effective_support_type": probe_effective["support_type"],
        "effective_support_threshold_angle": probe_effective.get("support_threshold_angle"),
        "effective_max_bridge_length_mm": probe_effective.get("max_bridge_length"),
    }


def _review_in_directory(model, profiles, run_dir, placement, threads, prefix, bed):
    placement_args = {
        "preserve": ["--arrange", "0", "--orient", "0"],
        "center": ["--arrange", "1", "--orient", "0", "--allow-rotations=0"],
        "assembly": ["--assemble", "--arrange", "1", "--orient", "0", "--allow-rotations=0"],
    }
    if placement not in placement_args:
        raise ValueError("placement must be preserve, center or assembly")
    from execution.tools import version
    from execution.resources import inherited_budget, cores, cpu_capacity
    threads=threads or inherited_budget() or cores("50%",cpu_capacity())
    def discover_version():
        help_run = run_command(prefix + ["--help"], cwd=run_dir, capture_output=True,
                                  text=True, check=False)
        match = re.search(r"(?i)orcaslicer[^\n]{0,80}?\b(v?\d+\.\d+(?:\.\d+)?(?:[-+][\w.]+)?)",help_run.stdout+help_run.stderr)
        return match.group(1) if match else "unknown"
    slicer_version=version(prefix,run_dir,discover_version)
    effective_path = run_dir / "effective-settings.json"
    command = prefix + [str(model),
        "--load-settings", f"{profiles['process']};{profiles['printer']}",
        "--load-filaments", str(profiles["filament"]),
        *placement_args[placement], "--slice", "0",
        "--outputdir", str(run_dir), "--export-settings", str(effective_path)]
    if bed:
        command.extend(["--curr-bed-type", bed])
    (run_dir / "command.json").write_text(json.dumps(command, indent=2) + "\n")
    from concurrent.futures import ThreadPoolExecutor
    from execution.telemetry import child_environment
    from execution.resources import thread_environment, partition
    # Loaded support flags are explicit in maintained resolved snapshots. Predict
    # only these flags, and verify the real exported settings before trusting probe.
    process_settings=json.loads(profiles['process'].read_text())
    support_keys=("enable_support","support_type","bridge_no_support")
    known=all(k in process_settings for k in support_keys)
    primary_auto=(str(process_settings.get("enable_support"))=="1" and
        str(process_settings.get("support_type","")).endswith("(auto)") and
        str(process_settings.get("bridge_no_support"))=="0")
    prepared=None
    executor=ThreadPoolExecutor(1)
    def probe_early():
        with span("orca.support_probe"),partition(threads//2,threads-threads//2):
            probe_dir=run_dir/'support_probe';probe_dir.mkdir(exist_ok=True)
            cmd=command.copy();cmd[cmd.index('--outputdir')+1]=str(probe_dir)
            cmd[cmd.index('--export-settings')+1]=str(probe_dir/'effective-settings.json')
            kind=str(process_settings['support_type'])
            auto_type=kind if kind.endswith('(auto)') else 'tree(auto)' if kind.startswith('tree') else 'normal(auto)'
            cmd.extend(('--enable-support=1','--bridge-no-support=0',f'--support-type={auto_type}'))
            (probe_dir/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
            with (probe_dir/'slicer.log').open('w') as log:
                return run_command(cmd,cwd=probe_dir,stdout=log,stderr=subprocess.STDOUT,
                    check=False,
                    env=thread_environment(child_environment(),threads-threads//2))
    if known and not primary_auto and threads>=2:
        import contextvars
        context=contextvars.copy_context()
        prepared=executor.submit(context.run,probe_early)
    try:
        with span("orca.primary"),partition(0,threads//2 if prepared else threads), (run_dir / "slicer.log").open("w") as log:
            completed = run_command(command, cwd=run_dir, stdout=log, stderr=subprocess.STDOUT,
                                       check=False,
                                       env=thread_environment(child_environment(),max(1,threads//2) if prepared else threads))
    finally:
        executor.shutdown(wait=True,cancel_futures=True)
    log_text = (run_dir / "slicer.log").read_text(errors="replace")

    result_path = run_dir / "result.json"
    if completed.returncode != 0 or not result_path.is_file():
        raise RuntimeError("OrcaSlicer CLI failed; use --slice-keep-run to retain the slicer log")
    result = json.loads(result_path.read_text())
    if result.get("return_code") != 0 or not result.get("sliced_plates"):
        raise RuntimeError("OrcaSlicer did not report a completed plate")
    if not effective_path.is_file():
        raise RuntimeError("OrcaSlicer did not export effective printer settings")
    effective = json.loads(effective_path.read_text())
    plates = [plate.get("id") for plate in result["sliced_plates"]]
    temperatures, warnings = _temperatures(effective, run_dir, plates, bed)
    notices = _log_notices(log_text) + warnings
    for plate in result["sliced_plates"]:
        warning = plate.get("warning_message", "").strip()
        if warning:
            notices.append(f"plate {plate.get('id', '?')}: {warning}")
    if result.get("error_string") not in (None, "", "Success", "Success."):
        notices.append(str(result["error_string"]))
    try:
        expected={k:str(process_settings[k]) for k in support_keys} if known else {}
        actual={k:str(effective.get(k)) for k in support_keys}
        if prepared and expected!=actual:
            raise RuntimeError("Effective support settings differ from the concurrent probe prediction; review the probe")
        support_probe = _auto_support_probe(command, run_dir, effective, result, prepared=prepared)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        support_probe = {"ok": False, "message": str(exc)}
    report = {
        "model": str(model),
        "profiles": {key: str(path) for key, path in profiles.items()},
        "slicer_version": slicer_version,
        "placement": placement,
        "effective_settings": _settings_summary(effective),
        "temperatures": temperatures,
        "sliced_plates": plates,
        "plate_estimates": [_plate_estimate(run_dir, plate) for plate in plates],
        "support_probe": support_probe,
        "log_notices": notices,
        "review_required": bool(notices) or not support_probe["ok"] or support_probe.get("generated", False),
    }
    return report


@operation("orca.review")
def review(model, printer, process, filament, *, placement, bed=None, keep_run=False, reuse=True, threads=None):
    if bed is not None and bed not in BED_FIELDS:
        raise ValueError(f"Unknown Orca plate type: {bed!r}")
    model = Path(model).expanduser().resolve(strict=True)
    profiles = {key: _resolve_profile(value) for key, value in {
        "printer": printer, "process": process, "filament": filament}.items()}
    from execution.resources import lease
    from execution.tools import tool_identity
    from execution.identity import digest, fingerprint
    from execution.artifacts import ArtifactCache, destinations
    cache=ArtifactCache("slices")
    prefix = slicer_prefix()
    identity=tool_identity(prefix) if reuse and not keep_run else None
    key={"model":digest(model),"profiles":{k:digest(p) for k,p in profiles.items()},
         "placement":placement,"bed":bed,"tool":identity,"threads":threads,"implementation":digest(__file__)}
    ownership=destinations([cache.folder/fingerprint(key)]) if identity else contextlib.nullcontext()
    with ownership:
        if identity:
            saved=cache.read(key)
            if saved is not None:
                report=json.loads(saved);report.update(reused=True,identity=fingerprint(key),input_sha256=key['model'],model=str(model),
                    profiles={k:str(p) for k,p in profiles.items()})
                return report
        # Flatpak has a private /tmp. Native runs can use TMPDIR even on a
        # cloud worker with no writable home directory.
        parent = Path.home() if Path(prefix[0]).name == "flatpak" else None
        run_dir = Path(tempfile.mkdtemp(prefix="orca-slicer-review-", dir=parent))
        try:
            snapshot=run_dir/('input'+model.suffix)
            snapshot.write_bytes(model.read_bytes())
            snapshot_profiles={k:run_dir/(k+'.json') for k in profiles}
            for k,p in profiles.items():snapshot_profiles[k].write_bytes(p.read_bytes())
            snapshot_key={**key,'model':digest(snapshot),'profiles':{k:digest(p) for k,p in snapshot_profiles.items()}}
            if snapshot_key!=key:raise RuntimeError('Slice inputs changed during snapshot; retry current inputs')
            with lease(threads) as budget:
                report = _review_in_directory(snapshot, snapshot_profiles, run_dir, placement, budget, prefix, bed)
            report.update(model=str(model),profiles={k:str(p) for k,p in profiles.items()})
            report.update(reused=False,identity=fingerprint(key),input_sha256=key['model'])
            if identity and report["support_probe"]["ok"] and tool_identity(slicer_prefix())==identity:
                cache.store(key,json.dumps(report).encode())
            if keep_run:
                report["kept_run_directory"] = str(run_dir)
                report["primary_gcode_sha256"] = {p.name: digest(p) for p in run_dir.glob("plate_*.gcode")}
                (run_dir / "summary.json").write_text(json.dumps(report, indent=2) + "\n")
            return report
        except Exception as exc:
            if keep_run:
                raise RuntimeError(f"{exc}; run artifacts kept at {run_dir}") from exc
            raise
        finally:
            if not keep_run:
                shutil.rmtree(run_dir, ignore_errors=True)


def positive_float(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("Expected a finite positive number")
    return number


def positive_pixel(value):
    number = int(value)
    if not 1 <= number <= 4096:
        raise argparse.ArgumentTypeError("Expected an integer from 1 to 4096")
    return number


def add_slice_review(report, model, args):
    before = time.monotonic()
    try:
        sliced = review(model,
                        printer=args.slice_printer or DEFAULTS["printer"],
                        process=args.slice_process or DEFAULTS["process"],
                        filament=args.slice_filament or DEFAULTS["filament"],
                        placement=args.slice_placement or 'center', bed=args.slice_bed,
                        keep_run=args.slice_keep_run,reuse=not args.fresh,threads=args.threads)
        report["slice"] = {"ok": True, **sliced,
            "setup_selection": {
                "profiles": "supplied" if args.slice_printer else "diagnostic_reference",
                "placement": "explicit" if args.slice_placement else "default_center",
                "scope": "Selected-profile slice of the supplied mesh or project only. GUI STEP import, production setup and physical print behavior are unverified."}}
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        report["slice"] = {"ok": False, "message": str(exc)}
        report["errors"].append({"stage": "slice", "message": str(exc)})
        report["ok"] = False
    report.setdefault("timings_seconds", {})["slice"] = time.monotonic() - before


def _experiment_summary(study):
    """Keep the matched contrast visible without printing every held-out reading."""
    from collections import Counter

    compact = {k: v for k, v in study.items() if k not in ('samples', 'confirmation', 'controls')}
    if study['probe'] is not None:
        compact['samples'] = study['samples']
    else:
        issue = next((r for r in study['samples'] if r.get('missing') or r.get('reason')), None)
        if issue:
            compact['first_incomplete'] = issue
    if study['controls']:
        compact['controls'] = [dict(source=c['source'], expected=c['expected'], criterion=c['criterion'], agrees=True)
                               if c['agrees'] else c for c in study['controls']]
    if study['confirmation']:
        compact['alternatives'] = []
        for option in study['alternatives']:
            held = [r for r in study['confirmation'] if r['design'] == option['design']]
            row = dict(option, confirmation=dict(Counter(r['status'] for r in held)))
            if option['status'] == 'PASS':
                issue = next((r for r in held if r['status'] != 'PASS'), None)
                if issue:
                    row['first_confirmation_issue'] = issue
            compact['alternatives'].append(row)
    return compact


def emit_report(report, args):
    """Retain native evidence and optionally shorten console output, without rerunning stages."""
    if args.report:
        try:
            from execution.artifacts import destinations, validate_output_paths
            from execution.identity import cad_identity, digest
            exports = [item for item in report.get("exports", []) if item.get("ok")]
            image = report.get('review_image')
            with destinations([args.report, *(item["path"] for item in exports),
                               *([image['path']] if image else [])]):
                publication=getattr(args,'_publication',None)
                if publication:
                    validate_output_paths([args.report], [publication[0], *publication[1]])
                if publication and cad_identity(*publication[:2],environment=publication[2])!=publication[3]:
                    raise RuntimeError('CAD inputs changed before report publication; previous report preserved')
                existing=getattr(args,'slice_existing',None)
                expected=report.get('slice',{}).get('input_sha256')
                if existing and expected and digest(existing)!=expected:
                    raise RuntimeError('Slice input changed before report publication; previous report preserved')
                if any(digest(Path(item["path"])) != item["sha256"] for item in exports):
                    raise RuntimeError("Export changed before report publication. Previous report preserved.")
                if image and digest(image['path']) != image['sha256']:
                    raise RuntimeError('Image changed before report publication. Previous report preserved.')
                args.report.parent.mkdir(parents=True, exist_ok=True)
                # A failed write must not truncate an earlier useful report.
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.report.parent,
                                                 delete=False) as saved:
                    temporary = Path(saved.name)
                    try:
                        saved.write(json.dumps(report, indent=2) + "\n")
                        saved.close()
                        temporary.replace(args.report)
                    finally:
                        temporary.unlink(missing_ok=True)
        except (OSError,RuntimeError,ValueError) as exc:
            report["ok"] = False
            report.setdefault("errors", []).append({"stage": "report", "message": str(exc)})
            if 'decision' in report:
                report['decision'].update(state='open', next='Resolve the report error before choosing.')
            if 'experiment' in report:
                report['experiment']['choice'] = None
    output = report
    if args.summary:
        output = {key: report[key] for key in
                  ("ok", "file_path", "source_sha256", "geometry", "views", "exports", "errors", "assembly",
                   "inspections", "inspection_sheet", "available_inspections", "review", "review_image",
                   "timings_seconds", "versions", "diagnostics", "reuse", "decision") if key in report}
        if 'experiment' in report:
            output['experiment'] = _experiment_summary(report['experiment'])
        if 'inspections' in report:
            # Long comparisons can have dozens of ordinary motion samples.
            # Keep every check and error, plus the chosen stills in chat.
            output['inspections'] = [_inspection_summary(row) for row in report['inspections']
                if not args.compare or not row.get('ok') or row.get('evidence') is not None
                or row.get('series', {}).get('still', True)]
        if "slice" in report:
            output["slice"] = {key: report["slice"][key] for key in
                               ("ok", "message", "input_sha256", "review_required", "support_probe", "log_notices",
                                "plate_estimates", "temperatures", "reused", "identity", "setup_selection", "kept_run_directory")
                               if key in report["slice"]}
        if args.report and not any(error.get("stage") == "report" for error in report.get("errors", [])):
            output["report_path"] = str(args.report)
    print(json.dumps(output, indent=2))


def _assembly_coverage(rows):
    """Separate the intended route, omitted steps and deliberately rejected trials."""
    guide = [r for r in rows if r.get('guide')]
    if not guide:
        return None
    expected = dict.fromkeys(k for r in guide for k in r['guide']['steps'])
    def verdict(row):
        results = [row['evidence'], *row['guide'].get('formed_fit', [])]
        return max((result['status'] for result in results), key=('passed', 'inconclusive', 'failed').index)
    steps = {r['name']: verdict(r) for r in guide if not r['guide']['trial_of']}
    trials = {r['name']: verdict(r) for r in guide if r['guide']['trial_of']}
    return dict(steps={k: steps.get(k, 'not_evaluated') for k in expected}, trials=trials,
                scope=guide[0]['evidence']['limits'])


def _inspection_summary(row):
    """Image production can succeed even when a motion is obstructed."""
    keys = ('name', 'ok', 'path', 'svg_path', 'reused', 'recipe_reused', 'evidence_reused', 'selected_sample')
    item = {key: row[key] for key in keys if key in row}
    if 'series' in row:
        item['series'] = row['series']
        if row.get('ok'):
            item['purpose'] = row['settings']['purpose']
    if answer := row.get('evidence'):
        if 'guide' in row:
            item['instruction'] = row['instruction']
            item['check'] = {k: v for k, v in answer.items() if k not in ('poses', 'probes', 'limits')}
            if fit := row['guide'].get('formed_fit'):
                item['formed_fit'] = [{k: v for k, v in r.items() if k in
                    ('first', 'second', 'status', 'gap_mm', 'overlap_mm3', 'error') and v is not None} for r in fit]
            for key in ('first_failed', 'first_inconclusive', 'maximum_sampled_overlap', 'minimum_sampled_gap'):
                if key in answer:
                    detail = answer[key]
                    item['check'][key] = dict(detail, link=f"#view={row['name']}&sample={detail['sample']}")
            return item
        keys = ('status', 'calculation_completed', 'parameter', 'units', 'minimum_sampled_gap',
                'maximum_sampled_overlap', 'first', 'second', 'gap_mm', 'overlap_mm3', 'error')
        check = {k: answer[k] for k in keys if answer.get(k) is not None}
        pair = answer
        if 'results' in answer:
            pair = answer['results'][answer['samples'].index(row['selected_sample'])]
            check.update(moving=answer['moving'], obstacle=answer['obstacle'], selected_status=pair['status'])
            if first := answer['first_failure']:
                check['first_nonpassing'] = dict(sample=first['parameter'], status=first['result']['status'])
        check['requirement'] = {k: v for k, v in pair['requirement'].items() if v is not None}
        item['check'] = check
    return item


@operation("cad.command")
def main(argv=None):
    parser = argparse.ArgumentParser(
        description=f"{__doc__}\nFor valid evaluations, stdout always contains one JSON object. "
                    "Model, view, and export paths in the report are absolute.\n"
                    f"Diagnostic meshes use {STL_LINEAR_TOLERANCE_MM} mm absolute linear and "
                    f"{STL_ANGULAR_TOLERANCE_RAD} rad angular tessellation tolerances.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("file_path", type=Path, nargs="?", help="Trusted CadQuery Python entry point")
    parser.add_argument("--views", default="none",
                        help=f"Comma-separated views from {', '.join(VIEWS)}, or none; "
                             "Z is upright except top/bottom, which use Y upright")
    parser.add_argument("--output-dir", default="renders/scratch",
                        help="Render output directory, relative to the model file")
    parser.add_argument("--width", type=positive_pixel, default=800,
                        help="Rendered image width in pixels (1–4096)")
    parser.add_argument("--height", type=positive_pixel, default=600,
                        help="Rendered image height in pixels (1–4096)")
    parser.add_argument("--show-hidden", action="store_true",
                        help="Include hidden edges in rendered views")
    parser.add_argument('--inspect', action='append', default=[], metavar='NAME',
                        help='Run a named lazy inspection; repeat for several, or use all')
    parser.add_argument('--compare', action='append', default=[], metavar='NAME',
                        help='Review named scenes and checks without separate drawings for plain views. '
                             'Repeat for several or use all. Implies --review.')
    parser.add_argument('--review', action='store_true',
                        help='Offline interactive HTML of the result or ordered --inspect poses, plus a shaded PNG with EGL')
    parser.add_argument('--first-look', action='store_true',
                        help='Show only numbered pictures at the same scale before reading explanations. '
                             'Use with --compare all for alternatives.')
    parser.add_argument('--probe', metavar='JSON',
                        help='Measure one set of conditions on every design in the declared experiment')
    parser.add_argument('--list-inspections', action='store_true',
                        help='List object inspection names without invoking their factories')
    parser.add_argument('--view-spec', type=Path, action='append', default=[], metavar='JSON',
                        help='Additional named inspection recipes on result geometry; see cad_inspection/README.md')
    parser.add_argument("--export", action="store_true",
                        help="Export STEP beside the source, using its stem")
    parser.add_argument("--mesh", action="store_true",
                        help="Also generate the matching diagnostic STL under .execution/ (implies --export)")
    parser.add_argument("--slice", action="store_true",
                        help="Export STEP, smoke-slice the diagnostic mesh and probe Orca automatic supports")
    parser.add_argument("--slice-existing", type=Path, metavar="STL_OR_3MF",
                        help="Review an existing STL or 3MF without rebuilding CAD")
    parser.add_argument("--slice-printer", type=Path,
                        help=f"Orca printer profile (default: {DEFAULTS['printer']})")
    parser.add_argument("--slice-process", type=Path,
                        help=f"Orca process profile (default: {DEFAULTS['process']})")
    parser.add_argument("--slice-filament", type=Path,
                        help=f"Orca filament profile (default: {DEFAULTS['filament']})")
    parser.add_argument("--slice-bed", choices=BED_FIELDS,
                        help="Override the Orca plate type, e.g. 'High Temp Plate'. Default keeps Orca's selection")
    parser.add_argument("--slice-placement", choices=("preserve", "center", "assembly"),
                        help="Orca placement for --slice or --slice-existing (diagnostic default: center)")
    parser.add_argument("--slice-keep-run", action="store_true",
                        help="Keep Orca diagnostics and G-code for a slice review")
    parser.add_argument("--reuse",action="store_true",help="Declare deterministic construction with closed inputs; reuse unchanged geometry")
    parser.add_argument("--fresh",action="store_true",help="Recompute controlled artifacts and ignore geometry reuse declarations")
    parser.add_argument("--dependency",type=Path,action="append",default=[],help="Additional input file/directory for --reuse and revision guards")
    parser.add_argument("--isolated",action="store_true",help="Use conventional CAD process instead of warm infrastructure")
    parser.add_argument("--threads",default="50%",help="Native CPU budget: integer or percent of shared capacity")
    parser.add_argument("--timeout", type=positive_float,
                        help="Optional explicit evaluation limit in seconds; no deadline by default")
    parser.add_argument("--report", type=Path, metavar="JSON",
                        help="Also save the complete native report; path relative to the current directory, "
                             "parent directories created, existing report replaced")
    parser.add_argument("--summary", action="store_true",
                        help="Print compact stage and check results. Add --report to retain the complete evidence")
    args = parser.parse_args(argv)
    args._explicit_dependencies = args.dependency.copy()
    if args.probe is not None:
        try:
            args.probe = json.loads(args.probe)
        except ValueError as exc:
            parser.error(f'Invalid --probe: {exc}')
        if not isinstance(args.probe, dict) or args.first_look or args.slice_existing or args.list_inspections:
            parser.error('--probe needs a JSON object and a model experiment')
    if args.first_look:
        if args.inspect or args.export or args.mesh or args.slice or args.views != 'none':
            parser.error('Use --first-look alone or with --compare before drawings and exports')
        args.review = True
    if args.compare:
        if args.inspect:
            parser.error('Choose --compare for the comparison or --inspect for full drawings')
        args.inspect = args.compare
        args.review = True
    if len(set(args.inspect)) != len(args.inspect) or ('all' in args.inspect and args.inspect != ['all']):
        parser.error('Use distinct inspection names, or all alone')
    if args.list_inspections and (args.inspect or args.review):
        parser.error('--list-inspections cannot be combined with --inspect or --review')
    if (args.inspect or args.view_spec) and (args.width < 200 or args.height < 200):
        parser.error('Inspection image dimensions must be at least 200 pixels')
    inspection_specs = {}
    inspection_spec_inputs = {}
    for path in args.view_spec:
        try:
            import hashlib
            contents = path.read_bytes()
            specs = json.loads(contents)
            if not isinstance(specs, dict) or not specs:
                raise ValueError('Expected a nonempty name-to-recipe object')
            for name, spec in specs.items():
                if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', name) or name in ('sheet', 'all'):
                    raise ValueError('Invalid or reserved inspection name')
                if name in inspection_specs:
                    raise ValueError(f'Duplicate inspection {name}')
                if not isinstance(spec, dict) or set(spec)-{'purpose','title','view','question_ids'} or not spec.get('purpose') or 'view' not in spec:
                    raise ValueError('Recipe requires purpose and view, with optional title/question_ids')
                inspection_specs[name] = spec
            args.dependency.append(path.resolve())
            inspection_spec_inputs[path.resolve()] = hashlib.sha256(contents).hexdigest()
        except (OSError, ValueError, TypeError) as exc:
            parser.error(f'Invalid --view-spec: {exc}')
    profile_choices = (args.slice_printer, args.slice_process, args.slice_filament)
    if any(profile_choices) and not all(profile_choices):
        parser.error('Supply printer, process and filament profiles together; partial setups cannot inherit diagnostic settings')
    from execution.resources import cores,cpu_capacity
    try:args.threads=cores(args.threads,cpu_capacity())
    except ValueError as exc:parser.error(str(exc))
    if args.report:
        args.report = args.report.resolve()
        if args.report.suffix.lower() != ".json":
            parser.error("--report must use a .json path")
        protected = [args.file_path, args.slice_existing, *args.view_spec]
        for key, default in DEFAULTS.items():
            value = getattr(args, f"slice_{key}") or default
            try:
                protected.append(_resolve_profile(value))
            except OSError:
                protected.append(Path(value).expanduser().resolve())
        if any(path and args.report == path.resolve() for path in protected):
            parser.error("Report path must be distinct from model input and slice profiles")
    if args.slice_existing and (args.file_path or args.slice or args.export or args.mesh):
        parser.error("--slice-existing takes an STL or 3MF instead of a CAD source or --slice/--export/--mesh")
    if args.slice_existing and (args.views != "none"
                                or args.inspect or args.list_inspections or args.view_spec or args.review
                                or args.output_dir != "renders/scratch" or args.show_hidden
                                or args.width != 800 or args.height != 600):
        parser.error("CAD view options cannot be used with --slice-existing")
    if not args.slice_existing and not args.file_path:
        parser.error("Provide a CadQuery source or --slice-existing STL_OR_3MF")
    if not (args.slice or args.slice_existing) and any((args.slice_printer, args.slice_process,
                                                       args.slice_filament, args.slice_keep_run, args.slice_bed,
                                                       args.slice_placement is not None)):
        parser.error("Slice settings require --slice or --slice-existing")
    if args.slice_existing:
        existing = args.slice_existing.resolve()
        if not existing.is_file() or existing.suffix.lower() not in (".stl", ".3mf"):
            parser.error(f"Existing slice input must be an STL or 3MF file: {existing}")
        started = time.monotonic()
        report = {"ok": True, "file_path": str(existing), "errors": [],
                  "views": [], "exports": [], "timings_seconds": {}}
        add_slice_review(report, existing, args)
        report["timings_seconds"]["total"] = time.monotonic() - started
        emit_report(report, args)
        if not report["ok"]:
            return 1
        return 2 if report["slice"]["review_required"] else 0
    source = args.file_path.resolve()
    if not source.is_file():
        parser.error(f"Model source does not exist: {source}")
    declaration=source.with_suffix('.execution.json')
    if declaration.exists():
        try:
            contract=json.loads(declaration.read_text())
            if contract.get('schema_version')!=1 or not isinstance(contract.get('deterministic'),bool):
                raise ValueError('Expected schema_version 1 and boolean deterministic')
            inputs=contract.get('inputs',[])
            if not isinstance(inputs,list) or any(not isinstance(p,str) for p in inputs):
                raise ValueError('inputs must be a list of file/directory paths')
            args.dependency += [declaration,*[source.parent/p for p in inputs]]
            args.reuse |= contract['deterministic']
        except (ValueError,OSError) as exc:parser.error(f'Invalid execution declaration: {exc}')
    if args.fresh:args.reuse=False
    views = [] if args.views == "none" else args.views.split(",")
    if len(views) != len(set(views)) or any(view not in VIEWS for view in views):
        parser.error(f"Views must be distinct names from {', '.join(VIEWS)}, or none")
    root = source.parent
    output_dir = (root / args.output_dir).resolve()
    exports = []
    paths = {source}
    mesh = mesh_path(source)
    if args.export or args.mesh or args.slice:
        exports.append({"path": str(source.with_suffix(".step")), "format": "STEP"})
    if args.mesh or args.slice:
        exports.append({"path": str(mesh), "format": "STL"})
        record = mesh.with_suffix(".mesh.json")
        if args.report == record.resolve() or any(p and p.resolve() == record.resolve() for p in profile_choices):
            parser.error("Diagnostic mesh record must be distinct from the report and slice profiles")
        paths.add(record)
    for item in exports:
        path = Path(item["path"])
        if path in paths:
            parser.error(f"{item['format']} output path must be distinct from the source")
        paths.add(path)
    destinations = {output_dir / f"{source.stem}_{view}.png" for view in views}
    if args.first_look:
        destinations.add(output_dir / (source.stem+'_first') / '01.png')
    elif args.review:
        args.dependency.extend(REPO_ROOT / 'cad_inspection' / filename for filename in
                               ('review.html', 'walkthrough.js', 'assembly_movie.js', 'export_video.js'))
        editor = REPO_ROOT / 'docs/sketch/portable.txt'
        args.dependency.extend([editor, editor.parent / 'selection.js'])
        args.dependency.extend(editor.parent / name for name in editor.read_text().splitlines())
        destinations.update(output_dir / f'{source.stem}_review.{ext}' for ext in ('html', 'png'))
    if source in destinations or paths & destinations:
        parser.error("Source, view and export paths must be distinct")
    from execution.artifacts import validate_output_paths
    try:
        validate_output_paths([*destinations, *(paths - {source}),
                               *([args.report] if args.report else [])],
                              [source, *args.dependency])
    except ValueError as exc:
        parser.error(str(exc))
    request = {"file_path": str(source), "views": views, "output_dir": str(output_dir),
               "width": args.width, "height": args.height,
               "show_hidden": args.show_hidden, "exports": exports,"fresh":args.fresh}
    if args.mesh or args.slice:
        request["mesh_record"] = str(record)
    request.update(inspect=args.inspect, compare=bool(args.compare), first_look=args.first_look, probe=args.probe,
                   list_inspections=args.list_inspections, review=args.review,
                   inspection_specs=inspection_specs)
    from execution.identity import cad_identity, digest, runtime_identity
    from execution.cad import execute as execute_cad
    from execution.telemetry import child_environment, _active
    from execution.resources import thread_environment
    execution_environment=thread_environment(child_environment(),args.threads)
    identity=cad_identity(source,args.dependency,execution_environment)
    if any(digest(path) != expected for path, expected in inspection_spec_inputs.items()):
        parser.error('View spec changed while preparing the request; retry the current inputs')
    args._publication=(source,args.dependency,execution_environment,identity)
    request.update(identity=identity,run_id=_active.get(),runtime=runtime_identity())
    started = time.monotonic()
    from concurrent.futures import ThreadPoolExecutor
    slice_executor=ThreadPoolExecutor(1) if args.slice and views else None
    slice_temporary=tempfile.TemporaryDirectory(prefix='engineering-slice-input-') if slice_executor else None
    slice_future=None
    import threading
    from execution.lifecycle import _cancellation
    slice_cancelled=threading.Event()
    cancellation_token=_cancellation.set(slice_cancelled.is_set)
    def exports_ready(event):
        nonlocal slice_future
        if not slice_executor or slice_future is not None:return
        entry=next((e for e in event['exports'] if e['path'].endswith('.stl') and e['ok']),None)
        if not entry:return
        snapshot=Path(slice_temporary.name)/mesh.name;snapshot.write_bytes(Path(entry['path']).read_bytes())
        slice_report={'ok':True,'errors':[]}
        import contextvars
        context=contextvars.copy_context()
        def slice_work():
            add_slice_review(slice_report,snapshot,args)
            if 'slice' in slice_report:slice_report['slice']['model']=str(mesh)
            return slice_report
        slice_future=slice_executor.submit(context.run,slice_work)
    try:
        report=execute_cad(dict(source=str(source),source_sha256=digest(source),identity=identity,
            dependencies=[str(p.resolve()) for p in args.dependency],reuse=args.reuse,
            cad=request,run_id=_active.get(),environment=execution_environment,
            runtime=runtime_identity(),threads=args.threads,timeout=args.timeout),coordinator=not args.isolated,on_event=exports_ready)
    except KeyboardInterrupt:
        slice_cancelled.set()
        if slice_executor:slice_executor.shutdown(wait=True,cancel_futures=True)
        if slice_temporary:slice_temporary.cleanup()
        _cancellation.reset(cancellation_token)
        raise
    except Exception as exc:
        report={"ok":False,"file_path":str(source),"errors":[{"stage":"timeout" if isinstance(exc,TimeoutError) else "worker","message":str(exc)}]}
    report.setdefault("timings_seconds", {})["total"] = time.monotonic() - started
    pair_ready = (len(report.get("exports", [])) == 2
                  and all(item.get("ok") for item in report["exports"]))
    try:
        if not pair_ready:slice_cancelled.set()
        if args.slice and pair_ready:
            if slice_future:
                sliced=slice_future.result()
                report['slice']=sliced['slice'];report['errors'].extend(sliced['errors'])
                report['ok'] &= sliced['ok']
                report['timings_seconds']['slice']=sliced['timings_seconds']['slice']
            else:
                add_slice_review(report, mesh, args)
            if report["slice"]["ok"]:
                # An overlapping review consumes a staged snapshot. A serial
                # review can race another publication at the same destination.
                diagnostic = next(e for e in report["exports"] if e["format"] == "STL")
                if report["slice"]["input_sha256"] != diagnostic["sha256"]:
                    message = "Orca input differs from the exported diagnostic mesh"
                    report["errors"].append({"stage": "slice", "message": message})
                    report["slice"].update(ok=False, message=message)
                    report["ok"] = False
                elif args.slice_keep_run:
                    try:
                        run = Path(report["slice"]["kept_run_directory"])
                        atomic_bytes(run / "cad.json", json.dumps(mesh_record(report), indent=2).encode())
                    except OSError as exc:
                        report["errors"].append({"stage": "slice", "message": str(exc)})
                        report["ok"] = False
            report["timings_seconds"]["total"] = time.monotonic() - started
    finally:
        slice_cancelled.set()
        if slice_executor:slice_executor.shutdown(wait=True,cancel_futures=True)
        if slice_temporary:slice_temporary.cleanup()
        _cancellation.reset(cancellation_token)
    _next_experiment(report, args, source, request['run_id'])
    emit_report(report, args)
    _record_experiment(report)
    if not report["ok"]:
        return 1
    return 2 if args.slice and pair_ready and report["slice"]["review_required"] else 0


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--worker":
        sys.exit(worker(sys.argv[2], sys.argv[3]))
    sys.exit(main())
