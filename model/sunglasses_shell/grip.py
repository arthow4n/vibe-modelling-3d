"""Static scenarios for the illustrated contacts. Distances in mm and forces in N.

Use Node and ./execute.py --isolated model/sunglasses_shell/grip.py
Rigid, ideal axles. No opening resistance except the stated catch force.
"""

import json
import subprocess
from functools import cache
from math import cos, radians, sin
from pathlib import Path

import numpy as np

from physical_analysis.statics import PointContact, PointLoad, equilibrium

AXIS = np.array([0, 45.8, 34.5])
# STEP volumes with 1.22 PETG, 1.2 TPU, rounded up. Contents are hypothetical.
BASE = [-1, -1.4, 11.9]
LID = [1, -2.6, 57]
FRAME = [0, -8, 32]


def direction(a=0, b=0):
    v = np.array([sin(radians(a)), sin(radians(b)), -1])
    return v / np.linalg.norm(v)


def loading(deg, catch, one=False, weight=0.4, tilt=(0, 0)):
    # The arm supplies no moment about the free hinge axis. At the stop the
    # two halves are treated as one rigid body to isolate support in one hand.
    c, s = cos(radians(deg)), sin(radians(deg))
    turn = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    gravity = direction(*tilt)
    axis = AXIS + [0, 0, 0.24 * min(1, deg / 80)]
    parts = ["base", "base" if one else "lid"]
    loads = [
        PointLoad(parts[0], BASE, 1.43 * gravity),
        PointLoad(parts[0], FRAME, weight * gravity),
        PointLoad(parts[1], axis + turn @ (LID - AXIS), 1.43 * gravity),
    ]
    if not one and catch:
        for body, sign in zip(parts, [1, -1], strict=True):
            loads.append(PointLoad(body, [0, -42.75, 30.6], [0, 0, catch * sign]))
    return turn, axis, loads


def bearings():
    for x in (-49, 49):
        for normal in np.vstack((np.eye(3), -np.eye(3))):
            if x < 0 or normal[0] == 0:
                yield PointContact("base", AXIS + [x, 0, 0], normal, 0, other="lid")


@cache
def sites():
    return json.loads(subprocess.check_output(["node", Path(__file__).with_suffix(".mjs")]))


def effort(
    deg=0, gap=0.9, mu=0.4, catch=0, lower="lower", end=False, one=False, weight=0.4, tilt=(0, 0)
):
    turn, axis, loads = loading(deg, catch, one, weight, tilt)
    groups = []
    contacts = []
    for p, n, d, thumb in sites()[lower]:
        if d <= gap:
            groups.append(thumb)
            contacts.append(PointContact("base", p, n, mu))
    if not one:
        for p, n, d, thumb in sites()["end"] if end else sites()["guide"][str(deg)]:
            if d <= gap:
                groups.append(2 + thumb)
                contacts.append(PointContact("lid", axis + turn @ (p - AXIS), turn @ n, mu))
        contacts.extend(bearings())

    balance = equilibrium(loads, contacts, sides=12)
    if balance.status != "possible":
        return balance.status
    # Sum magnitudes separately at each thumb and each rest of hand.
    totals = np.zeros(4)
    for i, group in enumerate(groups):
        totals[group] += np.linalg.norm(balance.forces_N[i])
    return round(float(max(totals)), 2)


def lift(where, gap, mu):
    load = PointLoad("frame", FRAME, [0, 0, -0.4])
    contacts = [PointContact("frame", p, n, mu) for p, n, d in sites()[where] if d <= gap]
    result = equilibrium([load], contacts, sides=12)
    if result.status != "possible":
        return result.status
    squeeze = sum(np.dot(c.normal, f) for c, f in zip(contacts, result.forces_N, strict=True))
    return round(float(squeeze / 2), 2)


if __name__ == "__main__":
    for gap, mu in [(0.55, 0.4), (0.9, 0.25), (0.9, 0.4), (0.9, 0.6), (1.25, 0.4)]:
        print("End and over lid", gap, mu, *(effort(0, gap, mu, 10.32, end=e) for e in [True, False]))
    for deg in sorted(map(float, sites()["guide"])):
        angle = deg if deg % 1 else int(deg)
        peak = 10.32 if deg < 4 else 0
        row = [effort(angle, mu=f, catch=peak) for f in [0.25, 0.4, 0.6]]
        if row[1] in ("impossible", "unresolved"):
            raise RuntimeError(f"No support in the middle scenario at {angle} degrees")
        print("Guide", angle, *row)
    for grip in ["short", "lower"]:
        print("Open", grip, *(effort(87, g, lower=grip, one=True) for g in [0.65, 0.9, 1.15]))
    for tilt in [(0, 0), (0, 10), (0, -10), (10, 0), (-10, 0)]:
        print(
            "Loaded and empty", tilt, *(effort(87, one=True, tilt=tilt, weight=w) for w in [0.4, 0])
        )
    for where in ["corner", "rim"]:
        for gap in (0.65, 0.9, 1.25):
            print("Pick up", where, gap, *(lift(where, gap, f) for f in [0.25, 0.4, 0.6]))
