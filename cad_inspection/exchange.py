"""Reopen paired Q2C layouts. Compare every closed skin, including internal air.

This screens export, scale, placement and stale-slice mistakes. Equal dimensions,
centres and volumes cannot prove local surface agreement or absence of self-
intersection. Keep the evaluator's single-source export and product-specific
checks. Read-only, mm, binary STL.
"""

import argparse
import hashlib
import json
from pathlib import Path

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
    if not np.isfinite(tri).all():
        raise ValueError("Non-finite STL coordinate")
    area = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    if not np.any(area, axis=1).all():
        raise ValueError("Degenerate triangle")
    pts, indices = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    faces = indices.reshape(-1, 3)
    a, b = faces.ravel(), np.roll(faces, -1, axis=1).ravel()
    n = len(pts)
    edges = np.sort(a * n + b)
    if (edges[1:] == edges[:-1]).any() or not np.array_equal(edges, np.sort(b * n + a)):
        raise ValueError("STL needs exactly two opposite uses of each edge")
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
    return count, np.column_stack((lo, hi, centres, volume))


def compare(step, *, mm, fraction, sliced_sha256=None):
    """Match bounds, centroids and signed volumes within explicit mesh budgets."""
    step = Path(step)
    if step.suffix != ".step" or not 0 < mm < np.inf or not 0 < fraction < 1:
        raise ValueError("Supply the .step file and positive mm and relative volume limits")
    data = step.with_suffix(".stl").read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if sliced_sha256 is not None and sha != sliced_sha256:
        raise ValueError(f"{step.stem} STL differs from the sliced file")
    count, mesh = _stl(data)
    solids, cad = _step(step)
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
    return {
        "name": step.stem,
        "step_sha256": hashlib.sha256(step.read_bytes()).hexdigest(),
        "stl_sha256": sha,
        "solids": solids,
        "enclosed_voids": len(mesh) - solids,
        "triangles": count,
        "step_mm3": round(float(cad[:, -1].sum()), 4),
        "stl_mm3": round(float(mesh[:, -1].sum()), 4),
        "max_coordinate_error_mm": round(error, 6),
        "max_relative_volume_error": round(change, 8),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("step", nargs="+", type=Path)
    p.add_argument(
        "--mm", required=True, type=float, help="max error per bound and centre coordinate"
    )
    p.add_argument(
        "--fraction", required=True, type=float, help="max relative error per signed volume"
    )
    args = p.parse_args()
    print(
        json.dumps(
            [compare(step, mm=args.mm, fraction=args.fraction) for step in args.step], indent=2
        )
    )
