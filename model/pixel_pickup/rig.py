"""Independent load fixture. All geometry in mm. MuJoCo uses SI units.

+Y is down towards the camera, -Y towards USB, +Z out from the back.
Only the probe carriage is driven. All joints of the test article are passive.
"""
from dataclasses import dataclass
from math import atan2, cos, pi, radians, sin

import mujoco as mj
import numpy as np


RADIUS, TUBE = 14.8, 2.3  # centreline radius, tube radius, 25 mm clear
FLOOR = .70               # backing sheet above the phone
PIVOT_Z = FLOOR + TUBE + .20
PIVOT_Y = -23.            # straight start only
CENTRE_Y = PIVOT_Y - RADIUS
WIDTH, LENGTH, DEPTH = 76.5, 162.7, 8.5
HALF = np.array([WIDTH, LENGTH, DEPTH+FLOOR])/2
MID = np.array([0., 0., (FLOOR-DEPTH)/2])
BLOCK, PLATE, LOOP = .296, .002, .002
MASS = BLOCK + PLATE + LOOP
G = 9.81
LIP = -58.
K, DAMPING, LIMIT = 1400., 8., 10.  # N/m, N s/m, N
# Rectangular side runners leave the middle open.
# name, half-size, centre. The stop only supports the camera end.
CRADLE = [
    ('stop', [50., 3., 7.], [0., LENGTH/2+3., -3.]),
    ('back', [49., 70., 2.], [0., LIP+70., -DEPTH-2.01]),
    *[(f'side{i}', [1., 70., 6.], [(WIDTH/2+1.1)*i, LIP+70., -4.]) for i in (-1, 1)],
    *[(f'lip{i}', [1.75, 70., 1.], [36.5*i, LIP+70., FLOOR+1.15]) for i in (-1, 1)]
]


@dataclass(frozen=True)
class Trial:
    tilt: float
    yaw: float
    # Short rounded probe with a straight stem of the same radius. No nail.
    radius: float = 6.75
    diagonal: float = 0.
    aim: float = 0.
    high: float = 0.
    friction: float = .40
    drag: float = .30      # N mm per joint
    guide_friction: float = .10
    dt: float = .0002
    contact_time: float = .0015
    facets: int = 32
    control: str = 'draw'
    returning: bool = False

    @property
    def guided(self):
        return self.control in ('draw', 'lever')

    @property
    def direction(self):
        a = radians(self.diagonal)
        return np.array([sin(a), cos(a), 0.])

    @property
    def stem(self):
        if self.control == 'lever':
            return np.array([0., -13., 0.])
        return 13*self.direction + [0., 0., 21.]

    def path(self):
        """Probe command only. Same trajectory irrespective of the swivel and tilt."""
        z = FLOOR + self.radius + .10
        # The motor reaches from USB, dips, curls back and withdraws vertically.
        # Avoid a corner in velocity by stopping between the pieces.
        xy = np.array([0., CENTRE_Y, 0.])+[self.aim, 0., self.high]
        path = [(time, xy+s*self.direction+[0., -lift, h]) for time, s, h, lift in [
            (0., -34., 29., 0.), (.20, -8., 26., 0.), (.30, 0., 23., 0.),
            (.44, 0., z, 0.), (.59, -4.8, z-.05, 0.), (.80, -16., z+5.4, 0.),
            (2.10, -16., z+5.4, 200.), (2.70, -16., z+5.4, 200.)
        ]]
        if self.returning:
            path.extend((4.8-t, p) for t, p in reversed(path[:-2]))
        return path


def units(*values):
    return ' '.join(f'{v*.001:.12g}' for v in values)


def box(name, half, centre, mask, others, mu):
    return (f'<geom name="{name}" type="box" pos="{units(*centre)}" size="{units(*half)}" '
            f'contype="{mask}" conaffinity="{others}" friction="{mu} 0 0"/>')


def system(case):
    # Contact masks: 1 cradle, 2 dummy, 4 probe, 8 tube. The ideal joint
    # stops at zero, leaving .20 mm nominal running room over the sheet.
    cradle = ''.join(box(name, half, p, 1, 14, case.guide_friction)
                     for name, half, p in CRADLE) if case.guided else ''
    body = box('dummy', HALF, MID, 2, 5, 0.)
    knots = [units(RADIUS*sin(t), RADIUS*(cos(t)-1), 0.)
             for t in np.linspace(0, 2*pi, case.facets+1)]
    tube = ''.join(f'<geom type="capsule" size="{units(TUBE)}" fromto="{a} {b}" '
                   f'contype="8" conaffinity="5" friction="{case.friction} 0 0"/>'
                   for a, b in zip(knots, knots[1:]))
    # Explicit uniform box, solid disc and smooth circular torus inertia.
    x, y, z = (2*HALF*.001)**2
    ix, iy, iz = BLOCK/12*np.array([y+z, x+z, x+y])
    disk = PLATE*(RADIUS*.001)**2/4
    a = LOOP*1.e-6*(RADIUS**2/2 + 5*TUBE**2/8)
    c = LOOP*1.e-6*(RADIUS**2 + 3*TUBE**2/4)
    joint = f'damping=".00002" frictionloss="{case.drag*1.e-3}" solreffriction=".0005 1"'
    return mj.MjModel.from_xml_string(f"""
    <mujoco>
      <compiler angle="radian"/>
      <option timestep="{case.dt}" gravity="0 {G} 0" cone="elliptic"
              impratio="10" integrator="implicitfast" tolerance="1e-10"/>
      <default><geom condim="3" solref="{case.contact_time} 1" solimp=".96 .96 .0001"/></default>
      <worldbody>
        {cradle}
        <body name="article">
          <freejoint/>
          <inertial pos="{units(*MID)}" mass="{BLOCK}" diaginertia="{ix} {iy} {iz}"/>
          {body}
          <body name="swivel" pos="{units(0, CENTRE_Y, PIVOT_Z)}">
            <joint type="hinge" axis="0 0 1" {joint}/>
            <inertial pos="0 0 0" mass="{PLATE}" diaginertia="{disk} {disk} {2*disk}"/>
            <body name="ring" pos="{units(0, RADIUS, 0)}">
              <joint type="hinge" axis="-1 0 0" range="0 {radians(130)}" {joint}
                     solreflimit=".0005 1"/>
              <inertial pos="{units(0, -RADIUS, 0)}" mass="{LOOP}" diaginertia="{a} {a} {c}"/>
              {tube}
            </body>
          </body>
        </body>
        <body name="probe" gravcomp="1">
          <joint type="slide" axis="1 0 0"/>
          <joint type="slide" axis="0 1 0"/>
          <joint type="slide" axis="0 0 1"/>
          <inertial pos="0 0 0" mass=".015" diaginertia="1e-6 1e-6 1e-6"/>
          <geom name="probe" type="capsule" size="{units(case.radius)}"
                fromto="0 0 0 {units(*case.stem)}" contype="4" conaffinity="11"
                friction="{case.friction} 0 0"/>
        </body>
      </worldbody>
    </mujoco>""")


def initial(case, state):
    if case.control == 'draw':
        state.qpos[7:9] = np.deg2rad([case.yaw, case.tilt])
        path = case.path()
    elif case.control == 'lever':
        # Isolate normal force on the underside of an already raised rim.
        # The sliding shank extends *out* of the ring towards USB.
        if case.yaw or case.friction or case.tilt != 35:
            raise ValueError('Lever calibration requires 35 degrees and no tangential force')
        a = radians(case.tilt)
        state.qpos[8] = a
        q = np.array([0., PIVOT_Y-2*RADIUS*cos(a), PIVOT_Z+2*RADIUS*sin(a)])
        p = q - [0., 0., TUBE+case.radius+2.]
        if p[2] <= FLOOR+case.radius:
            raise ValueError('No space for lever control')
        path = [(0., p), (.12, p+[0., 0., 6.]), (.30, p+[0., 0., 6.])]
    elif case.control in ('hang', 'miss'):
        # Align the free bar, hinge and combined centre of gravity vertically.
        # The rotor is on the USB side of the pin. The hoop is already in line.
        a = atan2(BLOCK*(PIVOT_Z-MID[2]), -BLOCK*PIVOT_Y-PLATE*RADIUS)
        state.qpos[3:7] = [cos(a/2), sin(a/2), 0., 0.]
        state.qpos[8] = a
        hinge = [0., PIVOT_Y*cos(a)-PIVOT_Z*sin(a), PIVOT_Y*sin(a)+PIVOT_Z*cos(a)]
        p = np.array(hinge) + [0., -2*RADIUS+TUBE+case.radius, 0.]
        if case.control == 'miss':
            p[0] += 35.
        path = [(0., p), (1. if case.control == 'hang' else .50, p)]
    else:
        raise ValueError(f'Unexpected trial {case.control}')
    state.qpos[9:] = path[0][1]*.001
    positions, speeds = [], []
    for (t0, p0), (t1, p1) in zip(path, path[1:]):
        n = round((t1-t0)/case.dt)
        if abs(n*case.dt-(t1-t0)) > 1.e-10:
            raise ValueError('Time step must resolve every command breakpoint')
        u = np.arange(n)[:, None]/n
        positions.append((p0 + (p1-p0)*u*u*(3-2*u))*.001)
        speeds.append((p1-p0)*6*u*(1-u)*.001/(t1-t0))
    return np.concatenate(positions), np.concatenate(speeds)
