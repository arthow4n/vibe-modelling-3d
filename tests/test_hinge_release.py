"""One loss of finger contact, two different claims about who drives the lid."""
import json
from pathlib import Path
import subprocess

import mujoco as mj
import numpy as np

from examples import hinge_release as hinge


def panel(shape):
    face = max((f for f in shape.Faces() if f.geomType() == 'PLANE'), key=lambda f: f.Area())
    return np.array([v.toTuple() for v in face.Vertices()])


def markers(points):
    # Choose the material points once. Two diagonals can tie after rotating.
    a = points[0]
    b = np.linalg.norm(points-a, axis=1).argmax()
    c = np.linalg.norm(np.cross(points-a, points[b]-a), axis=1).argmax()
    return [0, b, c]


def replay(local, times, *, gravity):
    system = hinge.mechanism(True)
    if not gravity:
        system.opt.gravity[:] = 0.
    state = mj.MjData(system)
    result = []
    for ms in times:
        steps = round((ms/1000-state.time)/hinge.STEP)
        if steps:
            mj.mj_step(system, state, nstep=steps)
        mj.mj_forward(system, state)
        if ms and gravity:
            # Both point supports of the base stay loaded during this fall.
            assert state.ncon == 2
            for i in range(state.ncon):
                force = np.zeros(6)
                mj.mj_contactForce(system, state, i, force)
                assert force[0] > 0
        frame = dict(at=round(state.time*1000, 6))
        for name, body in [('object', 2), ('support', 1)]:
            p = local[name] @ state.xmat[body].reshape(3, 3).T + 1000*state.xpos[body]
            frame[name] = p.tolist()
        result.append(frame)
    return result


def test_released_lid_against_gravity_and_zero_gravity():
    # Compare independently stepped world poses with the actual inspection CAD.
    series = hinge.inspections['free']
    parts = dict(object='lid', support='body')
    flat = {key: panel(hinge.flat.shape(name)) for key, name in parts.items()}
    ids = {key: markers(points) for key, points in flat.items()}
    local = {key: points[ids[key]] for key, points in flat.items()}
    local['object'] -= [0, hinge.pin_y, hinge.pin_z]
    frames = []
    for ms in series.samples:
        assembly = series.at(ms).subject
        frames.append(dict(at=ms, **{
            key: panel(assembly.objects[name].obj)[ids[key]].tolist()
            for key, name in parts.items()
        }))
    data = dict(frames=frames, fall=replay(local, series.samples, gravity=True),
                weightless=replay(local, series.samples, gravity=False))
    subprocess.run(['node', Path(__file__).with_name('hinge-release.mjs')],
                   input=json.dumps(data), text=True, check=True)
