"""Measure probe reactions, joint work and transfer without moving the test article."""
from math import degrees

import mujoco as mj
import numpy as np

from model.pixel_pickup.rig import (DAMPING, G, HALF, K, LIMIT, LIP, MASS, MID, RADIUS, TUBE,
                                    Trial, initial, system)

EPS = 1.e-5  # N, numerical cutoff used to mark contact, not a holding criterion


def contacts(model, state):
    """Forces on the article, positive lift towards USB. Moments about the moving hinge."""
    ring = np.zeros(3)
    backing = np.zeros(3)
    guide = np.zeros(3)
    point = np.zeros(3)
    torque = normal = force = overlap = peak = 0.
    wrench = np.empty(6)
    for k, contact in enumerate(state.contact):
        i, j = model.geom_bodyid[contact.geom]
        mj.mj_contactForce(model, state, k, wrench)
        if wrench[0] <= 0.:
            continue
        overlap = max(overlap, -1000*contact.dist)
        frame = contact.frame.reshape(3, 3)
        f = wrench[:3] @ frame
        if 4 in (i, j):  # probe
            f *= 1 if i == 4 else -1
            if 3 in (i, j):  # force on the ring
                ring += f
                force += wrench[0]
                point += wrench[0]*contact.pos
                arm = np.cross(state.xaxis[2], contact.pos-state.xanchor[2])*1000
                torque += arm @ f
                normal += (arm @ frame[0])*wrench[0]*(1 if i == 4 else -1)
            elif 1 in (i, j):
                backing += f
            else:
                raise ValueError('Probe ran into the guide')
            peak = max(peak, np.linalg.norm(f))
        elif 0 in (i, j):
            guide += f if i == 0 else -f
        else:
            raise ValueError('Unexpected internal contact')
    return (ring, backing, guide, force, point*1000/force if force else None,
            torque, normal, overlap, peak)


def simulate(case: Trial, *, replay=False):
    model = system(case)
    state = mj.MjData(model)
    if [model.body(i).name for i in range(1, 5)] != ['article', 'swivel', 'ring', 'probe']:
        raise ValueError('Fixture topology changed')
    commands, speeds = initial(case, state)
    n = len(commands)
    frames = []
    steps = np.zeros((n, 18))
    first = None
    worst_momentum = 0.
    m0 = None
    impulse = np.zeros(3)
    highest = 0.
    origin = None
    separated = cleared = False
    for i, (p, velocity) in enumerate(zip(commands, speeds)):
        f = K*(p-state.qpos[9:])+DAMPING*(velocity-state.qvel[8:])
        state.qfrc_applied[8:] = f*min(1., LIMIT/max(np.linalg.norm(f), 1.e-12))
        # mj_step2 changes qpos and qvel, but not the transforms and contacts
        # of this step. Read the corresponding coordinates before advancing.
        mj.mj_step1(model, state)
        mj.mj_subtreeVel(model, state)
        before = state.qpos.copy()
        momentum = MASS*state.subtree_linvel[1]
        if origin is None:
            origin = state.subtree_com[1, 1]
        com_rise = 1000*(origin-state.subtree_com[1, 1])
        if m0 is None:
            m0 = momentum.copy()
        worst_momentum = max(worst_momentum, np.linalg.norm(momentum-m0-impulse))
        mj.mj_step2(model, state)
        ring, backing, guide, fn, point, moment, normal, gap, peak = contacts(model, state)
        impulse += (ring + backing + guide + [0., MASS*G, 0.])*case.dt
        # Entire slab must leave the guide, including the pitched camera end.
        y = state.xmat[1].reshape(3, 3)[1]
        slab_end = 1000*before[1] + y @ MID + np.abs(y) @ HALF
        # Bound the tube including roll of a suspended block. This circle
        # also encloses the polygonal centreline.
        uy, vy = state.xmat[3].reshape(3, 3)[1, :2]
        ring_end = 1000*state.xanchor[2, 1] + RADIUS*(np.hypot(uy, vy)-vy) + TUBE
        clearance = LIP-max(slab_end, ring_end)
        angle = degrees(before[8])
        rise = -1000*before[1]
        work = moment*(state.qpos[8]-before[8])
        steps[i] = (rise, angle, degrees(before[7]), -ring[1], -backing[1], -guide[1],
                    np.linalg.norm(guide), np.linalg.norm(backing), fn, moment, normal, work,
                    clearance, gap, peak, np.linalg.norm(ring+backing), com_rise, -momentum[1])
        highest = max(highest, rise)
        falling = case.control == 'draw' and i*case.dt < 2.7 and highest-rise >= 20.
        # Keep *every* change of load during the draw, even a short
        # recontact between two zero-force samples. The guide reaction and
        # probe-to-backing contact are measured separately throughout.
        now_separated = case.control == 'draw' and highest >= 1. and fn <= EPS
        transition = now_separated != separated
        separated = now_separated
        exit_guide = case.guided and clearance > 0. and not cleared
        cleared |= exit_guide
        new = fn > EPS and first is None
        if new:
            first = (i, angle, moment, normal, fn, point.tolist())
        if replay and (new or i%round(.01/case.dt) == 0 or i == n-1 or transition or exit_guide or falling):
            frames.append([round(i*case.dt*1000, 4), *(before[:3]*1000), *before[3:7],
                           degrees(before[7]), angle, *(before[9:]*1000), -ring[1],
                           -backing[1], -guide[1], moment, fn, clearance,
                           point.tolist() if fn > EPS else None, normal, com_rise])
        if falling:
            steps = steps[:i+1]
            break
    if np.any(state.warning.number) or not np.isfinite(steps).all():
        raise ValueError('Numerical failure in fixture')
    (lift, angle, swivel, up, base, stop, guide, panel, fn, moment, normal, work,
     clear, gap, peak, total, com, momentum) = steps.T
    result = dict(peak_mm=lift.max(), final_mm=lift[-1],
                  com_peak_mm=com.max(), com_final_mm=com[-1], angle_deg=[angle.min(), angle.max()],
                  yaw_deg=[swivel.min(), swivel.max()], peak_N=total.max(), patch_peak_N=peak.max(),
                  max_depth_mm=gap.max(), momentum_error_Ns=worst_momentum,
                  duration_s=len(steps)*case.dt, first=None, hold=None)
    if first is not None:
        i, initial_angle, tau, tau_normal, force, xyz = first
        result['first'] = dict(time_s=i*case.dt, angle_deg=initial_angle, torque_Nmm=tau,
                               normal_Nmm=tau_normal, compression_N=force, point_mm=xyz)
        # Separate opening work by the moving probe from motion after separation,
        # gravity driving an unforced turn or contact braking a closing hoop.
        drive = (np.diff(angle, append=angle[-1]) > 0) & (moment > 0)
        result['opening_work_mJ'] = work[drive].sum()
        result['closing_work_mJ'] = work[(moment<0) & (work>0)].sum()
        if case.guided:
            end = np.flatnonzero(clear > 0.)
            result['guide_max_angle_deg'] = angle[:end[0] if end.size else len(steps)].max()
        result['initial_change_deg'] = angle[min(i+round(.015/case.dt), len(steps)-1)]-initial_angle
        result['first_15ms_Nmm_s'] = moment[i:i+round(.015/case.dt)].sum()*case.dt
    # A fall truncates the observation. The last recorded step is not
    # followed by an inferred recontact at the planned end of the command.
    stop_at = min(len(steps),round(2.7/case.dt)) if case.returning else len(steps)
    leaving = np.flatnonzero(clear[:stop_at] > 0.)
    raised = np.flatnonzero(lift[:stop_at] >= 1.)
    if case.control == 'draw':
        result['free_at_s'] = leaving[0]*case.dt if leaving.size else None
        if raised.size:
            on_way = slice(raised[0], stop_at)
            lost = np.flatnonzero(fn[on_way] <= EPS)
            # Half-open intervals end at the first resumed compression, or
            # at the end of the observation if the hoop is still unloaded.
            absent = np.r_[False, fn[on_way] <= EPS, False]
            edges = np.flatnonzero(absent[1:] != absent[:-1]).reshape(-1, 2)+raised[0]
            result['interruptions'] = [
                dict(lost_ms=begin*case.dt*1000,
                     resumed_ms=end*case.dt*1000 if end < stop_at else None,
                     duration_ms=(end-begin)*case.dt*1000)
                for begin,end in edges
            ]
            result['loss_after_1mm_ms'] = len(lost)*case.dt*1000
            result['first_loss_s'] = (raised[0]+lost[0])*case.dt if lost.size else None
            result['backing_peak_N'] = panel[on_way].max()
        if leaving.size:
            # From the first millimetre to the first completely clear pose,
            # account for every vertical impulse, including the guide drag.
            if not raised.size or raised[0] >= leaving[0]:
                raise ValueError('Unordered draw events')
            portion = slice(raised[0], leaving[0])
            duration = (leaving[0]-raised[0])*case.dt
            result['withdrawal'] = dict(
                duration_s=duration, mean_ring_N=up[portion].mean(),
                mean_backing_N=base[portion].mean(), mean_guide_N=stop[portion].mean(),
                weight_N=MASS*G, net_from_momentum_N=(momentum[leaving[0]]-momentum[raised[0]])/duration,
                gravity_gain_mJ=MASS*G*(com[leaving[0]]-com[raised[0]]))
            unsupported = slice(leaving[0], stop_at)
            result['after_exit'] = dict(min_clear_mm=clear[unsupported].min(),
                                        guide_peak_N=guide[unsupported].max(),
                                        backing_peak_N=panel[unsupported].max(),
                                        min_normal_N=fn[unsupported].min())
    if len(steps) == n and case.control != 'lever':
        held = slice(stop_at-round(.4/case.dt), stop_at)
        result['hold'] = dict(clearance_mm=clear[held].min() if case.control == 'draw' else None,
                              ring_up_N=up[held].mean(),
                              backing_up_N=base[held].mean(), guide_peak_N=guide[held].max(),
                              minimum_contact_N=fn[held].min(), travel_mm=np.ptp(lift[held]),
                              angle_range_deg=np.ptp(angle[held]))
        if case.returning:
            result['return'] = dict(rise_mm=lift[-1], angle_deg=angle[-1],
                                    guide_up_N=stop[-1], ring_N=fn[-1])
    return result, frames
