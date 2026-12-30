"""Arc pocket diagnostics. Conditional contacts, never a hand certification.

./execute.py model/pixel_arc/handling.py [--images] [--report <scratch.json>]
Camera end down. A backed case can slide up against the screen lip. The
other hand stays off the case. mm, N and radians except named angles.
"""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np

from examples.fit.arm import NativeArm, Setup
from model.pixel_three.support import bearing
from physical_analysis.statics import PointContact, PointLoad, equilibrium


SCRIPT = Path(__file__).with_name("arms.mjs")
SETUP = Setup((-260, 125, 675), 0)
FRAME = np.array([[0, 0, 1.], [-1., 0, 0], [0, -1., 0]])
POSTURE = np.array([-.65, .70, 1.3, .8, -1.26, .1, -.15])
WEIGHTS = np.array([1., 1., 1., 1., 1., 2., 2.])


def fit(native, items, setup):
    # The bow stays over the right thigh. Native world +Z points up.
    # No scaling either arm or translating the torso to help the grasp.
    chain = []
    last = POSTURE
    for target in items:
        position = FRAME @ target["position"] + [0, 0, target["mm"]]
        axes = FRAME @ np.array(target["axes"]).T
        solution = native.fit_wrist(setup, "r", np.r_[last, target["fingers"]],
                                    position, axes, posture=.85*last+.15*POSTURE, weights=WEIGHTS,
                                    clearance=None)
        last = solution[:7]
        chain.append(solution.tolist())
    left = [.1, .24, 0, .4, .10, .01, 0] + items[0]["fingers"]
    return dict(centre=setup.centre, yaw=setup.yaw, q=chain, other=left)


def replay(native, study, solutions, images, script=SCRIPT):
    states = study["rows"]
    check = ["node", script, "check"]
    if images:
        check.append("--images")
    record = json.loads(subprocess.check_output(
        check, input=json.dumps(dict(rows=states, **solutions)).encode()))
    gap = native.replay(SETUP, record["idle"])[0]
    assert len(record["native"]) == len(states)
    for h in record["native"]:
        gap = min(gap, native.replay(SETUP, h)[0])
    assert gap > 0
    arm = np.array(solutions["q"])[:, :7]
    lo, hi = native.bounds[:7].T
    nearest = np.degrees(np.minimum(hi-arm, arm-lo).min())
    peak = np.degrees(np.abs(arm[:, 5:]).max())
    delta = np.degrees(np.abs(np.diff(arm, axis=0)).max())
    return dict(**record["result"], body_gap_mm=gap, joint_stop_deg=nearest,
                peak_wrist_deg=peak, largest_arm_step_deg=delta)


def solve(study, row, mu, drag=None, direction=(0., 1., 0.), reserve=.4):
    """Minimum-sum static balance at the measured skin contacts.

    Ideal joints transmit no torque about their axes. Treat the rigidly
    backed tray and rim as one. Reserve a little normal force on the
    inside of the bow without giving that portion any friction credit.
    """
    hub = (0., study["bearing"], 1.3)
    joints = [*bearing("case", "rotor", hub, (0, 0, 1)),
              *bearing("rotor", "ring", study["pivot"], (1, 0, 0))]
    hit = row["hit"]
    pads = [dict(key="ring", **hit)] + row["pads"]
    contacts = []
    for i, p in enumerate(pads):
        body = p["key"] if p["key"] in ("rotor", "ring") else "case"
        contacts.append(PointContact(body, p["point"], p["force"], mu,
                                     normal_limit_N=12.-(0. if i else reserve)))
    leg = [] if drag is None else [
        PointContact("case", (x, y, -10), (0, drag, 1), 0, normal_limit_N=12.)
        for x in (-38.15, 38.15) for y in (-62, 62)]
    loads = [PointLoad("case", (0, -1, -3), 2.943*np.array(direction)),
             PointLoad("ring", hit["point"], reserve*np.array(hit["force"]))]
    r = equilibrium(loads, contacts+leg+joints, sides=32)
    if r.status != "possible":
        return r.status
    normal = [np.dot(f, p["force"]) for f, p in zip(r.forces_N, pads)]
    normal[0] += reserve
    backing = sum(f[2] for f in r.forces_N[len(pads):len(pads)+len(leg)])
    return dict(contact_N=normal, backing_N=backing)


def loads(study):
    grips = {len(row["pads"]): row for row in study["rows"] if row.get("pads")}
    assert set(grips) == {1, 3, 5}
    report = {}
    for n, state in grips.items():
        for drag in (None, .15):
            values = [solve(study, state, mu, drag) for mu in (.25, .50, .75)]
            report[f"{n+1}_contacts_drag_{drag}"] = values
    assert report["2_contacts_drag_None"][1] == "impossible"
    for label, direction in (("upright", (0, -1, 0)), ("left", (-1, 0, 0)),
                             ("right", (1, 0, 0)), ("face_down", (0, 0, 1)),
                             ("face_up", (0, 0, -1))):
        report[label] = solve(study, grips[5], .5, direction=direction)
    return report


def run(images):
    native = NativeArm()
    report = {}
    for angle in (105, 125):
        study = json.loads(subprocess.check_output(["node", SCRIPT, "input", str(angle)]))
        solutions = fit(native, study["targets"], SETUP)
        reach = replay(native, study, solutions, images and angle == 105)
        assert reach["guide"] == (angle == 105)
        result = dict(reach=reach, first=study["trials"], lost_mm=study["lost"], loads=loads(study))
        print(angle, result, flush=True)
        report[str(angle)] = result
    assert isinstance(report["105"]["loads"]["6_contacts_drag_None"][1], dict)
    assert report["125"]["loads"]["6_contacts_drag_None"][1] == "impossible"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", action="store_true")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    evidence = run(args.images)
    if args.report:
        args.report.write_text(json.dumps(evidence, indent=2)+"\n")
