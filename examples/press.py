"""Make one piece remember a tap. Run ./evaluate_model.py examples/press.py --compare all --summary

Try reducing STROKE and compare the required length. Mechanics example
in use coordinates, without a print layout. CAD in mm, MuJoCo in SI.
"""
from functools import cache
from math import ceil, cos, sin, sqrt, tan, radians, degrees

import cadquery as cq
import mujoco as mj
import numpy as np
from scipy.optimize import brentq

from assembly_geometry import ContactSurface
from cad_inspection import Camera, Frame, Inspection, PoseSeries, Region, View

R, WIDTH, BEND = 4., 27., 22.  # half thickness, strip width, inside radius
REACH, PAD = 18., 10.           # outer edge of the target and largest test ball
STROKE, RISE = 5.5, 12.        # slow travel to centre, visible difference in end heights


def to_centre(angle):
    # At tilt q, pure rolling puts the lower arc centre at (R*q, R).
    # Offset the raised plane by the ball radius. Find its height at X = -REACH.
    def height(q):
        return R + (R+PAD + (REACH+R*q)*sin(angle+q))/cos(angle+q)
    return height(angle) - height(0.)


A = brentq(lambda a: to_centre(a)-STROKE, radians(2), radians(24))
along = (REACH+R*A + (R+PAD)*sin(2*A))/cos(2*A)
L = ceil(max(along+1.5, RISE/sin(2*A)))  # keep the contact on the flat
X, Z = L*cos(A), L*sin(A)


def make_strip():
    wing = (cq.Workplane('XZ', origin=(0, WIDTH/2, 0)).center(L/2, 0)
            .slot2D(L+2*R, 2*R).extrude(WIDTH).rotate((0,0,0), (0,1,0), -degrees(A)))
    part = wing.union(wing.mirror('YZ')).edges(cq.NearestToPointSelector((0,0,R))).fillet(BEND)
    # Land the round on a bevel so the side can lie down flat.
    part = part.faces('>Y or <Y').edges().chamfer(1.45)
    rim = [e for e in part.edges().vals() if abs(abs(e.Center().y)-(WIDTH/2-1.45)) < 1e-6]
    return part.newObject(rim).fillet(2.9).val()


result = make_strip()
mm = .001
TIMES = (*range(0, 401, 10), *range(420, 801, 20), 900, 1000)  # ms
TIP, X_TIP = 8., -16.
MASS, SLIDER = .006, .005  # assumed kg, uniform strip


def system(step):
    # Get the zero of the input from the actual CAD. Never hinge the strip to the desk.
    rest = cq.Location((R*A, 0, R), (0,1,0), degrees(A))
    hit, = ContactSurface(result.moved(rest)).touch((X_TIP,0,0), radius_mm=TIP, from_side=(0,0,1))
    s = mj.MjSpec()
    s.compiler.degree = False
    s.option.timestep = step
    s.option.gravity = [0, 0, -9.81]
    s.option.integrator = mj.mjtIntegrator.mjINT_IMPLICITFAST
    s.option.cone = mj.mjtCone.mjCONE_ELLIPTIC
    s.option.impratio, s.option.tolerance = 10, 1e-12
    g = s.default.geom
    g.solimp, g.solref, g.friction = [.99,.99,.0001,.5,2], [.0007,1], [.4,.00001,0]
    geom = mj.mjtGeom
    s.worldbody.add_geom(type=geom.mjGEOM_PLANE, name='desk', size=[.08,.06,.0005], contype=1, conaffinity=0)
    # Keep the mass distribution of the whole CAD solid, including the other wing.
    inertia = np.array(cq.Shape.matrixOfInertia(result))*MASS*mm**2/result.Volume()
    body = s.worldbody.add_body(name='strip', pos=[R*A*mm,0,R*mm], euler=[0,A,0],
        mass=MASS, ipos=np.array(tuple(result.Center()))*mm, fullinertia=inertia[(0,1,2,0,0,1),(0,1,2,1,2,2)])
    body.add_freejoint()

    # Desk (bit 1) meets three support lines, tip meets the left flat (bit 2).
    # One hull would bridge the dip. See tests/test_press.py for the working range.
    y = WIDTH/2 - 3  # inside the edge treatment
    for name,x,z in [('left',-X,Z), ('heel',0,0), ('right',X,Z)]:
        body.add_geom(type=geom.mjGEOM_CAPSULE, name=name, size=[R*mm],
            fromto=np.array([x,-y,z,x,y,z])*mm, contype=0, conaffinity=1)
    start = (BEND+R)*tan(A)
    mid = (start+L)/2
    body.add_geom(type=geom.mjGEOM_BOX, name='flat', size=np.array([(L-start)/2,y,R])*mm,
        pos=np.array([-mid*cos(A),0,mid*sin(A)])*mm, euler=[0,A,0], contype=2, conaffinity=0)
    p = s.worldbody.add_body(name='guide', gravcomp=1, pos=np.array([X_TIP,0,hit.offset_mm+1.5])*mm)
    p.add_joint(type=mj.mjtJoint.mjJNT_SLIDE, axis=[0,0,1])
    p.add_geom(type=geom.mjGEOM_SPHERE, name='ball', size=[TIP*mm], mass=SLIDER,
               priority=1, friction=[.55,.00001,0], contype=0, conaffinity=2)
    return s.compile()


def pose(body):
    axes = body.xmat.reshape(3,3)
    return cq.Location(cq.Plane(tuple(body.xpos/mm), xDir=tuple(axes[:,0]), normal=tuple(axes[:,2])))


def ramp(u):
    u = min(1., max(0., u))
    return u*u*(3-2*u)


@cache
def press(depth, duration, steps_per_ms=10):
    m = system(.001/steps_per_ms)
    d = mj.MjData(m)
    frames = {}
    prev = 0
    for ms in TIMES:
        for i in range(prev*steps_per_ms, ms*steps_per_ms):
            # Command only the guide. Contact force can exceed this motor limit.
            t = i/steps_per_ms
            target = -(depth+1.5)*mm*(ramp(t/duration)-ramp((t-duration-45)/duration))
            force = 200*(target-d.qpos[-1]) - 2*sqrt(200*SLIDER)*d.qvel[-1]
            d.qfrc_applied[-1] = max(-.16, min(.16, force))
            mj.mj_step(m, d)
        prev = ms
        mj.mj_forward(m, d)
        frames[ms] = pose(d.body('strip')), pose(d.body('guide'))
    if np.any(d.warning.number) or abs(d.time-TIMES[-1]*.001) > 1e-8:
        raise RuntimeError('Check the dynamics before using these poses')
    return frames


desk = cq.Workplane().box(2*X+46,60,1).translate((0,0,-.5))
pad = cq.Workplane().sphere(TIP)
view = View(Camera((.24,-1,.36)), frame=Frame(Region.around((0,0,15),(2*X+19,35,41))),
            colors=(('strip','#3e817e'), ('desk','#e9dfce'), ('tip','#e47845')))


def trial(action, depth, duration):
    label = f'{action} {depth} mm'

    def at(ms):
        strip, tip = press(depth, duration)[ms]
        scene = (cq.Assembly(name='trial').add(result, name='strip', loc=strip)
                 .add(pad, name='tip', loc=tip).add(desk, name='desk'))
        tilt = strip.toTuple()[1][1]
        return Inspection(scene, view, title=f'{label}   {tilt:+.1f}°',
            purpose=f'The orange tip aims {depth} mm past first touch in {duration} ms, then lifts away. '
                    'Compare where the free strip lands. Rigid contact simulation with assumed friction.')
    return PoseSeries(at, label, 'ms', TIMES, stills=(0, 340, 1000))


inspections = {'tap': trial('Tap', 3, 140), 'slow': trial('Press', 3, 340), 'deep': trial('Press', 8, 340)}
