"""Drive the fingers. All three swatches are free bodies."""

from functools import cache
from math import sqrt
from pathlib import Path
import sys

import cadquery as cq
import mujoco as mj
import numpy as np

from swatch_palette import FRAME, RIM, STARTS

# Reuse the established handling reference, without any printable swatch export.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'filament_swatch_box_study'))
from swatch_reference import source_card

CARD, = source_card().val().Solids()
MM = .001
NAMES = ('clay', 'lake', 'moss')
FINGERS = ('press', 'thumb', 'index')
RADII = (8., 8.5, 8.)
# Centre lines from the pad ends towards the hand. These swept volumes
# participate in collisions, including with each other and the desk.
SHAFTS = ((24., 4., 19.), (-3., -27., 1.), (24., -3., 19.))
PICK_X = STARTS[1]+40
MASS = .0092  # assumed kg for the solid sample
TIP_MASS = .008
TIMES = tuple(range(0, 1401, 25)) + (1500, 1600)


def system(*, step, side, friction, rolling):
    spec = mj.MjSpec()
    spec.compiler.degree = False
    spec.option.timestep = step
    spec.option.gravity = [0, 0, -9.81]
    spec.option.integrator = mj.mjtIntegrator.mjINT_IMPLICITFAST
    spec.option.cone = mj.mjtCone.mjCONE_ELLIPTIC
    spec.option.impratio = 12
    spec.option.tolerance = 1e-12
    default = spec.default.geom
    default.solimp = [.99, .99, .0001, .5, 2]
    default.solref = [.0008, 1]
    default.friction = [.35, .00001, 0]
    types = mj.mjtGeom
    world = spec.worldbody

    def box(x0, x1, y0, y1, lo, hi, *, body=world, layer=1):
        centre = np.array([x0+x1, y0+y1, lo+hi])*MM/2
        half = np.array([x1-x0, y1-y0, hi-lo])*MM/2
        body.add_geom(type=types.mjGEOM_BOX, pos=centre, size=half,
                      contype=layer, conaffinity=6 if layer == 1 else 7)

    world.add_geom(type=types.mjGEOM_PLANE, size=[.3, .15, .005], contype=1, conaffinity=6)
    p = 50-FRAME.pivot
    g = FRAME.play
    # Contact proxies use the flat lands and guides. The working edge is
    # straight. Check the changing contact against the curved CAD separately.
    matrix = np.array(cq.Shape.matrixOfInertia(CARD))*MASS*MM**2/CARD.Volume()
    inertia = matrix[(0, 1, 2, 0, 0, 1), (0, 1, 2, 1, 2, 2)]
    for x, name in zip(STARTS, NAMES):
        for a, b in ((x, x+22), (x+58, x+80)):
            box(a, b, FRAME.ledge, p, 0, FRAME.seat)
        box(x+22, x+58, 27, p, 0, FRAME.seat)
        box(x, x+80, p, 45, 0, FRAME.stop)
        for a, b in ((x, x+20), (x+60, x+80)):
            box(a, b, 45, 50+g, 0, FRAME.stop)
            box(a, b, 50+g, 55, 0, RIM)
        for a, b in ((x, x+7), (x+76.8, x+80)):
            box(a, b, -5, -g, 0, RIM)
            box(a, b, -g, FRAME.ledge, 0, FRAME.seat)
        for a in (x-g-1.4, x+80+g):
            box(a, a+1.4, 0, 50, 0, RIM)
        plate = world.add_body(name=name, pos=np.array([x, 0, FRAME.seat+.02])*MM,
                               mass=MASS, ipos=np.array(tuple(CARD.Center()))*MM, fullinertia=inertia)
        plate.add_freejoint()
        # The centre panel has a bevel and a thin rear toe. Leave the top
        # of the bevel empty. No driver contacts the cutouts or engraving.
        box(3, 77, 0, 48, 0, 2, body=plate, layer=2)
        box(3, 77, 48, 50, 0, .1, body=plate, layer=2)
        for a in (0, 77):
            box(a, a+3, 4, 46, 0, 2, body=plate, layer=2)

    for i, (name, radius) in enumerate(zip(FINGERS, RADII)):
        x = PICK_X + (side if i == 0 else 0)
        finger = world.add_body(name=name, pos=[x*MM, 0, 0], gravcomp=1)
        for axis in ([0, 1, 0], [0, 0, 1]):
            finger.add_joint(type=mj.mjtJoint.mjJNT_SLIDE, axis=axis)
        # Rolling friction has length units. Set it to zero for a hard tip.
        finger.add_geom(type=types.mjGEOM_CAPSULE, size=[radius*MM], mass=TIP_MASS,
                        fromto=np.array([0, 0, 0, *SHAFTS[i]])*MM,
                        priority=1, condim=6, friction=[friction, rolling*MM, rolling*MM],
                        contype=4, conaffinity=7)
    return spec.compile()


def targets(ms, aim, lift):
    def ramp(start, end):
        u = min(1., max(0., (ms-start)/(end-start)))
        return u*u*(3-2*u)

    press = ramp(30, 260)
    release = ramp(760, 960) if lift else ramp(360, 610)
    enter = ramp(260, 510) if lift else 0
    close = ramp(510, 750) if lift else 0
    raise_hand = 26*ramp(950, 1350) if lift else 0
    # The unneeded upper tip parks clear of the press in the return trials.
    # Position commands to compliant guides, not positions of any solid.
    return np.array([[50-aim, FRAME.seat+13-6.8*press+31*release],
                     [-14+29.55*enter, 9.5+3.82*close+raise_hand],
                     [20.1, 39-10.14*close+raise_hand if lift else 106.]])*MM


def pose(body):
    axes = body.xmat.reshape(3, 3)
    return cq.Location(cq.Plane(tuple(body.xpos/MM), xDir=tuple(axes[:, 0]), normal=tuple(axes[:, 2])))


def sample(body, point):
    return body.xpos/MM + body.xmat.reshape(3, 3) @ point


@cache
def drive(aim=7., side=0., lift=True, friction=.55, rolling=.9, steps_per_ms=5):
    m = system(step=.001/steps_per_ms, side=side, friction=friction, rolling=rolling)
    d = mj.MjData(m)
    # Three free joints followed by two translation axes on each fingertip.
    assert m.nq == 27 and m.nv == 24
    d.qpos[-6:] = targets(0, aim, lift).ravel()
    stiffness, damping = 700, 2*sqrt(700*TIP_MASS)
    frames, prev = {}, 0
    force = np.empty(6)
    for ms in TIMES:
        if not lift and ms > 700:
            break
        for i in range(prev*steps_per_ms, ms*steps_per_ms):
            delta = targets(i/steps_per_ms, aim, lift).ravel()-d.qpos[-6:]
            motor = (stiffness*delta-damping*d.qvel[-6:]).reshape(3, 2)
            motor /= np.maximum(1, np.linalg.norm(motor, axis=1, keepdims=True)/1.4)
            d.qfrc_applied[-6:] = motor.ravel()
            mj.mj_step(m, d)
        prev = ms
        mj.mj_forward(m, d)
        normal = dict.fromkeys(FINGERS, 0.)
        for k, contact in enumerate(d.contact):
            pair = {m.body(int(m.geom_bodyid[g])).name for g in contact.geom}
            if 'lake' in pair:
                mj.mj_contactForce(m, d, k, force)
                for name in pair.intersection(FINGERS):
                    normal[name] += force[0]
        card = d.body('lake')
        edge = sample(card, [40, 0, 0])[2] - FRAME.seat
        corners = np.array([sample(card, [x, y, 0]) for x in (0, 80) for y in (0, 50)])
        # Maximum movement of the reference corners of either neighbouring card.
        travel = max(np.linalg.norm(sample(d.body(name), [x, y, 0])-[off+x, y, FRAME.seat])
                     for name, off in zip(NAMES[::2], STARTS[::2])
                     for x in (0, 80) for y in (0, 50))
        frames[ms] = dict(poses={name: pose(d.body(name)) for name in (*NAMES, *FINGERS)},
                          edge=float(edge), bottom=float(min(corners[:, 2])),
                          drift=float(travel), normal=normal)
    if np.any(d.warning.number) or abs(d.time-prev*.001) > 1e-8:
        raise RuntimeError('Check contact simulation warnings before using these poses')
    return frames


def compare():
    for label, inputs in (('rear', {}), ('smaller step', dict(steps_per_ms=10)),
                          ('left 9', dict(side=-9)), ('right 9', dict(side=9)),
                          ('smooth', dict(rolling=0., friction=.12)),
                          ('free release', dict(lift=False)), ('near centre', dict(aim=24., lift=False))):
        frames = drive(**inputs)
        print(label, 'at 300 ms, front rise %.2f mm, contact %.3f N' % (
            frames[300]['edge'], frames[300]['normal']['press']),
            'final low corner %.2f mm, max neighbour travel %.3f mm' % (
                frames[max(frames)]['bottom'], max(f['drift'] for f in frames.values())))
        if label == 'rear':
            for t in (0, 175, 250, 500, 650, 750, 900, 1100, 1350, 1600):
                r = frames[t]
                print(t, 'edge/low Z', round(r['edge'], 2), round(r['bottom'], 2),
                      'loads N', [round(float(f), 3) for f in r['normal'].values()])


if __name__ == '__main__':
    compare()
