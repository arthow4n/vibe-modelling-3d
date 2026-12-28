"""Balance a phone held in one hand. Assumed contacts and lean, no thumb press.

Use two estimates of skin positions on the same skeleton. Force caps keep the
linear program from finding solutions with unbounded pairs of opposing forces.
Neither closure nor joint friction is solved here.
"""
import json
from pathlib import Path
import subprocess

import numpy as np

from physical_analysis.statics import PointContact, PointLoad, equilibrium


def bearing(a, b, point, axis):
    # Signed force reactions at two stations. No couple about the free axis.
    for sign in (-1, 1):
        for direction in np.eye(3):
            for d in (-1, 1):
                yield PointContact(a, point+9*sign*axis, d*direction, 0, b, 60)


def check(pose, angle, gap, mu, tilt):
    base = np.array([0, -25, 0])
    axis = np.array([np.cos(angle), np.sin(angle), 0])
    pin = base + np.array([6.7*np.sin(angle), -6.7*np.cos(angle), -.74])
    bearings = [*bearing("frame", "carrier", base, np.array([0,0,1])),
                *bearing("carrier", "ring", pin, axis)]
    sites = [PointContact(name, p, n, mu, normal_limit_N=12)
             for name, points in pose.items() for p,n,d in points
             if d <= gap and not (p[2] < -7 and abs(p[0]) < 35)]
    load = PointLoad("frame", [0,-1,-5], 2.7*np.array(tilt))
    return equilibrium([load], sites+bearings, sides=16).status


if __name__ == "__main__":
    data = json.loads(subprocess.check_output(["node", Path(__file__).with_suffix(".mjs")]))
    directions = [(0,-1,0), (0,-.8,.6), (1,0,0), (-1,0,0), (0,0,-1), (0,0,1)]
    for name in ("skin","primitives"):
        print("Phone upright, leaned back, landscape each way, screen down, screen up")
        for gap in (1, 2.1, 2.6):
            for mu in (.25, .50):
                print(name, gap, mu, *[check(data[name], np.radians(data["angle"]), gap, mu, t)
                                      for t in directions])
