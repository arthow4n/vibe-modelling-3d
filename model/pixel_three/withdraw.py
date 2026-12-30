"""Quasi-static start of withdrawal with the camera end down.

Use the actual contact points at successive stages of one reach. In the
backed case the screen lip can slide up against a plane. Its four reactions
have a prescribed downward drag per unit normal. No unseen palm force.
"""
from pathlib import Path
import json

import numpy as np

from physical_analysis.statics import PointContact, PointLoad, equilibrium
from model.pixel_three.support import bearing


def solve(name, pose, mu, drag, preload=0., brake=0., *, weight_N=2.8):
    span = name == "span"
    weight = PointLoad("case", (0, -1, -3), (0, weight_N, 0))
    swivel = (0, -20 if span else -19.2, 0)
    if span:
        a, b = pose["usb"], pose["camera"]
        run = 21.3 - (a+b)/2
        rise = np.sqrt(21.3**2 + 2.65**2 - run**2)
        axis = (0, -20+(a-b)/2, 2.75+rise)
    else:
        axis = (0, -20.6 if name == "bow" else -18, 3.04)

    # Ideal free swivel and free hoop or sleeve. Test stop direction below.
    joints = [*bearing("case", "carrier", swivel, (0, 0, 1)),
              *bearing("carrier", "grip", axis, (1, 0, 0))]
    skin = [PointContact("grip", pose["point"], pose["force"], mu,
                         normal_limit_N=12-preload)]
    for p in pose["pads"]:
        assert p["travel"] < .001
        body = "carrier" if p["key"] == "hub" else "case"
        skin.append(PointContact(body, p["point"], p["force"], mu, normal_limit_N=12))

    if brake:
        # Friction at the flange represented by a bounded tangential
        # reaction and an equal opposite reaction at the bearing centre.
        radius = 36.5 if span else 27.4
        for sign in (-1, 1):
            joints.append(PointContact("carrier", (radius, swivel[1], 0), (0, sign, 0),
                                       0, "case", brake/radius))
    loads = [weight]
    if preload:
        # A separate, more demanding test. Reserve this much normal
        # on the grip, with no shear credit on the reserved portion.
        loads.append(PointLoad("grip", pose["point"], preload*np.array(pose["force"])))
    # These four locations on the actual lip are checked in pull.mjs.
    leg = [] if drag is None else [
        PointContact("case", (x, y, -10), (0, drag, 1), 0)
        for x in (-38.15, 38.15) for y in (-62, 62)]
    r = equilibrium(loads, skin + leg + joints, sides=32)
    if r.status != "possible":
        return r.status
    grip = np.array(r.forces_N[0]) + preload*np.array(pose["force"])
    if name == "glide" and grip[1] < -1e-6:
        return "slide would retreat"
    if span:
        # Near feet at inner stop, far feet between stops. Work per
        # mm of foot travel is (Fz * run/rise ± Fy) / 2.
        if grip[2]*run/rise + grip[1] < -1e-6:
            return "near feet would retreat"
        far = abs(grip[2]*run/rise - grip[1])/2
        if far > .02*np.linalg.norm(grip)+1e-6:
            return "far feet need more drag"
    normal = np.dot(grip, pose["force"])
    backing = sum(f[2] for f in r.forces_N[len(skin):len(skin)+len(leg)])
    return tuple(round(float(x), 2) for x in (normal, backing))


def main():
    source = Path(__file__).parents[2] / "docs" / "objects" / "three-reaches.json"
    data = json.loads(source.read_text())
    print("Pairs in N for grip normal and total lip normal. No backing for free.")
    print("Columns for skin friction 0.25, 0.50 and 0.75.")
    for name in ("bow", "glide", "span"):
        steps = data[name]["pull"]["poses"]
        for n in (1, 3, 5):
            pose = next(p for p in steps if len(p.get("pads", [])) == n)
            assert all(p["travel"] < .001 for p in pose["pads"])
            if n == 1:
                for drag in (.2, None):
                    print(name, "two touches, brake 0, 1.5, 3, 6 N mm, drag", drag,
                          [solve(name, pose, .50, drag, .4, b) for b in (0., 1.5, 3., 6.)])
            for drag in (0., .2, .4, None):
                for reserve in (0., .4):
                    print(name, n+1, "contacts", "free" if drag is None else drag,
                          "reserve", reserve, [solve(name, pose, mu, drag, reserve)
                                               for mu in (.25, .50, .75)])


if __name__ == "__main__":
    main()
