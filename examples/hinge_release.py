"""Does the base lift if I let go? Compare two joint assumptions on the same CAD.

Run ./evaluate_model.py examples/hinge_release.py --inspect all --review --summary
Empty shells, uniform effective density, ideal joints. Stop before impact.
This is a mechanics example, not a print layout or a prediction for the owner's case.
"""
from math import cos, degrees, sin

import cadquery as cq
import mujoco as mj

from cad_inspection import Camera, Frame, Inspection, PoseSeries, Region, View
from model.sunglasses_case import assembly_checks as case

DESK_FRICTION = .65  # assumed. Try .08 and watch horizontal travel.
STEP = .000025      # seconds
TILT = 25.          # degrees up from open flat, 155° opening

# World Y points back and Z up. CAD lengths in mm, MuJoCo in SI.
model = case.load(verify=False)
flat = case.configuration(model, angle=0)
pin_y, pin_z = model['HY'], model['SEAM']
edge = model['OD']/2 - model['EXTERIOR_BEVEL']
base = cq.Compound.makeCompound([flat.shape('body'), flat.shape('keeper')])
result = case.configuration(model, angle=TILT).assembly()


def inertial(shape, y=0., z=0.):
    # Constant density cancels here. Adding springs or torque needs real masses.
    density = 1e-6  # kg/mm³
    mass = density*shape.Volume()
    c = shape.Center()
    pitch = density*1e-6*cq.Shape.matrixOfInertia(shape)[0][0]
    # Only rotation about X exists in this planar model. Other moments are unused.
    return (f'<inertial pos="0 {(c.y-y)/1000} {(c.z-z)/1000}" mass="{mass}" '
            f'diaginertia="{pitch} {pitch} {pitch}"/>')


def mechanism(free):
    # The base can slide, lift and pitch. The table contacts its two support
    # edges via small round probes. Sites monitor both ends of the lid's flat
    # face. No lid contact response, hand, payload, twist or elastic deformation.
    joint = '<joint type="hinge" axis="1 0 0"/>' if free else ''
    return mj.MjModel.from_xml_string(f"""
    <mujoco>
      <option timestep="{STEP}" gravity="0 0 -9.81" cone="elliptic"
              impratio="10" integrator="implicitfast" tolerance="1e-12"/>
      <default><geom friction="{DESK_FRICTION} .001 .001"
                     solref=".0005 1" solimp=".995 .995 .0001"/></default>
      <worldbody>
        <geom type="plane" size=".3 .3 .01"/>
        <body>
          <joint type="slide" axis="0 1 0"/><joint type="slide" axis="0 0 1"/>
          <joint type="hinge" axis="1 0 0"/>
          {inertial(base)}
          <geom type="sphere" size=".00002" pos="0 {-edge/1000} .00002"/>
          <geom type="sphere" size=".00002" pos="0 {edge/1000} .00002"/>
          <body pos="0 {pin_y/1000} {pin_z/1000}" euler="{TILT} 0 0">
            {joint}
            {inertial(flat.shape('lid'), pin_y, pin_z)}
            <site pos="0 {(pin_y-edge)/1000} {-pin_z/1000}"/>
            <site pos="0 {(pin_y+edge)/1000} {-pin_z/1000}"/>
          </body>
        </body>
      </worldbody>
    </mujoco>""")


def release(free):
    system = mechanism(free)
    state = mj.MjData(system)
    poses = {}
    last = None
    while state.time < .25:  # simulated seconds
        mj.mj_step1(system, state)
        gap = 1000*state.site_xpos[:, 2].min()
        if gap <= 0:
            if last is None:
                raise ValueError('The initial lid already touches the desk')
            poses[last[0]] = last[1]  # last resolved instant before first contact
            break
        ms = round(1000*state.time, 6)
        last = ms, (state.qpos.copy(), gap)
        if ms in (0., 60.):
            poses[ms] = last[1]
        mj.mj_step2(system, state)
    else:
        raise ValueError('No lid contact in the simulated interval')

    def at(ms):
        q, gap = poses[ms]
        y, z, pitch = q[0]*1000, q[1]*1000, q[2]
        tilt = TILT + (degrees(q[3]) if free else 0.)
        assembly = cq.Assembly(name='release')
        pose = case.configuration(model, angle=tilt)
        for part in ('body', 'keeper', 'lid'):
            shape = pose.shape(part).rotate((0, 0, 0), (1, 0, 0), degrees(pitch)).translate((0, y, z))
            if part in ('lid', 'body'):
                predicted = gap if part == 'lid' else z - edge*abs(sin(pitch))
                if abs(shape.BoundingBox().zmin - predicted) > .002:
                    raise ValueError(f'The {part} probes no longer represent the lowest CAD surface')
            assembly.add(shape, name=part)
        table = cq.Workplane().box(186, 221, 3).translate((0, pin_y, -1.5))
        assembly.add(table, name='table')
        lift = z - edge*sin(pitch)
        travel = y + edge*(cos(pitch)-1)  # displacement of the rear edge, not the origin
        title = label if not ms else f'Front lift {max(0., lift):.1f} mm'
        gap_text = 'below 0.01' if gap < .01 else f'{gap:.2f}'
        text = (f'{180-tilt:.1f}° open. '
                f'Rear edge shift {travel:z.2f} mm. Lid gap {gap_text} mm. '
                f'MuJoCo, empty shells, desk friction {DESK_FRICTION:g}. Stop before impact.')
        view = View(Camera((1, 0, 0)), frame=Frame(Region.around((0, pin_y, 30), (190, 229, 107))),
                    colors=(('lid', '#5f8c9a'), ('body', '#376469'),
                            ('keeper', '#ce7151'), ('table', '#cecab7')))
        return Inspection(assembly, view, purpose=text, title=title)

    label = 'Free hinge' if free else 'Fixed angle'
    return PoseSeries(at, label, 'ms', tuple(poses))


inspections = {'free': release(True), 'fixed': release(False)}
