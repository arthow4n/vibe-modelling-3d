"""How much pressure would even ideal load spreading need at the two lips?"""

import json
import subprocess
from pathlib import Path

import numpy as np
from grip import AXIS, bearings, loading

from physical_analysis.statics import PointContact, equilibrium


def sites(samples, gap, cell):
    # Combine only nearby areas with similar normals. Keep their sum and
    # centre, so a fine cluster of triangles gets no extra leverage.
    p, n, d, areas = (np.array(group) for group in zip(*samples, strict=True))
    use = d < gap
    w = areas[use]
    key = np.round(np.column_stack((p[use] / cell, n[use] * 7)))
    _, ids = np.unique(key, axis=0, return_inverse=True)
    total = np.bincount(ids, weights=w)
    for_pts = np.column_stack((p[use], n[use]))
    data = np.column_stack([np.bincount(ids, weights=w * v) / total for v in for_pts.T])
    for row, area in zip(data, total, strict=True):
        yield row[:3], row[3:], area


def pressure(data, angle, gap, catch, friction=0.4, cell=1.5, sides=12):
    turn, axis, loads = loading(angle, catch)
    contacts = list(bearings())
    area = [None] * len(contacts)
    for key, body in (("base", "base"), (str(angle), "lid")):
        for p, n, w in sites(data[key], gap, cell):
            if body == "lid":
                p, n = axis + turn @ (p - AXIS), turn @ n
            contacts.append(PointContact(body, p, n, friction))
            area.append(w)
    result = equilibrium(loads, contacts, sides=sides, areas_mm2=area)
    return result.status if result.peak_MPa is None else round(result.peak_MPa * 1000)


def sample(step, angles):
    cmd = ["node", Path(__file__).with_suffix(".mjs"), str(step), *map(str, angles)]
    return json.loads(subprocess.check_output(cmd))


def shelf(samples, sign, gap=0.9):
    p, n, d, areas = (np.array(group) for group in zip(*samples, strict=True))
    near = (p[:, 1] < -42.15) & (d < gap)
    return round(float(areas[near].sum()), 1), round(float(sign * areas[near] @ n[near, 2]), 1)


def study():
    print("Maximum normal pressure with ideal redistribution in kPa")
    print("pitch mm · degrees · catch N · available closure 0.90 / 1.25 / 1.50 mm")
    for step, angles in [(1.65, [0, 16, 26, 34, 39, 45, 50, 52, 59, 64, 66]), (0.83, [0, 26, 50])]:
        data = sample(step, angles)
        for angle in angles:
            for catch in [8.9, 10.32, 22.15] if angle == 0 else [0]:
                row = [pressure(data, angle, g, catch) for g in (0.9, 1.25, 1.5)]
                print(step, angle, catch, *row, flush=True)
        if step == 0.83:
            print("Area, vertical projection (mm²)", shelf(data["base"], -1), shelf(data["0"], 1))
            for mu in (0.25, 0.6):
                print("Friction", mu, pressure(data, 0, 0.9, 10.32, friction=mu))
            print(
                "Finer cells and friction cones", pressure(data, 0, 0.9, 10.32, cell=0.8, sides=20)
            )


if __name__ == "__main__":
    study()
