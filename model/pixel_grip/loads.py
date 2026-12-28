"""Static scenarios for the positions in hands.mjs, in N and mm.

The skin locations are proposals for contacts that might close. Equilibrium
under a prescribed push says nothing about whether all of them do close.
"""

import json
import subprocess
from math import cos, radians, sin
from pathlib import Path

import numpy as np

from physical_analysis.statics import PointContact, PointLoad, equilibrium


def support(sites, angle, sign, *, gap=0.55, mu=0.25, press=2.0, ratio=0.52, gravity_y=-1):
    """Treat the entire phone as one object. No support from a bench or wrist strap."""
    a = radians(-90 + angle + sign * 16)
    s, c = sin(a), cos(a)
    direction = np.array([-sign * s * ratio, sign * c * ratio, -1.0])
    loads = [
        PointLoad("case", [0, gravity_y, -5], [0, 0, -2.8]),
        PointLoad("case", [22.3 * c, 22.3 * s, 1.75], press * direction),
    ]
    contacts = [PointContact("case", p, n, mu) for p, n, d in sites if d <= gap]
    result = equilibrium(loads, contacts, sides=16)
    if result.status != "possible":
        return result.status
    return sum(float(np.dot(c.normal, f)) for c, f in zip(contacts, result.forces_N, strict=True))


def trial(sites, **options):
    seq = [support(sites, a, sign, **options) for sign in (-1, 1) for a in range(0, 41, 5)]
    values = [t for t in seq if isinstance(t, float)]
    print(
        options,
        "possible",
        len(values),
        "impossible",
        seq.count("impossible"),
        "unresolved",
        seq.count("unresolved"),
        "peak sum",
        max(values, default=None),
    )
    return len(values)


def local_friction(sites, sign, gap, ratio):
    """Least sliding coefficient at a single site for the proposed direction."""
    theta = radians(-90 + sign * 16)
    direction = np.array([-sign * sin(theta) * ratio, sign * cos(theta) * ratio, -1])
    choices = []
    for _, n, d in sites:
        normal = np.dot(direction, n)
        if normal > 0 and d <= gap:
            choices.append(np.linalg.norm(direction - normal * np.asarray(n)) / normal)
    return min(choices, default=None)


def run():
    data = json.loads(subprocess.check_output(["node", Path(__file__).with_suffix(".mjs")]))
    for grip in ("offset", "palm"):
        print(grip)
        sites = data[grip]
        for gap in (0.35, 0.55, 0.75):
            for mu in (0.25, 0.4):
                trial(sites, gap=gap, mu=mu)
        for settings in ({"press": 4}, {"gravity_y": 7}, {"gravity_y": -9}, {"ratio": 0.74}):
            trial(sites, **settings)
    # Same hand relative to the grip. Moving the centre of weight up
    # screens the cost of moving the control down for the camera.
    for d in (0.35, 0.55):
        counts = [trial(data["palm"], gap=d, gravity_y=drop - 1) for drop in (0, 10, 15)]
        print("Control drop 0, 10, 15", counts)
        assert counts[0] == 18
        if d == 0.35:
            assert counts[-1] < counts[0]
    for edge, sign in (("turn", 1), ("reverse", -1)):
        for gap in (0.15, 0.35, 0.55):
            print(edge, gap, [local_friction(data[edge], sign, gap, f) for f in (0.43, 0.52, 0.74)])
    for name in ("pickup", "take", "dial", "mirror", "fixed", "hoop"):
        print(name, "nearest patch", data[name][:1])
    assert min(data[name][0][2] for name in ("dial", "mirror")) > 1.5
    assert data["fixed"][0][2] < 0.25


if __name__ == "__main__":
    run()
