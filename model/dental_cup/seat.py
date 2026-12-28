"""One curved TPU finger under a rigid surface. Linear sensitivity, mm/N/MPa."""

import subprocess
import tempfile
from itertools import pairwise
from math import ceil, radians
from pathlib import Path

import numpy as np
from boot import ARC, HANDLE, SILL, TUBE
from lap import prepare, step
from scipy.optimize import nnls


def petal(section, degrees, h):
    """Structured bricks following the actual r,z section, omitting the lip round."""
    zs, ri, ro = np.array(section).T
    levels = list(np.concatenate([step(x, y, h) for x, y in pairwise(zs)])) + [zs[-1]]
    div = ceil(radians(degrees) * 16 / h)
    wall = max(3, ceil(1.7 / h))
    nodes = []
    elems = []
    surface = []
    stride = (div + 1) * (wall + 1)
    for k, z in enumerate(levels):
        inner = np.interp(z, zs, ri)
        outer = np.interp(z, zs, ro)
        for j, a in enumerate(np.linspace(-radians(degrees) / 2, radians(degrees) / 2, div + 1)):
            surface.append((len(nodes), inner, np.cos(a), np.sin(a)))
            for i, r in enumerate(np.linspace(inner, outer, wall + 1)):
                if k and i and j:
                    n = len(nodes) + 1
                    face = [n - wall - 2, n - wall - 1, n, n - 1]
                    elems.append([t - stride for t in face] + face)
                nodes.append((r * np.cos(a), r * np.sin(a), z))
    return np.array(nodes), elems, np.array(surface)


def flexibility(nodes, elements, surface, radii=(14.75, 15, 15.5, 16), count=6):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "seat"
        with path.with_suffix(".inp").open("w") as f:

            def line(*v):
                print(*v, sep=",", file=f)

            line("*NODE,NSET=All")
            for i, p in enumerate(nodes, 1):
                line(i, *np.round(p, 6))
            line("*ELEMENT,TYPE=C3D8I,ELSET=F")
            for i, e in enumerate(elements, 1):
                line(i, *e)
            line(
                "*MATERIAL,NAME=TPU\n*DENSITY\n1.2e-9\n*ELASTIC\n26,.465\n*SOLID SECTION,ELSET=F,MATERIAL=TPU"
            )
            line("*BOUNDARY")
            for i in np.where(nodes[:, 2] < 0.001)[0]:
                line(i + 1, 1, 3)
            line("*STEP\n*FREQUENCY,SOLVER=MATRIXSTORAGE\n1\n*END STEP")
        with path.with_suffix(".log").open("w") as f:
            subprocess.run(["ccx", "-i", "seat"], cwd=d, stdout=f, stderr=f, check=True)
        ids, lu = prepare(str(path))
    n, r, c, s = surface.T
    z = nodes[n.astype(int), 2]
    selected = np.where((r <= r.min() + 0.05) & (z > 0))[0]
    # The crest carries load against a cylinder. Check the root and adjoining
    # taper afterwards. Resolve more nodes if another row would cut the cap.
    for _ in range(6):
        ni = n[selected].astype(int)
        W = np.zeros((len(nodes) * 3, len(ni)))
        W[ni * 3, np.arange(len(ni))] = c[selected]
        W[ni * 3 + 1, np.arange(len(ni))] = s[selected]
        used = ids < len(W)
        B = np.zeros((len(ids), len(ni)))
        B[used] = W[ids[used]]
        V = np.empty_like(B)
        for k in range(0, len(ni), 10):
            V[:, k : k + 10] = lu.solve(B[:, k : k + 10])
        C = B.T @ V
        assert np.max(abs(C - C.T)) < 1e-7
        responses = []
        extra = set()
        L = np.linalg.cholesky(C)
        for radius in radii:
            profile = radius(z) if callable(radius) else np.full_like(r, radius)
            if np.any(profile[z == 0] >= r[z == 0]):
                responses.append([np.nan, np.nan])  # cannot enter at root
                continue
            if np.all(profile <= r):
                responses.append([0.0, 0.0])
                continue
            rhs = profile[selected] - r[selected]
            # Unilateral radial contact. Cholesky turns the convex
            # complementary energy minimum into nonnegative least squares.
            f, _ = nnls(L.T, np.linalg.solve(L, rhs))
            assert np.max(np.abs(np.minimum(C @ f - rhs, f))) < 1e-5
            shift = np.zeros(len(W))
            shift[ids[used]] = V[used] @ f
            delta = np.sum(
                (shift.reshape(-1, 3)[n.astype(int), :2] * np.stack([c, s], axis=1)), axis=1
            )
            extra.update(np.where((r + delta < profile - 1e-4) & (z > 0))[0])
            responses.append([sum(f) * count, max(delta)])

        if not extra:
            return np.array(responses)
        selected = np.unique(np.r_[selected, sorted(extra)])
    raise ValueError("Contact unresolved")


def tube(width, cap, height, lift):
    """Rigid round envelope. Shift the shoulder up as the tube comes out."""
    r, top = cap / 2, width / 2

    def profile(z):
        return np.interp(
            z + SILL - lift,
            [
                -50,
                -0.01,
                0,
                0.6,
                1.5,
                height - 2,
                height - 1,
                height,
                height + 1,
                height + 4,
                height + 7,
                80,
            ],
            [0, 0, r - 1.6, r - 0.3, r, r, r - 0.4, r - 1.6, r - 1, top - 1.1, top, top],
        )

    return profile


def shoulder_grip():
    sizes = [
        (40, 30, 21),
        (35, 30, 21),
        (37, 30, 21),
        (40, 30, 16),
        (40, 30, 24),
        (40, 32, 21),
        (41, 32, 16),
    ]
    lifts = np.arange(0, 35, 0.5)
    radii = [tube(*item, d) for item in sizes for d in lifts]
    for h in [1.12, 0.88]:
        result = flexibility(*petal(TUBE, ARC, h), radii, 4)
        print(
            "Shoulder",
            h,
            "tube width, cap diameter and height mm, peak N, tip mm, last loaded lift mm",
        )
        for item, case in zip(sizes, result.reshape(len(sizes), -1, 2)):
            assert np.isfinite(case).all()
            print(item, np.max(case, axis=0).round(3), np.max(lifts[case[:, 0] > 0.01], initial=0))
        print("Full tube at whole mm lifts 0–10, force N, tip mm")
        print(result[:21:2].round(3), flush=True)


if __name__ == "__main__":
    shoulder_grip()
    previous = [(0, 16.85, 18.55), (10.8, 14.45, 16.15), (11.8, 14.45, 16.15), (16.6, 18.4, 20.1)]
    initial = [(0, 15.77, 17.87), (8.5, 14.55, 16.65), (10, 14.55, 16.65), (15, 19, 21)]
    short = [(0, 15.85, 17.85), (16, 13.55, 15.45), (17.8, 13.55, 15.45), (21.8, 15.95, 17.55)]
    for name, p, angle, count in [
        ("initial cap", initial, 45, 6),
        ("previous cap", previous, 45, 6),
        ("four wide", short, 80, 4),
        ("handle", HANDLE, 50, 6),
    ]:
        cap = angle == 45
        radii = [14.75, 15, 15.5, 16] if cap else [13.5, 14, 15, 15.35]
        for h in [0.94, 0.67] if cap else [1.12, 0.88]:
            nodes, els, face = petal(p, angle, h)
            result = flexibility(nodes, els, face, radii, count)
            print(name, h, "diameter mm, radial force N, lip shift mm")
            print(np.c_[np.array(radii) * 2, result].round(3), flush=True)
