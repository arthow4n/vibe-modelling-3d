"""Smooth, stationary torus against a moving spherical tip. No hand, mesh or solver.

For each straight stroke piece solve for the first intersection of the ball
centre and the tube inflated by the ball radius. Keep both signs of torque.
"""
from itertools import product

import numpy as np

from model.pixel_pickup.rig import CENTRE_Y, FLOOR, RADIUS, TUBE, Trial


def dot(a, b):
    return np.sum(a*b, axis=-1)


def crossing(p, d, radius):
    """First distance along a unit ray in the torus frame. Infinity for no hit."""
    if radius >= RADIUS:
        raise ValueError('This ray test requires a through-hole')
    # (|p+sd|² + R² - radius²)² = 4 R² ((x+s dx)² + (y+s dy)²)
    a = dot(p, p) + RADIUS**2-radius**2
    b = dot(p, d)
    r = 4*RADIUS**2
    m = np.zeros((len(p), 4, 4))
    m[:, 1:, :3] = np.eye(3)
    m[:, 0, 0] = -4*b
    m[:, 0, 1] = r*dot(d[:, :2], d[:, :2])-2*a-4*b*b
    m[:, 0, 2] = 2*r*dot(p[:, :2], d[:, :2])-4*a*b
    m[:, 0, 3] = r*dot(p[:, :2], p[:, :2])-a*a
    roots = np.linalg.eigvals(m)
    possible = (np.abs(roots.imag) < 1.e-6) & (roots.real >= -1.e-8)
    return np.min(np.where(possible, roots.real, np.inf), axis=1)


def touch(case, gap, route, angles, *, positions=False):
    """Opening leverage in mm per unit normal force at the first event.

    The hinge is tangent to the circular centreline. A swivel rotates the
    hinge around the *folded* centre. A real stem or bearing could hit earlier.
    """
    if gap < 0:
        raise ValueError('The folded tube already crosses the sheet')
    angle = np.deg2rad(angles)
    tilt = np.deg2rad(case.tilt)
    s, c = np.sin(angle), np.cos(angle)
    x = np.stack([c, s, np.zeros_like(c)], axis=1)
    y = np.stack([-s, c, np.zeros_like(c)], axis=1)
    z = np.array([0., 0., 1.])
    axis = -x
    hinge = [0., CENTRE_Y, FLOOR+gap+TUBE] + RADIUS*y
    basis = np.stack([x, y*np.cos(tilt)-z*np.sin(tilt), y*np.sin(tilt)+z*np.cos(tilt)], axis=1)
    centre = hinge - RADIUS*basis[:, 1]
    if route == 'inside':
        path = [v for _, v in case.path()[:6]]
    elif route == 'outside':
        # Approach the near edge from USB before trying to enter the hole.
        origin = np.array([case.aim, CENTRE_Y, FLOOR+case.radius+.1+case.high])
        path = [origin-34*case.direction+z*20, origin-28*case.direction,
                origin-12*case.direction]
    else:
        raise ValueError(route)
    if min(v[2] for v in path) < FLOOR+case.radius:
        raise ValueError('The probe would hit the floor')
    size = case.radius + TUBE
    point = np.zeros_like(x)
    velocity = np.zeros_like(x)
    found = np.zeros(len(x), bool)
    for start, end in zip(path, path[1:]):
        p = start-centre
        length = np.linalg.norm(end-start)
        v = (end-start)/length
        # The torus lies within its circumscribed ball. Skip distant segments.
        active = ~found & (np.linalg.norm(p, axis=1)<=RADIUS+size+length)
        if not active.any():
            continue
        first = crossing(dot(basis[active], p[active, None]), basis[active] @ v, size)
        hit = first<=length+1.e-8
        mask = np.where(active)[0][hit]
        found[mask] = True
        point[mask] = start + first[hit, None]*v
        velocity[mask] = v

    # q, projection of the probe centre on the circular centreline.
    b = basis[found]
    local = dot(b[:, :2], (point-centre)[found, None])
    q = centre[found] + RADIUS*dot(b[:, :2].transpose(0, 2, 1),
                                  (local/np.linalg.norm(local, axis=1, keepdims=True))[:, None])
    n = (q-point[found])/size
    if np.any(np.abs(dot(n, n)-1.)>1.e-7) or np.any(dot(velocity[found], n)<-1.e-7):
        raise ValueError('Unresolved contact on the smooth tube')
    patch = q - TUBE*n
    arm = np.cross(axis[found], patch-hinge[found])
    push = dot(arm, n)
    # A sliding tip drags the tube along the tangential component of its
    # actual velocity. The cone maximum allows a very different direction.
    slip = velocity[found] - n*dot(velocity[found], n)[:, None]
    speed = np.linalg.norm(slip, axis=1)
    tangent = np.divide(slip, speed[:, None], out=np.zeros_like(slip), where=speed[:, None]>1.e-8)
    available = np.linalg.norm(arm-push[:, None]*n, axis=1)
    result = np.full((len(x), 3), np.nan)
    result[found] = np.column_stack((push, push+case.friction*dot(arm, tangent),
                                     push+case.friction*available))
    if np.any(result[:, 1] > result[:, 2]+1.e-7):
        raise ValueError('Sliding traction exceeded the cone')
    if positions:
        points = np.full((len(x), 6), np.nan)
        points[found] = np.column_stack((point[found], patch))
        return np.column_stack((result, points))
    return result


def map_rows():
    """Only the fully specified reference section is shown in the viewer."""
    sets = []
    for tilt, route, diagonal in product((0,5,10,15), ('inside','outside'), (-15,0,15)):
        case = Trial(tilt, 0, diagonal=diagonal, friction=.50)
        rows = touch(case,.20,route,np.arange(0.,360.,5.),positions=True)
        if not np.isfinite(rows).all():
            raise ValueError('Selected contact unexpectedly missing')
        sets.append(dict(tilt=tilt, route=route, diagonal=diagonal, rows=rows.tolist()))
    return sets


def survey(step):
    angles = np.arange(0., 360., step)
    rows = []
    for tilt, route in product((0, 5, 10, 15), ('inside', 'outside')):
        cases = []
        for diagonal, aim, radius, gap in product((-24,-15,0,15,24), (-3,0,3),
                                                   (6.,6.75,7.5,9.), (0.,.20,.60)):
            case = Trial(tilt, 0, radius=radius, diagonal=diagonal, aim=aim, friction=.50)
            cases.append(touch(case, gap, route, angles))
        trials = np.asarray(cases)
        # One value per swivel. A missing contact never contributes drive.
        yes = trials > 1.e-7
        rows.append(dict(tilt=tilt, route=route, total=len(trials)*len(angles),
                         misses=int(np.isnan(trials[:, :, 0]).sum()),
                         positive=yes.sum(axis=(0, 1)).tolist(),
                         all_at_yaw=yes.all(axis=0).sum(axis=0).tolist(),
                         any_at_yaw=yes.any(axis=0).sum(axis=0).tolist()))
    return rows
