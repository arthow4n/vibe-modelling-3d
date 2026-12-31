"""One-sided first touch on a commercial-size torus. No arm or prescribed fold."""
from math import cos, radians, sin
import numpy as np

from model.pixel_harbour.control import reference


def height_clear(points, rect, radius):
    lo, hi = np.array(rect[::2]), np.array(rect[1::2])
    return np.linalg.norm(points-np.clip(points, lo, hi), axis=-1) >= radius-1.e-9


def contact(cfg, direction, radius, sink, outside, offset=0.):
    """Minimum friction demand at sampled tangencies. A free yaw may also spin."""
    # Local +Y is the zero-swivel direction toward the camera. The two
    # strategies approach the same side of the hole from different sides.
    a = radians(direction+offset)
    reach = np.array([sin(a), cos(a), 0.])
    radial = reach if outside else -reach
    a = radians(direction)
    travel = np.array([sin(a), cos(a), 0.])
    drive = travel if outside else -travel
    down = np.array([0., 0., -1.])
    pivot = np.array(cfg['pivot'])
    r, t = cfg['radius'], cfg['tube']
    yaw = np.deg2rad(np.arange(0., 360., 5.))
    local_y = np.stack([-np.sin(yaw), np.cos(yaw), np.zeros_like(yaw)], axis=1)
    axis = np.stack([-np.cos(yaw), -np.sin(yaw), np.zeros_like(yaw)], axis=1)
    # First contact as the pad reaches the tube. Positive beta means
    # the pad is higher than the centre of the tube and pushes down.
    beta = np.deg2rad(np.arange(-40. if outside else 0., 90., .25))
    sn, cs = np.sin(beta)[:, None], np.cos(beta)[:, None]
    n = cs*radial+sn*down
    centreline = -r*(local_y[:, None, :]+reach)
    point = centreline-t*n
    centre = pivot+centreline-(t+radius)*n
    ok = height_clear(centre, cfg['hinge'], radius)
    for k in ('body', 'mount'):
        ok &= height_clear(centre, cfg[k], radius-sink)
    if not outside:
        ok &= (t+radius)*cs[:, 0] <= r
    # The first contact may not be buried inside the fixed hinge.
    ok &= height_clear(pivot+point, cfg['hinge'], .001)
    # tau = (axis cross point) dot force. Optimise the tangent over
    # the entire friction disc first, then restrict to horizontal slip.
    arm = np.cross(axis[:, None, :], point)
    normal = np.sum(arm*n, axis=-1)
    cone = np.linalg.norm(arm-normal[..., None]*n, axis=-1)
    tangent = drive-n*(n@drive)[:, None]
    length = np.linalg.norm(tangent, axis=1, keepdims=True)
    tangent /= np.where(length > 1.e-9, length, 1.)
    slip = np.sum(arm*tangent, axis=-1)
    # A purely normal horizontal motion gives no tangential slip.
    assert np.max(np.abs(np.sum(n*tangent, axis=-1))) < 1.e-10
    assert np.max(slip-cone) < 1.e-9
    # The contact radius along the normal cannot change that normal's moment.
    analytic = -r*(1+local_y@reach)[:, None]*sn[:, 0]
    assert np.max(np.abs(normal-analytic)) < 1.e-8
    assert np.all(normal[:, beta > 0] <= 1.e-8)
    def minimum(gain):
        need = np.full(gain.shape, np.inf)
        np.divide(-normal, gain, out=need, where=(gain > 1.e-8) & ok)
        need[(normal > 1.e-8) & ok] = 0.
        return need.min(axis=1)
    demand = np.stack([minimum(cone), minimum(slip)])
    free = ((normal > 1.e-8) & ok).any(axis=1)
    return demand, free


if __name__ == '__main__':
    cfg = reference()
    for radius in (7.5, 13.2, 18.7):
        for sink in (0., 1.5, 3.):
            for direction in (0, 24, -24):
                trials = [contact(cfg, direction, radius, sink, d) for d in (True, False)]
                needs = np.minimum(trials[0][0], trials[1][0])
                counts = [((a < .5-1.e-8).sum(axis=1)).tolist() for a, _ in trials]
                either = [((needs < mu-1.e-8).sum(axis=1)).tolist() for mu in (.3, .5, .8)]
                free = int((trials[0][1] | trials[1][1]).sum())
                print('radius, sink, direction', radius, sink, direction, 'normal only', free,
                      'at .5 outside / inside', counts, 'either .3/.5/.8', either,
                      'min needed', np.round(needs.min(axis=1), 3))

    # Grant a change of contact location on either side while the actual
    # finger is still moving along the original approach. Do not prescribe
    # that the hand can find this position, or that a reaction is available.
    for radius in (7.5, 13.2, 18.7):
        for direction in (0, 24, -24):
            options = [contact(cfg, direction, radius, 1.5, d, offset)
                       for offset in range(-30, 31, 5) for d in (True, False)]
            best = np.minimum.reduce([need for need, _ in options])
            free = np.logical_or.reduce([f for _, f in options])
            print('offsets radius, direction', radius, direction, 'normal only', int(free.sum()),
                  'either .3/.5/.8', [((best < mu-1.e-8).sum(axis=1)).tolist() for mu in (.3, .5, .8)])
