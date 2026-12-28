"""Estimate opening and closing effort at the actual section, mm / N / MPa.

Use positive Y into the case, Z towards the top. One beam, symmetric
shoulders. See release.md for the contact assumptions and exclusions.
"""

import json
import subprocess
from pathlib import Path

import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import brentq

import cup

ORIGIN = np.array([cup.KEY, -cup.D / 2, 0])
DZ = 0.2
Z = np.arange(cup.ROOT + 0.5 * DZ, cup.TIP, DZ)
EDGES = Z + 0.5 * DZ


def section(tri, z):
    # Intersect the oriented closed surface with a horizontal plane.
    a = tri.reshape(-1, 3)
    b = np.roll(tri, 1, 1).reshape(-1, 3)
    idx = (a[:, 2] <= z) ^ (b[:, 2] <= z)
    a = a[idx]
    b = b[idx]
    p = a + (z - a[:, 2:]) * (b - a) / (b[:, 2:] - a[:, 2:])
    p = p.reshape(-1, 2, 3)
    rev = a[::2, 2] < z
    p[rev] = p[rev, ::-1, :]
    x = p[:, :, 0]
    y = p[:, :, 1]
    area = 0.5 * (x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0])
    c = sum(area * y.sum(axis=1)) / (3 * area.sum())
    I = sum(area * ((y * y).sum(axis=1) + y[:, 0] * y[:, 1])) / 6 - c * c * area.sum()
    return abs(area.sum()), c, abs(I), y.min(), y.max(), np.ptp(x)


def load_leaf():
    points, faces = cup.latch().val().tessellate(0.028, 0.12)
    out = np.array([v.toTuple() for v in points]) - ORIGIN
    return out, out[np.array(faces)]


PTS, TRI = load_leaf()
A, C, I, Y0, Y1, W = np.array([section(TRI, h) for h in Z]).T
T = Y1 - Y0
J = T**3 * W / 3 * (1 - 0.63 * T / W)
# Catch begins at x = JAW and ends at EAR. The outer corners at y=FACE
# bound engagement even if the contact moves to one end of the V.
X = np.array([-cup.EAR, -cup.JAW, cup.JAW, cup.EAR])
TOE = np.stack((X, np.full_like(X, cup.FACE), cup.FORK + cup.SLOPE * (abs(X) - cup.STEM)), axis=1)


def bend(P, E=1500, h=cup.PRESS, F=0, Fy=0, yo=2.92, zl=99, ex=0, infill=0.90):
    # Stepped Euler-Bernoulli beam. Rotation increments from the local moment.
    # A tensile pull F also straightens the arm. For the rotations at the
    # ends of each cell, add F*dz to the angular stiffness below the load.
    M = np.maximum(h - Z, 0) * P + np.maximum(zl - Z, 0) * Fy + (C - yo) * F * (Z < zl)
    k = I * infill * E / DZ
    adj = np.r_[-k[1:], 0]
    L = np.vstack([np.r_[0, adj[:-1]], k - adj + F * DZ * (EDGES <= zl), adj])
    angles = solve_banded((1, 1), L, M - np.r_[M[1:], 0])
    dtheta = np.diff(angles, prepend=0)
    theta = angles - 0.5 * dtheta
    extension = (Z < zl) * F / (A * infill * E)
    dr = np.cumsum(C * dtheta + (extension - 0.5 * theta**2) * DZ)
    u = np.cumsum(theta * DZ)
    twist = np.cumsum((Z <= h) * DZ * P * ex * 2.74 / (infill * E * J))

    def move(v):
        x, y, s = v.T

        def at(a):
            return np.interp(s, EDGES, a, left=0)

        phi = at(twist)
        q = at(angles)
        yc = y - at(C)
        return np.stack(
            (x - phi * yc, y + at(u) + x * phi + yc * (np.cos(q) - 1), s + at(dr) - y * np.sin(q)),
            axis=1,
        )

    strain = np.max(abs(dtheta / DZ) * np.maximum(abs(C - Y0), abs(Y1 - C)) + abs(extension))
    return move, strain


def drag(mu):
    # Symmetric pair of sloping shoulders. Withdraw against the normal
    # component and friction along a face with the given draw-in.
    t = mu * np.sqrt(1 + cup.SLOPE**2 / (1 + cup.RAKE**2))
    return (cup.RAKE + t) / (1.0 - cup.RAKE * t)


def assess(P, E=1500, h=cup.PRESS, F=0, mu=0.30, ex=0):
    move, strain = bend(P, E, h, F, -drag(mu) * F, ex=ex)
    radial = min(move(TOE)[:, 1]) - cup.RAIL
    pad = move(np.array([[ex, -0.49, h]]))[0]
    moved = move(PTS)
    x, y, z = moved[moved[:, 2] > 38].T
    # Inside centre of the shroud. Check corners separately with the meshes.
    back = min(np.interp(z, [cup.ROOT, 78, 86, 112], [6.05, 6.88, 8.62, 11.55]) - y)
    return np.array([radial, back, pad[1] + 0.49, strain * 100, min(11.65 - abs(x))])


def case(target=0.75, **kw):
    def one(p):
        return assess(p, **kw)

    p = brentq(lambda p: one(p)[0] - target, 0, 65)
    stop = brentq(lambda p: one(p)[1], 0, 65)
    return np.r_[p, one(p), stop, one(stop)[:4:2], one(stop)[3]]


def retention(E, F, ratio):
    # Force through the edge nearest the outer face. Negative means draw-in.
    move, strain = bend(0, E=E, F=F, Fy=ratio * F, yo=cup.FACE)
    tip = move(TOE)
    delta = max(tip[:, 1]) - cup.FACE
    # An outward deflection over 0.67 meets the hood. Stop interpreting
    # a free-beam result there.
    wall = move(np.array([[0, cup.FACE, 105.4]]))[0, 1] - cup.WALL
    return np.array([delta, cup.RAIL - cup.FACE - delta, wall, strain * 100])


def squeeze(E, h, p):
    """Estimate the effect of squeezing harder after meeting the guard.

    Small-deflection centre line, rigid guard, smooth contact. C maps
    transverse force to transverse displacement at the pad and stations.
    """
    hits = np.where(Z > 38)[0]
    axis = Z[hits]
    stop = np.interp(axis, [cup.ROOT, 78, 86, 112], [6.05, 6.88, 8.62, 11.55]) - Y1[hits]
    arm = np.maximum(np.r_[h, axis][:, None] - Z, 0)
    response = (arm * (DZ / (I * E * 0.9))) @ arm.T
    d = response[1:, 0] * p - stop
    indices = []
    force = np.zeros_like(d)
    for _ in range(500):
        v = d - response[1:, 1:] @ force
        if np.min(force) < -1e-8:
            indices.remove(int(np.argmin(force)))
        elif max(v) > 1e-7:
            indices.append(int(np.argmax(v)))
        else:
            break
        force[:] = 0
        force[indices] = np.linalg.solve(response[1:, 1:][np.ix_(indices, indices)], d[indices])
    else:
        raise ValueError("Check guard contact")
    assert abs(force @ v) < 1e-5
    f = np.r_[p, -force]
    curvature = f @ arm / (I * E * 0.9)
    strain = np.max(abs(curvature) * np.maximum(abs(C - Y0), abs(Y1 - C)))
    return np.array([force.sum(), response[0] @ f, strain * 100])


def replay():
    # Coordinates on the flat through the right shoulder in the Pages detail.
    x = 6
    z = cup.FORK + cup.SLOPE * (x - cup.STEM)
    section = np.array(
        [
            [x, cup.FACE, z],
            [x, cup.BACK, z + 0.11 * 3.2],
            [x, cup.FACE, 105.4],
            [x, cup.BACK, 105.6],
        ]
    )
    for p, f in [(0, 0), (6, 0), (6, 2), (6, 4)]:
        m = bend(p, h=66, ex=2.7, F=f, Fy=-f * drag(0.3))[0](section)
        print(
            "press, pull, press for 0.75 spare, yz vertices",
            p,
            f,
            round(case(F=f, h=66, ex=2.7)[0], 2),
            m[:, 1:].round(3).tolist(),
        )


def sweep():
    path = Path(__file__).resolve().parents[2] / "docs" / "objects" / "dental-cup.json"
    points = np.array(json.loads(path.read_text())["leaf"][0]).reshape(-1, 3) / 100 - ORIGIN
    data = []
    for h, ex in [(69, 0), (66, 2.7), (60, 5), (77, 6), (60, -6)]:
        p = case(h=h, ex=ex)[0]
        rows = []
        for q in np.linspace(0, p, 11):
            vertices = bend(q, h=h, ex=ex)[0](points) + ORIGIN
            rows.append(vertices.round(5).tolist())
        data.append({"h": h, "ex": ex, "rows": rows})
    subprocess.run(
        ["node", Path(__file__).with_name("stroke.mjs")],
        input=json.dumps(data),
        text=True,
        check=True,
    )


def main():
    np.set_printoptions(precision=3, suppress=True)
    mid = np.argmin(abs(Z - 40))
    # Two 1.05 mm rounds soften the flat face.
    area = 20.8 * cup.SPRING - 2 * 1.05**2 * (1 - np.pi / 4)
    assert abs(A[mid] - area) < 0.01
    print("Below the pad, area and I", round(A[mid], 2), round(I[mid], 2))
    print("press, spare, guard, travel, strain %, side, stop N & spare / travel / strain %")
    for kw in [
        {},
        {"h": 66, "ex": 2.7},
        {"h": 60, "ex": 5},
        {"h": 77, "ex": -6},
        {"E": 900},
        {"E": 2100, "h": 60, "ex": 5},
        {"F": 2},
        {"F": 4},
        {"F": 8},
        {"F": 4, "mu": 0.5, "ex": 5, "E": 900},
    ]:
        print(kw, case(**kw))
    print("guard reaction, total travel, strain % at 11 and 20 N")
    for e in [900, 1500]:
        for h in [60, 69, 77]:
            print(e, h, squeeze(e, h, 11), squeeze(e, h, 20))
    print("pull: drift, remaining overlap, wall gap (negative = outside free model), strain %")
    for ratio in [-cup.RAKE, 0, 0.03, 0.06]:
        for e, f in [(1500, 4.1), (1500, 16), (900, 16)]:
            print(ratio, e, f, retention(e, f, ratio))
    # Late point on the nose ramp at z=105.4. Impose lateral travel
    # at this height before attempting an automatic snap.
    m = (4.91 - cup.FACE) / (cup.TIP - 105.4)
    for mu in [0.2, 0.4, 0.6]:
        p = brentq(
            lambda f: bend(f, h=105.4)[0](np.array([[0, cup.FACE, 105.4]]))[0, 1] - cup.RAIL, 0, 8
        )
        print("ramp", mu, "lateral", round(p, 2), "axial", round(p * (m + mu) / (1 - m * mu), 2))


if __name__ == "__main__":
    main()
    replay()
    sweep()
