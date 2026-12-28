"""How far will the hood rock on the cup? Compare guide choices in mm, N, MPa.

Use the whole unsupported wall span. Model wall, collar, two sets of
keepers and substitute solid strips at the channels. Clamp the far rings.
Allow all six rigid motions between them. The real latch is represented
by its axial bearing faces rigidly attached to the root. See lap.md for
interpretation. Small displacements, no friction, no pull-off prediction.
"""

import json
import subprocess
import tempfile
from dataclasses import dataclass
from math import ceil, cos, pi, sin
from pathlib import Path

import cup
import numpy as np
from scipy.optimize import minimize
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import splu

w, d, r, t, key, depth, b = (
    cup.W,
    cup.D,
    cup.R,
    cup.WALL,
    cup.KEY,
    cup.RAIL,
    cup.SEAM + cup.SEAT,
)


def prepare(file):
    # Read the symmetric stiffness triangle and the free node.direction map.
    a = np.rint(np.loadtxt(file + ".dof") * 10).astype(int)
    i, j, y = np.loadtxt(file + ".sti").T
    K = coo_matrix(
        (y, (i.astype(int) - 1, j.astype(int) - 1)), shape=(len(a), len(a))
    ).tocsc()
    K = K + K.T - diags(K.diagonal())
    lu = splu(
        K.tocsc(),
        permc_spec="MMD_AT_PLUS_A",
        diag_pivot_thresh=0,
        options={"SymmetricMode": True},
    )
    return (a // 10 - 1) * 3 + a % 10 - 1, lu


def step(p, q, h):
    return np.linspace(p, q, ceil((q - p) / h) + 1)[:-1]


def body(h, lid, band, rim):
    """Prismatic section through the middle. Vary lap on same perimeter lines."""
    ring = []
    x = w / 2 - r
    y = d / 2 - r
    for f in [1, -1]:
        for u in step(-x, x, h):
            ring.append((u * f, -d / 2 * f, 0, f))
        for a in step(0, pi * r / 2, h):
            c = sin(a / r)
            s = -cos(a / r)
            ring.append(((x + r * c) * f, (-y + r * s) * f, -c * f, -s * f))
        for u in step(-y, y, h):
            ring.append((w / 2 * f, u * f, -f, 0))
        for a in step(0, pi * r / 2, h):
            c = cos(a / r)
            s = sin(a / r)
            ring.append(((x + r * c) * f, (y + r * s) * f, -c * f, -s * f))
    n = len(ring)
    ring = np.array(ring)
    if lid:
        zrange = [*step(b, 103, h), *step(103, 121, h), *step(121, 256, h * 1.65), 256]
    else:
        zrange = [
            *step(9, 29, h),
            *step(29, 85, h * 1.2),
            87,
            89,
            *step(91, rim, h),
            rim,
        ]
    ids = {}
    nodes = []
    elements = []

    def index(i, j, k):
        i %= n
        kkey = i, j, k
        if kkey not in ids:
            ids[kkey] = len(ids) + 1
            X, Y, Nx, Ny = ring[i]
            z = zrange[j]
            if lid:
                extra = band * np.interp(z, [89, 114, 117], [1, 1, 0])
                u = [-extra, t, depth][k]
            else:
                u = np.interp(z, [85, 89], [0, t + 0.32]) + [0.0, t, 3.8][k]
            nodes.append([X + u * Nx, Y + u * Ny, z])
        return ids[kkey]

    for j in range(len(zrange) - 1):
        for i in range(n):
            X, Y = (ring[i, :2] + ring[(i + 1) % n, :2]) / 2
            z = (zrange[j] + zrange[j + 1]) * 0.5
            v = abs(X + key * np.sign(Y))
            if lid:
                thick = abs(v - 7.825) < 3.22 and abs(Y) > 29.72 and z < b + 14.0
            else:
                thick = v < 12.5 and abs(Y) > 29.44 and z > (23 if Y < 0 else 81)
            for k in range(1 + int(thick)):
                elements.append(
                    [
                        index(i + a, j + c, k + p)
                        for c in [0, 1]
                        for a, p in [[0, 0], [1, 0], [1, 1], [0, 1]]
                    ]
                )
    return np.array(nodes), elements


def solve_mesh(folder, nodes, els, lid, loads):
    """Use one CCX stiffness assembly for all load directions.
    Condense C=Pᵀ K⁻¹ P. Loads act at patches P and displacements are
    measured through the same patches, preserving virtual work.
    """
    base = Path(folder) / "shell"
    with base.with_suffix(".inp").open("w") as f:

        def line(*a):
            print(*a, sep=",", file=f)

        line("*NODE,NSET=NALL")
        for i, p in enumerate(nodes, 1):
            line(i, *np.round(p, 6))
        line("*ELEMENT,TYPE=C3D8I,ELSET=SHELL")
        for i, e in enumerate(els, 1):
            line(i, *e)
        line(
            "*MATERIAL,NAME=PETG\n*DENSITY\n1.25e-9\n*ELASTIC\n1500,.37\n*SOLID SECTION,ELSET=SHELL,MATERIAL=PETG"
        )
        line("*BOUNDARY")
        for i in np.where(nodes[:, 2] > 255.9 if lid else nodes[:, 2] < 9.01)[0]:
            line(i + 1, 1, 3)
        line("*STEP\n*FREQUENCY,SOLVER=MATRIXSTORAGE\n1\n*END STEP")
    with base.with_suffix(".log").open("w") as f:
        subprocess.run(
            ["ccx", "-i", "shell"], cwd=folder, stdout=f, stderr=f, check=True
        )
    ids, lu = prepare(str(base))
    W = np.zeros((len(ids), len(loads)))
    used = ids < len(nodes) * 3
    W[used, :] = np.array(loads).reshape(len(loads), -1).T[ids[used]]
    C = np.empty((len(loads), len(loads)))
    for i in range(0, len(loads), 12):
        C[:, i : i + 12] = W.T @ lu.solve(W[:, i : i + 12])
    if np.max(abs(C - C.T)) >= 1e-8:
        raise ValueError("Check Maxwell-Betti reciprocity")

    return C


@dataclass
class Load:
    name: str
    p: tuple
    n: tuple
    gap: float

    def B(self):
        return np.r_[self.n, np.cross((np.array(self.p) - [0, 0, 101]) / 30.0, self.n)]


def basis(rim):
    # Normal points into hood at each contact. Middle of lug bears on release.
    cases = []
    # Two contact rows, near the ends of the overlap, 3 samples per quadrant arc.
    for z in [91.2, rim - 2.5]:
        for f in [-1, 1]:
            for x in [-23, -14, -5, 0, 23, 14, 5]:
                if abs(x + f * key) < 12.5:
                    continue
                cases.append(Load("wall", (x, f * 28.5, z), (0, f, 0), 0.32))
            for y in [-9, 0, 9]:
                cases.append(Load("wall", (f * 41.6, y, z), (f, 0, 0), 0.32))
            for s in [-1, 1]:
                for angle in [20, 45, 68]:
                    a = cos(angle * pi / 180)
                    v = sin(angle * pi / 180)
                    cases.append(
                        Load(
                            "wall",
                            (f * (24 + 17.5 * a), s * (11 + 17.5 * v), z),
                            (a * f, v * s, 0),
                            0.32,
                        )
                    )
    for f in [-1, 1]:
        for x in [0, 23, -23]:
            if abs(x + f * key) < 12.5:
                continue
            cases.append(Load("seat", (x, f * 29.36, 89.1), (0, 0, 1), 0.2))
        for y in [-10, 10]:
            cases.append(Load("seat", (42.36 * f, y, 89.1), (0, 0, 1), 0.2))
    # Two opposed slopes. Assume zero draw-in here so the case sees
    # the full axial force but no assistance from the reverse face angle.
    for sign in (-1, 1):
        cases.append(
            Load(
                "shoulder",
                (key + sign * 6.85, -27, 100.0),
                (sign * cup.SLOPE, 0, -1),
                cup.LASH,
            )
        )
    return (
        cases
        + [Load("bite", (x, -27, 99.5), (0, 1, 0), 0) for x in [8.9, 22.6]]
        + [
            Load("throat", (key, -27, 99.5), (1, 0, 0), 0),
            Load("front grip", (-15, -30, 180), (0, 1, 0), 0),
            Load("back grip", (0, 30, 180), (0, -1, 0), 0),
        ]
    )


def forces(nodes, case, lid):
    # Minimum-norm equivalent loads on a nearby patch. Match force and moment.
    p = np.array(case.p)
    n = np.array(case.n)
    if not lid and "grip" in case.name:
        return np.zeros_like(nodes)
    arm = case.name in ("bite", "shoulder", "throat")
    if arm and not lid:
        at = [key, -28.3, 29]
        radii = [10, 4, 4]
    elif arm:
        at = p
        radii = [12 if case.name == "throat" else 3.8, 3.2, 3.5]
    elif "grip" in case.name:
        at = p
        radii = [10, 5, 10]
    else:
        at = p
        radii = [4.25, 4.25, 2.7]
    near = np.all(abs(nodes - at) <= radii, axis=1)
    if not np.any(near):
        raise ValueError(case)
    q = nodes[near] - p
    eye = np.eye(3)
    W = np.concatenate(
        [np.broadcast_to(eye, (len(q), 3, 3)), np.cross(q[:, None], eye)], axis=-1
    ).reshape(-1, 6)
    target = np.r_[n, np.zeros(3)]
    result = np.linalg.lstsq(W.T, target, rcond=None)[0]
    if np.max(abs(W.T @ result - target)) >= 1e-6:
        raise ValueError(f"Check force and moment for {case}")
    load = np.zeros_like(nodes)
    load[near] = result.reshape(-1, 3)
    return load


def matrix(h, rim, lid, band=0):
    nodes, els = body(h, lid, band, rim)
    loads = [forces(nodes, c, lid) for c in basis(rim)]
    with tempfile.TemporaryDirectory() as folder:
        return solve_mesh(folder, nodes, els, lid, loads)


def loaded(C, rim, play, xy=(0, 0), pull=4.1, pad=0, side=0, E=1500):
    """Minimise complementary energy subject to force and moment balance.
    Positive multipliers press, releasing an unloaded guide. Recover the
    six motions as equality multipliers and check gaps and equilibrium.
    """
    C = C * 1500 / E
    cases = basis(rim)
    B = np.array([p.B() for p in cases])
    n = len(C) - 5
    gap = np.array([play if p.name == "wall" else p.gap for p in cases[:n]])
    F = Load("top", (*xy, 245), (0, side, pull), 0).B()
    M = B[:n]
    p0 = np.r_[np.zeros(len(C) - 2), pad, pad]
    q = gap + (C @ p0)[:n]
    K = C[:n, :n]

    def objective(v):
        return 0.5 * v @ (K @ v) + q @ v, K @ v + q

    cons = {"type": "eq", "fun": lambda v: v @ M + F, "jac": lambda v: M.T}
    ans = minimize(
        objective,
        np.zeros(n),
        method="SLSQP",
        jac=True,
        bounds=[(0, None)] * n,
        constraints=[cons],
        options={"ftol": 1.0e-10, "maxiter": 300},
    )
    if not ans.success:
        raise ValueError(ans.message)
    v = ans.x
    # Rotations scaled by 30 mm in B() for numerical conditioning.
    motion = -ans.multipliers
    p0[:n] = v
    delta = C @ p0 + B @ motion
    free = gap + delta[:n]
    if (
        np.max(abs(free) * v) > 0.0002
        or min(free) < -0.0002
        or np.max(abs(v @ M + F)) > 1.0e-6
    ):
        raise ValueError("Check complementarity or equilibrium")
    return {
        "rock_deg": round(float(np.linalg.norm(motion[3:5])) * 180 / pi / 30.0, 3),
        "wall_change_mm": [round(float(d), 3) for d in delta[n : n + 2]],
        "reaction_N": round(float(sum(v[:-2])), 2),
        "shoulders_N": [round(float(f), 2) for f in v[-2:]],
    }


def trials(h, rim, band=0):
    C = matrix(h, rim, True, band) + matrix(h, rim, False)
    for play in [0.32, 0.22] if not band else [0.32]:
        result = {
            "mesh_mm": h,
            "overlap_mm": rim - 89,
            "band_mm": band,
            "play_mm": play,
        }
        for k, kw in [
            ("centre", {}),
            ("edge", {"xy": (-16, 22), "pull": 8}),
            ("pull", {"pull": 16}),
            ("peel", {"side": -2}),
            ("grip", {"pad": 8}),
            ("soft", {"E": 900, "side": -2}),
        ]:
            result[k] = loaded(C, rim, play, **kw)
        result["grip_alone_mm"] = np.round(C[-5:-3, -2:].sum(axis=1) * 10, 3).tolist()
        yield result


def main():
    rows = []
    for h in (3.0, 2.0):
        for rim, band in [(114, 0.0), (114, 0.8), (119, 0.0)]:
            study = list(trials(h, rim, band))
            rows.extend(study)
            for record in study:
                print(h, rim, band, record["play_mm"], record["centre"], flush=True)
    Path(__file__).with_name("lap.json").write_text(json.dumps(rows, indent=2) + "\n")


if __name__ == "__main__":
    main()
