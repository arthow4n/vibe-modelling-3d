"""Local vertical softness of mating STEP faces in mm/N. See pull.md.

Guesses about the TPU, swivel and contact between different sectors
belong outside this calculation. Load one half of one radial strip at
a time and read the other five patch averages. No nodal stress peaks.
"""

import subprocess
from math import atan2, degrees, hypot
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from model.pixel_11_pro_xl_case import bayonet as old
from model.pixel_11_pro_xl_case.check_supported import solids
from model.pixel_grip import jacket as j
from model.pixel_grip import joint as g
from physical_analysis.backends.mesh import mesh_part, traction_weights
from physical_analysis.backends.structural import runtime_environment
from physical_analysis.backends.worker import iter_dat


def patches(nodes, faces, previous):
    level, lo, hi, half = (old.SEAT, 16.0, 24.42, 12) if previous else (g.SEAT, 16.4, 22.0, 10)
    bins = [[] for _ in range(6)]
    for face in faces:
        if max(abs(nodes[n][2] + level) for n in face[2]) > 1e-5:
            continue
        x, y, _ = np.mean([nodes[n] for n in face[2][:3]], 0)
        r = hypot(x, y)
        if lo <= r < hi and abs(degrees(atan2(y, x))) <= half:
            b = int((r - lo) / (hi - lo) * 3)
            bins[2 * b + (y > 0)].append(face)
    loads = []
    for group in bins:
        weights, area = traction_weights(group, nodes)
        assert area > 4
        loads.append(weights)
    return loads


def elastic(body, clamp, size, previous):
    with TemporaryDirectory() as path:
        root = Path(path)
        part = root / "face.step"
        assert len(body.Solids()) == 1 and body.isValid()
        body.exportStep(str(part))
        nodes, cells, faces, _ = mesh_part(
            part, size, 0, 0, min_size=size * 0.60, curvature_points=10
        )
        loads = patches(nodes, faces, previous)
        fixed = [n for n, (x, y, z) in nodes.items() if abs(hypot(x, y) - clamp) < 1e-4]
        assert len(fixed) > 60
        observed = sorted({n for w in loads for n in w})
        W = np.array([[w.get(n, 0) for n in observed] for w in loads])
        positions = W @ np.array([nodes[n][:2] for n in observed])
        with (root / "face.inp").open("w") as f:

            def line(s):
                print(s, file=f)

            line("*NODE,NSET=N")
            for n, v in nodes.items():
                line(str(n) + "," + ",".join(f"{r:.8f}" for r in v))
            line("*ELEMENT,TYPE=C3D10,ELSET=E")
            for k, v in cells.items():
                line(",".join(map(str, (k, *v))))
            line(
                "*MATERIAL,NAME=PETG\n*ELASTIC\n1500.,0.37\n*SOLID SECTION,ELSET=E,MATERIAL=PETG\n*BOUNDARY"
            )
            for n in fixed:
                line(f"{n},1,3")
            line("*NSET,NSET=P")
            for n in observed:
                line(str(n))
            for w in loads:
                line("*STEP\n*STATIC\n*CLOAD,OP=NEW")
                for n, v in w.items():
                    line(f"{n},3,{v:.11g}")
                line("*NODE PRINT,NSET=P\nU\n*END STEP")
        env = runtime_environment()
        subprocess.run(
            [env["CALCULIX_COMMAND"], "-i", "face"],
            stdout=subprocess.DEVNULL,
            env=env,
            cwd=path,
            check=True,
        )
        columns = []
        for _, fields in iter_dat(root / "face.dat"):
            z = {n: uz for n, _, _, uz in fields["displacements"]}
            columns.append(W @ np.array([z[n] for n in observed]))
    C = np.column_stack(columns)
    assert C.shape == (6, 6) and np.max(abs(C.T - C)) < 1e-6 and np.linalg.eigvalsh(C).min() > 0
    return (C + C.T) / 2, positions


def pairs(wheel, socket, size):
    """Four installed sectors plus a reference opposite the key on the earlier V9."""
    for i, angle in enumerate([g.MOUNT + a for a in g.LUGS] + [old.ANGLES[-1]]):
        previous = i == 4
        if previous:
            lock, _ = solids("bayonet_pair", 1)
            wheel = g.rotate(g.move(lock, old.LOW + 0.5), -old.TURN / 2)
            socket = j.invert(solids("bayonet_trial", 1)[0])
        arc, tip = (16, 24.8) if previous else (14, 22.6)
        left = 50 if previous or i % 2 else 35
        tab = g.sector(14, tip, -arc, arc, -3, 0.5).val()
        shelf = g.sector(14, j.THROAT, -left, 37, -4.5, 0.1).val()
        lug = g.rotate(wheel, -angle).intersect(tab).clean()
        ledge = g.rotate(socket, -angle).intersect(shelf).clean()
        A, x = elastic(lug, 14, size, previous)
        B, y = elastic(ledge, j.THROAT, size, previous)
        offset = np.linalg.norm(x - y, axis=1).max()
        print("Sector, mesh size, largest patch mismatch", angle % 360, size, offset, flush=True)
        assert offset < 0.55
        yield A + B, (x + y) / 2
