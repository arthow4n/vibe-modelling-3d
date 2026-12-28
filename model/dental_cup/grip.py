"""Check whether forces on the near surfaces can support the proposed lifts."""

import json
import subprocess
from pathlib import Path

import numpy as np

from physical_analysis.statics import PointContact, PointLoad, equilibrium

ROOT = Path(__file__).parent
LOCATIONS = json.loads(subprocess.check_output(["node", ROOT / "grip.mjs"]))
# Contact against low ridge. Approximate a distributed thumb by its centre.
BUTTON = (18.6, -29.1, 66.0)
N = (0, 1, 0)


def trial(part, t, point, weight, angle=0):
    a = np.deg2rad(angle)
    force = (0, weight * np.sin(a), -weight * np.cos(a))
    loads = [PointLoad("part", point, force)]
    results = []
    for mu in [0.2, 0.3, 0.4, 0.55, 0.75]:
        contacts = [PointContact("part", p, n, mu) for p, n, d in LOCATIONS[part] if d <= t]
        if part == "cup":
            contacts.insert(0, PointContact("part", BUTTON, N, mu))
        b = equilibrium(loads, contacts)
        if b.status == "possible":
            pressure = sum(np.dot(c.normal, f) for c, f in zip(contacts, b.forces_N))
            # Compare the thumb reaction with the beam estimate separately.
            results.append(round(b.forces_N[0][1] if part == "cup" else pressure / 2, 2))
        else:
            results.append(b.status)
    print(part, t, weight, angle, "degrees", len(contacts), "sites", *results)


def pinch():
    # Opposite the pad on the far face. Can one add a squeeze without
    # disturbing balance? Check the required shear to compression ratio
    # for equal and opposite collinear forces.
    efforts = []
    for p, n, d in LOCATIONS["cup"]:
        if d > 0.65:
            continue
        line = np.array(p) - BUTTON
        line /= np.linalg.norm(line)
        # The index lies on a round. Check both local force cones.
        cos_min = min(line @ N, -line @ n)
        if cos_min > 0:
            efforts.append((np.sqrt(1 - cos_min**2) / cos_min, p))
    ratio, p = min(efforts)
    print("Opposite", np.round(p, 2), "mu for pinch", round(ratio, 3))
    assert ratio < 0.2


if __name__ == "__main__":
    pinch()
    for gap in (0.65, 0.90, 1.20):
        for deg in (0, -30, 30):
            trial("cup", gap, (2, 1, 100), 4.2, deg)
        trial("hood", gap, (0, 0, 177), 1.6)
        trial("handle", gap, (20.4, 5.6, 95), 1.35)
        trial("paste", gap, (-18.3, -1.65, 148), 4.0)
