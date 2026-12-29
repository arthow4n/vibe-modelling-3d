"""Transfer gross non-thumb shape, with explicit differences in hand size.

Use camera landmarks or glove kinematics whose axes and times you can
audit. These angles describe directions and bends of digit segments. They
are not interchangeable with MyoArm angles or with a glove's joint names.
"""
import numpy as np
from scipy.optimize import least_squares

from examples.fit.contact_pose import palm_axes
from examples.fit.coordination import FLEXION, Coordination


def profile(wrist, fingers, side, *, bases=None):
    """Return angles in radians for index through little, each MCP, PIP, DIP.

    Each row describes the MCP-to-DIP direction in the palm (flexion and
    radial deviation), then the unsigned change of direction at the PIP.
    A compound bend can have the same silhouette as a straight finger.
    Use fixed knuckle bases for a glove with offset, moving MCP centres.
    """
    p = np.asarray(fingers, dtype=float)
    if p.shape != (4, 3, 3) or not np.isfinite(p).all():
        raise ValueError('Specify MCP, PIP and DIP for each finger')
    if bases is None:
        bases = p[:, 0]
    frame = palm_axes(wrist, *np.asarray(bases)[[0, 1, 3]], side)
    links = np.diff(p, axis=1)
    lengths = np.linalg.norm(links, axis=2)
    if np.any(lengths < 1e-8):
        raise ValueError('Coincident finger joints')
    a, b = np.moveaxis(links / lengths[:, :, None], 1, 0)
    bend = np.arccos(np.clip(np.sum(a * b, axis=1), -1, 1))
    u, v, w = frame @ (p[:, 2] - p[:, 0]).T
    return np.column_stack((np.arctan2(u, w), np.arctan2(v, w), bend))


def finger_profile(arm, setup, side, q):
    xyz, _ = arm.pose(setup, side, q)
    mcp = arm.radius + np.arange(13, 26, 4)
    return profile(xyz[arm.radius+1], xyz[mcp[:, None] + np.arange(3)], side)


def seed_fingers(arm, setup, side, q, observed, *, scale, freedom, coordination):
    """Estimate a start posture from a 4 by 3 profile.

    scale is a fitting allowance in radians. freedom gives the seed
    preference in radians at each MCP flexion, MCP spread and PIP. Keep
    distal flexion (not observed), the thumb and arm as supplied. The
    result needs the same collision and task checks as any other guess.
    """
    ref = np.asarray(observed, dtype=float)
    seed = np.asarray(q, dtype=float)
    arm.pose(setup, side, seed)
    spread = np.broadcast_to(np.asarray(freedom, dtype=float), (4, 3)).ravel()
    if (ref.shape != (4, 3) or not np.isfinite(ref).all() or
            not np.isfinite(np.r_[scale, coordination, spread]).all() or
            not (scale > 0 and coordination >= 0 and np.all(spread > 0))):
        raise ValueError('Expected finite finger observations and positive fitting scales')
    active = (np.arange(11, 27, 4)[:, None] + np.arange(3)).ravel()
    prior = Coordination()

    def pose(x):
        result = seed.copy()
        result[active] = x
        return result

    def residual(x):
        angles = pose(x)
        delta = finger_profile(arm, setup, side, angles) - ref
        return np.r_[np.arctan2(np.sin(delta), np.cos(delta)).ravel() / scale,
                     (x - seed[active]) / spread, coordination * prior.cost(angles[FLEXION])]

    fit = least_squares(residual, seed[active], bounds=arm.bounds[active].T)
    return pose(fit.x)
