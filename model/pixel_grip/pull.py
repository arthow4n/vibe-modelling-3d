"""When does the opposite lug come off its seat? mm, N and radians.

./execute.py --isolated model/pixel_grip/pull.py [--fine]
Complementary energy with compression-only supports under the feet and
on the runner. Separate rigid STEP counterexample at the end. See pull.md.
"""

import sys
from math import cos, degrees, radians, sin

import numpy as np
from scipy.linalg import block_diag
from scipy.optimize import minimize

from model.pixel_grip import joint as g
from model.pixel_grip.check import separate
from model.pixel_grip.lug import pairs


def rot(a):
    t = radians(a)
    return np.array([[cos(t), sin(t)], [-sin(t), cos(t)]])


def support(C, B, gaps, load):
    """f >= 0. B.T @ f balances axial force and moments. Positive gaps open."""

    def energy(f):
        y = C @ f
        return (0.5 * y + gaps) @ f, y + gaps

    equilibrium = {"type": "eq", "fun": lambda f: B.T @ f - load, "jac": lambda f: B.T}
    sol = minimize(
        energy,
        np.zeros(len(C)),
        method="SLSQP",
        jac=True,
        bounds=[(0, None)] * len(C),
        constraints=equilibrium,
        options={"ftol": 1e-10, "maxiter": 300},
    )
    f = sol.x
    active = f > 3e-4
    u, _, rank, _ = np.linalg.lstsq(B[active], (C @ f + gaps)[active], rcond=None)
    gap = C @ f + gaps - B @ u
    assert rank == len(load) and np.max(np.abs(B.T @ f - load)) < 1e-6
    assert min(f) > -1e-7 and min(gap) > -4e-5 and abs(f @ gap) < 0.00025
    return f, u


def compare(pair, previous):
    # Same force, slope and two PETG parts in each local calculation.
    C, xy = pair
    x = xy[:, 0]
    root, width = (15.6, 28) if previous else (g.RIM, g.ARC)
    for total, slope in [(1, 0), (2, 0.022), (8, 0.022)]:
        f, _ = support(C, np.ones((6, 1)), -slope * (x - x.mean()), [total])
        stress = 6 * (f @ (x - root)) / (root * radians(width) * 1.2**2)
        print(
            total,
            "N, mean closure mm, nominal bending MPa",
            round(f @ C @ f / total, 4),
            round(stress, 2),
        )


def fixture(data, stiffness, foot):
    # Positive axial load bears on the lugs. The opposite edge of the
    # runner can push down on the receiver once the 1 mm slack is gone.
    xy = np.vstack([p @ rot(a + g.MOUNT) for (_, p), a in zip(data, g.LUGS, strict=True)])
    rim = 25.65 * np.array([rot(i)[0] for i in range(0, 360, 15)])
    points = np.vstack([xy, rim])
    B = np.c_[np.ones(len(points)), points]
    B[len(xy) :] *= -1
    C = block_diag(*(A for A, _ in data), foot * np.eye(len(rim))) * 1500 / stiffness
    arms = np.array([p[:, 0] - g.RIM for _, p in data])
    return C, B, arms


def pull(C, B, arms, load, height, inclination, phi, errors):
    # Resolve the sideways component along the axle. React it at Z=-1.05.
    # No torque credit from the swivel. Its yaw angle phi is sampled.
    dz = height + 1.05
    p, q = load * rot(inclination)[0]
    generalized = np.r_[p, np.array([-q * dz, p * g.OFFSET]) @ rot(phi)]
    initial = np.r_[np.repeat(errors, 6), np.ones(len(B) - 24) * (g.RUN - g.LOCK)]
    f, u = support(C, B, initial, generalized)
    patches = f[:24].reshape(4, -1)
    moment = (patches * arms).sum(1)
    # Nominal strip stress, not a local fillet or layer strength.
    bending = 6 * max(moment) / (g.RIM * radians(g.ARC) * g.LEG**2)
    leading_edge = np.array([[r, 0] @ rot(g.MOUNT + g.LUGS[0] + g.ARC / 2) for r in (16.4, 22)])
    press = -(u[0] + leading_edge @ u[1:]) + errors[0]
    return max(patches.sum(1)), bending, min(press), degrees(np.hypot(*u[1:]))


def tilted(key, wheel, socket, disc):
    # Pose the key and dial together. Only the dial then rotates.
    def place(item, angle):
        pivot = (*g.quarter.polar(1, -20), -1.05)
        tilted = g.rotate(item, angle).rotate((0, 0, -1.05), pivot, degrees(0.0204))
        return g.move(tilted, -0.46)

    key = place(key, 0)
    assert key.distance(socket) > 0.15 and key.distance(disc) > 0.4
    for angle in [0, 5.75, 7, 9]:
        part = place(wheel, angle)
        assert part.distance(disc) > 0.25 and part.intersect(key).Volume() < 1e-6
        if angle < 6:
            assert part.distance(socket) > 0.005
            continue
        hits = part.intersect(socket).Solids()
        y = max(p.Center().y for p in hits)
        print(
            "Tilt, turn, interference mm³, highest Y",
            0.0204,
            angle,
            sum(p.Volume() for p in hits),
            y,
        )
        assert y > 19 and all(p.Center().y > 0 for p in hits)


def run():
    _, _, key, control, socket, disc = separate()
    wheel = g.move(control, -g.LOCK)
    data = list(pairs(wheel, socket, 0.72 if "--fine" in sys.argv else 0.95))
    for i, pair in enumerate(data):
        print("Local pair", i)
        compare(pair, i == 4)
    for E, errors, foot in [
        (1500, (0,) * 4, 0.006),
        (900, (0, 0.10, 0, 0.1), 0.012),
        (2100, (0.1, 0, 0.1, 0), 0.002),
    ]:
        rig = fixture(data[:4], E, foot)
        print("MPa, errors mm, foot mm/N at 1500 MPa", E, errors, foot, flush=True)
        for load, h in [(2.8, 22.25), (10, 22.25), (10, 36.0)]:
            for angle in [0, 20, 45, 75, 90]:
                rows = [pull(*rig, load, h, angle, a, errors) for a in range(0, 360, 15)]
                peak = np.max(rows, axis=0)
                print(load, h, angle, "peak N, MPa, press mm, tilt deg", peak.round(3), flush=True)
                if angle == 0:
                    assert peak[2] < 0.2
                if angle == 45 and h < 23:
                    assert peak[2] > 0.6
    tilted(g.move(key, -g.LOCK), wheel, socket, disc)


if __name__ == "__main__":
    run()
