"""Reopen STEP and its diagnostic or archived mesh. Compare every closed skin, including internal air.

This screens export, scale, placement and stale-slice mistakes. Equal dimensions,
centres and volumes cannot prove local surface agreement or absence of self-
intersection. Keep the evaluator's single-source export and product-specific
checks. Read-only, mm, binary STL.
"""

import argparse
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import cadquery as cq
import numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from scipy.optimize import linear_sum_assignment
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def _step(path):
    shapes = cq.importers.importStep(str(path))
    solids = shapes.solids().vals()
    shells = [shell for solid in solids for shell in solid.Shells()]
    if not solids or not all(s.isValid() for s in solids):
        raise ValueError(f"{path.name} needs valid solids")
    if len(shapes.faces().vals()) != sum(len(s.Faces()) for s in solids):
        raise ValueError(f"{path.name} has shared or loose faces")
    records = []
    for shell in shells:
        box = Bnd_Box()
        BRepBndLib.AddOptimal_s(shell.wrapped, box, False, False)
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(shell.wrapped, props)
        records.append([*box.Get(), *props.CentreOfMass().Coord(), props.Mass()])
    return len(solids), np.array(records)


def _stl(data):
    count = int.from_bytes(data[80:84], "little")
    if not count or len(data) != 84 + 50 * count:
        raise ValueError("Expected complete binary STL")
    tri = np.frombuffer(data, dtype="3<f4,(3,3)<f4,<u2", offset=84)["f1"].astype(float)
    pts, indices = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    return count, _indexed(pts, indices.reshape(-1, 3))


def _indexed(pts, faces):
    # A STEP imported in Orca can have distinct indices at the same
    # position. Welding first would conceal a split edge at a seam.
    if not len(faces) or faces.min() < 0 or faces.max() >= len(pts) or not np.isfinite(pts).all():
        raise ValueError("Invalid vertex or triangle index")
    tri = pts[faces]
    area = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if not np.any(area, axis=1).all():
        raise ValueError("Degenerate triangle")
    a, b = faces.ravel(), np.roll(faces, -1, axis=1).ravel()
    n = len(pts)
    edges = np.sort(a * n + b)
    if (edges[1:] == edges[:-1]).any() or not np.array_equal(edges, np.sort(b * n + a)):
        raise ValueError("Mesh needs exactly two opposite uses of each edge")
    graph = coo_matrix((np.ones(len(a), dtype=bool), (a, b)), shape=(n, n))
    size, label = connected_components(graph, directed=False)
    lo = np.full((size, 3), np.inf)
    hi = -lo.copy()
    np.minimum.at(lo, label, pts)
    np.maximum.at(hi, label, pts)
    # Integrate signed tetrahedra about an origin local to each component.
    group = label[faces[:, 0]]
    origin = (lo + hi) / 2
    tri -= origin[group, None, :]
    dv = np.einsum("ij,ij->i", tri[:, 0], area) / 6
    volume = np.bincount(group, weights=dv)
    if not np.all(volume):
        raise ValueError("Zero signed volume")
    moment = np.column_stack([np.bincount(group, weights=dv * c) for c in tri.sum(axis=1).T])
    centres = origin + moment / (4 * volume[:, None])
    return np.column_stack((lo, hi, centres, volume))


def _match(step, cad, mesh, solids, mm, fraction):
    if len(cad) != len(mesh) or solids != (mesh[:, -1] > 0).sum():
        raise ValueError(f"{step.stem} outer surface or cavity count differs")
    if not np.all(cad[:, -1]):
        raise ValueError("STEP shell with zero signed volume")
    # Any assignment with all entries below both limits suffices. Penalize
    # violating pairs above the cost of any acceptable complete assignment.
    delta = np.abs(cad[:, None, :] - mesh[None, :, :])
    position = delta[:, :, :-1].max(axis=2)
    relative = delta[:, :, -1] / np.abs(cad[:, None, -1])
    cost = np.maximum(position / mm, relative / fraction)
    rows, cols = linear_sum_assignment(cost + (cost > 1) * len(cad))
    error = float(position[rows, cols].max())
    change = float(relative[rows, cols].max())
    if error > mm or change > fraction:
        raise ValueError(f"{step.stem} check position ({error:.6g} mm) or volume ({change:.4%})")
    return error, change


def _translation(node):
    fields = np.array(node.get("transform", "").split(), dtype=float)
    if (
        fields.shape != (12,)
        or not np.isfinite(fields).all()
        or not np.array_equal(fields[:9], np.eye(3).ravel())
    ):
        raise ValueError("Expect unscaled, unrotated Orca components")
    return fields[9:]


def _imported(project, name, cad):
    """Read our own fresh single-assembly Orca 2.4 Q2C projects only."""
    with ZipFile(project) as z:
        main = ET.fromstring(z.read("3D/3dmodel.model"))
        config = ET.fromstring(z.read("Metadata/model_settings.config"))
        (item,) = main.findall("./{*}build/{*}item")
        (assembly,) = main.findall("./{*}resources/{*}object")
        if item.get("objectid") != assembly.get("id") or item.get("printable") != "1":
            raise ValueError("Expected one printable assembly")
        centre = _translation(item)
        if not np.allclose(centre[:2], 135, atol=1e-4, rtol=0):
            raise ValueError("Centre the whole import on the Q2C")
        # Undo only the slicer's whole-bed translation. Keep every
        # component transform and the actual height over the build plate.
        mid = (cad[:, :3].min(axis=0) + cad[:, 3:6].max(axis=0)) / 2
        centre[:2] = mid[:2]
        parts = assembly.findall("./{*}components/{*}component")
        (path,) = {
            c.attrib["{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"]
            for c in parts
        }
        objects = ET.fromstring(z.read(path.lstrip("/")))
    if any(n.get("unit") != "millimeter" for n in (main, objects)):
        raise ValueError("Expect mm in the project")
    ids = {c.get("objectid"): _translation(c) for c in parts}
    meshes = objects.findall("./{*}resources/{*}object")
    meta = config.findall("object/part")
    if len(ids) != len(parts) or any(
        len(nodes) != len(ids) or set(ids) != {n.get("id") for n in nodes}
        for nodes in (meshes, meta)
    ):
        raise ValueError("Unexpected or repeated part in project")
    for part in meta:
        source = part.find("metadata[@key='source_file']")
        stat = part.find("mesh_stat")
        if (
            source is None
            or source.get("value") != name
            or stat is None
            or "edges_fixed" not in stat.attrib
            or any(int(v) for v in stat.attrib.values())
        ):
            raise ValueError("Check source name or repairs in Orca")
    records, count = [], 0
    for obj in meshes:
        (mesh,) = obj.findall("./{*}mesh")
        pts = np.array(
            [[v.attrib[k] for k in "xyz"] for v in mesh.find("{*}vertices")], dtype=float
        )
        faces = np.array(
            [[f.attrib[k] for k in ("v1", "v2", "v3")] for f in mesh.find("{*}triangles")],
            dtype=np.int64,
        )
        records.append(_indexed(pts + centre + ids[obj.get("id")], faces))
        count += len(faces)
    return count, np.vstack(records)


def _slice_record(run, sha, step_sha):
    """Match the current repository presets to the actual retained copies."""
    from cad_inspection.sliced import retained_plate
    from execution.identity import ROOT, digest

    report, _, _ = retained_plate(run)
    if report["input_sha256"] != sha:
        raise ValueError("STL differs from the sliced file")
    profiles = {}
    for role in ("printer", "process", "filament"):
        current = Path(report["profiles"][role]).resolve()
        name = current.relative_to(ROOT).as_posix()
        snapshot = digest(Path(run) / (role + ".json"))
        if digest(current) != snapshot:
            raise ValueError(f"{name} differs from the sliced {role} profile")
        profiles[role] = {"file": name, "sha256": snapshot}

    # Keep workstation paths, raw logs and error messages out of the excerpt.
    record = {
        key: report[key]
        for key in (
            "slicer_version",
            "placement",
            "temperatures",
            "plate_estimates",
            "review_required",
            "primary_gcode_sha256",
        )
        if key in report
    }
    record["notice_count"] = len(report["log_notices"])
    record["support_probe"] = {
        key: value for key, value in report["support_probe"].items() if key != "message"
    }
    record["profiles"] = profiles
    cad = Path(run) / "cad.json"
    if cad.exists():
        export = json.loads(cad.read_text())
        if export["stl_sha256"] != sha or export["step_sha256"] != step_sha:
            raise ValueError("STEP or mesh differs from the sliced CAD export")
        record["cad"] = {
            k: export[k] for k in ("source_sha256", "versions", "artifact_identity",
                                   "step_sha256", "stl_sha256", "tessellation") if k in export
        }
    return record


def compare(step, *, mm, fraction, mesh_path=None, sliced_sha256=None, orca_project=None, slice_run=None):
    """Match bounds, centroids and signed volumes within explicit mesh budgets."""
    step = Path(step)
    if step.suffix != ".step" or not 0 < mm < np.inf or not 0 < fraction < 1:
        raise ValueError("Supply the .step file and positive mm and relative volume limits")
    from execution.print_mesh import artifact_bytes

    data = Path(mesh_path).read_bytes() if mesh_path is not None else artifact_bytes(step.with_suffix(".stl"))
    sha = hashlib.sha256(data).hexdigest()
    step_sha = hashlib.sha256(step.read_bytes()).hexdigest()
    if sliced_sha256 is not None and sha != sliced_sha256:
        raise ValueError(f"{step.stem} STL differs from the sliced file")
    if slice_run is not None:
        record = _slice_record(slice_run, sha, step_sha)
    solids, cad = _step(step)
    # When diagnosing the STEP importer, check its own triangles first.
    # A separate fault in the STL can otherwise mask a split in the project.
    if orca_project is not None:
        imported_count, imported = _imported(orca_project, step.name, cad)
        imported_error, imported_change = _match(step, cad, imported, solids, mm, fraction)
    count, mesh = _stl(data)
    error, change = _match(step, cad, mesh, solids, mm, fraction)
    result = {
        "name": step.stem,
        "step_sha256": step_sha,
        "stl_sha256": sha,
        "solids": solids,
        "enclosed_voids": len(mesh) - solids,
        "triangles": count,
        "step_mm3": round(float(cad[:, -1].sum()), 4),
        "stl_mm3": round(float(mesh[:, -1].sum()), 4),
        "max_coordinate_error_mm": round(error, 6),
        "max_relative_volume_error": round(change, 8),
    }
    if orca_project is not None:
        result["orca_import"] = {
            "triangles": imported_count,
            "max_coordinate_error_mm": round(imported_error, 6),
            "max_relative_volume_error": round(imported_change, 8),
        }
    if slice_run is not None:
        result["orca"] = record
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", nargs="+", type=Path)
    p.add_argument("--mesh", type=Path, help="Explicit diagnostic STL for one STEP")
    p.add_argument(
        "--mm", required=True, type=float, help="max error per bound and centre coordinate"
    )
    p.add_argument(
        "--fraction", required=True, type=float, help="max relative error per signed volume"
    )
    p.add_argument(
        "--orca-project", type=Path, help="Local 3MF saved immediately after one Q2C STEP import"
    )
    p.add_argument(
        "--slice-run", type=Path, help="Local --slice-keep-run folder with repository profiles"
    )
    args = p.parse_args()
    if (args.mesh or args.orca_project or args.slice_run) and len(args.step) != 1:
        p.error("Check one STEP per mesh, Orca project or retained slice")
    print(
        json.dumps(
            [
                compare(
                    step,
                    mm=args.mm,
                    fraction=args.fraction,
                    mesh_path=args.mesh,
                    orca_project=args.orca_project,
                    slice_run=args.slice_run,
                )
                for step in args.step
            ],
            indent=2,
        )
    )
