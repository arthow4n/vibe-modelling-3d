"""Right-hand bearing poses. Joint torques are free, the thumb supplies no force.

Use actual contacts with the visible mesh and torque-free bearings for the
swivel and hinge. A conditional result cannot rate a printed joint.
"""
from pathlib import Path
import json
import subprocess

import numpy as np

from physical_analysis.statics import PointContact, PointLoad, equilibrium


def bearing(a, b, point, direction):
    # Two stations, signed reactions. No couple along the joint axis.
    for sign in (-1, 1):
        p = np.array(point) + 10 * sign * np.array(direction)
        for unit in np.eye(3):
            for d in (-1, 1):
                yield PointContact(a, p, d * unit, 0, b, 60)


def solve(name, pose, vector, mu, *, weight_N=2.8):
    load = PointLoad("case", [0, -1, -3], weight_N * np.array(vector))
    skin = [PointContact(c["body"], c["point"], c["force"], mu, normal_limit_N=12)
            for c in pose["contacts"]]
    joint = [*bearing("case", "carrier", pose["axis"], [0, 0, 1]),
             *bearing("carrier", "grip", pose["hinge"], pose["across"])]
    result = equilibrium([load], skin + joint, sides=24)
    if result.status != "possible":
        return result.status
    # The slot can press only into its forward end at full travel.
    # Both feet of the fully raised arch must press into the inner stops.
    f = np.array(result.forces_N[1])
    along = np.dot(f, pose["forward"])
    if name == "glide" and along < -1e-6:
        return "slide would retreat"
    if name == "span" and f[2] * pose["gain"] < abs(along) - 1e-6:
        return "one foot might retreat"
    return "possible"


def main():
    data = json.loads(subprocess.check_output(["node", Path(__file__).with_suffix(".mjs")]))
    directions = [(0,-1,0), (0,-.8,.6), (1,0,0), (-1,0,0), (0,0,-1), (0,0,1)]
    print("Upright, lean, landscape either way, screen down, screen up")
    for name, pose in data.items():
        print(name, "gap along probe (mm)", max(c["travel"] for c in pose["contacts"]),
              "alternate envelope bound", pose["alternateBound"])
        for mu in (.25, .5, .75):
            print(name, mu, [solve(pose["type"], pose, v, mu) for v in directions])


if __name__ == "__main__":
    main()
