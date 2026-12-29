"""Compare two regrips, holding the job constant.

These are observations about an action. Shorter travel can sacrifice
clearance or sight of the control. Nothing here estimates comfort.
"""
import numpy as np


def describe(points):
    """Match a recorded gesture to the equivalent simulated events.

    First axis is acting and bracing hand, second is acquisition, end of
    turn, free reset and reacquisition. For each hand supply the wrist,
    MCP2, MCP3, MCP5 and two tracked fingertips in that order, in mm.
    Use actual camera frames to select the events and inspect tracking.
    """
    p = np.asarray(points, float)
    if p.shape != (2, 4, 6, 3) or not np.isfinite(p).all():
        raise ValueError('Expected both hands at four grip events')

    def unit(v):
        lengths = np.linalg.norm(v, axis=-1, keepdims=True)
        if np.min(lengths) < 1e-6:
            raise ValueError('Degenerate palm landmarks')
        return v / lengths

    def frame(hand):
        along = unit(hand[:, 2]-hand[:, 0])
        up = unit(np.cross(hand[:, 1]-hand[:, 3], along))
        return np.stack([along, up, np.cross(along, up)], axis=1)

    def rotation(bases):
        cosine = (np.sum(bases[0]*bases[1])-1)/2
        return round(float(np.rad2deg(np.arccos(np.clip(cosine, -1, 1)))), 2)

    def displacement(track):
        return round(float(np.linalg.norm(track[2]-track[1])/size), 3)

    active, base = p
    a, b = frame(active), frame(base)
    size = np.median(np.linalg.norm(active[:, 2]-active[:, 0], axis=1))
    mid = active[:, 4:6].mean(axis=1)
    gap = np.linalg.norm(active[:, 4]-active[:, 5], axis=1)
    # A moving support can carry the entire scene through the camera.
    # The bracing palm is a proxy for the base, never a tracked object.
    relative = np.einsum('ijk,ik->ij', b, mid-base[:, 0])
    # Compare the palm frames directly. Subtracting the magnitudes of
    # two separate rotations would lose their axes and directions.
    relative_axes = a @ b.transpose(0, 2, 1)
    return dict(sizeMM=round(float(size), 2), activeDegrees=rotation(a), baseDegrees=rotation(b),
                relativeDegrees=rotation(relative_axes),
                gapMM=gap[1:].round(2).tolist(), reset=displacement(mid),
                relativeReset=displacement(relative))


def same_purchases(first, second, *, tolerance):
    """Control a reset experiment. Reject comparisons that changed the grip.

    Supply two study results for one action on the same mechanism, with
    the same number of holds and the same sampling under load. Compare all
    arm and hand landmarks in mm. Separately check object states, loads
    and clearance. This does not check the validity of either trajectory.
    """
    def loaded(data):
        result, = data['results'].values()
        return [(result['object'], result['support']['object'], result['side'], hold['digits'],
                 [(r['hand']['side'], [r['hand']['arm']['elbow'], *r['hand']['P']])
                  for r in data['limbs'] if hold['acquire'] <= r['at'] <= hold['release']])
                for hold in result['holds']]

    a, b = loaded(first), loaded(second)
    if not (tolerance >= 0 and np.isfinite(tolerance) and len(a) == len(b) >= 2):
        raise ValueError('Check the grips and comparison tolerance')
    peak = 0.
    for x, y in zip(a, b, strict=True):
        if x[:4] != y[:4] or not x[4] or [r[0] for r in x[4]] != [r[0] for r in y[4]]:
            raise ValueError('Changed loaded intervals')
        delta = np.subtract([r[1] for r in x[4]], [r[1] for r in y[4]])
        distance = np.linalg.norm(delta, axis=2).max()
        if not distance <= tolerance:
            raise ValueError(f'Changed loaded hand or arm by {distance} mm')
        peak = max(peak, float(distance))
    return peak
