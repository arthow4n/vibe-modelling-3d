"""Screen ideal equalising triangles under a movable flat accessory.

A three-pad triangle on a moment-free central bearing gives each pad
one third of its load. A partly covered triangle cannot balance by itself.
Its middle is outside the segment joining any two vertices. No hard stops
are credited. Use small rotations and ignore horizontal shifts of the pads.
"""
from math import atan, degrees, sqrt

import numpy as np

from model.pixel_bridge.seating import Face, contact, fixtures, upper


def bed(side, phase):
    # Tile the best possible face, even through the camera and grip.
    a = np.array([side, 0.])
    b = np.array([side/2, side*sqrt(3)/2])
    patch = np.array([[0., 0.], a, b])
    corners = np.array([patch, a+b-patch])
    tile = np.mgrid[-13:14, -13:14].reshape(2, -1).T
    grid = (tile+phase)@np.array([a, b])
    cells = (grid[:, None, None, :]+corners).reshape(-1, 3, 2)
    cells = cells[(np.abs(cells) <= [38., 81.]).all(axis=(1, 2))]
    centre = cells.mean(axis=1, keepdims=True)
    # Pad radius 1 mm with its centre 1.4 mm from the adjoining edge.
    return centre+(cells-centre)*(1-2*sqrt(3)*1.4/side)


def profiles(pads):
    x, y = pads.transpose(2, 0, 1)
    for label, dist in [('along', x-5.), ('across', y-5.), ('diagonal', (x+y)/sqrt(2))]:
        # Take the best possible reference plane for all fulcrums.
        # Averaging the three pad errors gives the effective contact
        # height at the centroid for arbitrary rigid body rotations.
        yield label, -.2*np.minimum(1., np.abs(dist)/20.).mean(axis=1)


def evaluate(cells):
    result = []
    extra = [Face(d, 0, x, y, 0) for d in (40, 56) for x in (-5, 0, 5)
             for y in (-10, -15, -20)]
    for face in [*fixtures(), *extra]:
        covered = face.inside(cells.reshape(-1, 2), 1.5).reshape(-1, 3)
        pads = cells[covered.all(axis=1)]
        sites = pads.mean(axis=1)
        _, margin = contact(sites, face)
        if margin is None or margin['residual_mm'] < 2-1.e-8:
            result.append(('balance', face.label, len(pads), 0., 0., 0))
            continue
        for direction, height in profiles(pads):
            planes = upper(sites, height, face)
            slopes = planes[:, :2]
            tilt = degrees(atan(np.linalg.norm(slopes, axis=1).max()))
            rise = face.span(slopes).max()
            result.append((direction, face.label, len(pads), tilt, rise, face.width))
    return result


if __name__ == "__main__":
    for side in (9., 12., 16., 20., 24.):
        for phase in ((0., 0.), (.5, .5)):
            cells = bed(side, phase)
            rows = evaluate(cells)
            missing = [v for v in rows if v[0] == 'balance']
            fail = [v for v in rows if v[3] > .5 or v[4] > .65]
            assert len(rows)+len(missing)*2 == 198*3
            worst = max(rows, key=lambda row: row[3])
            print('side, phase, cells', side, phase, len(cells),
                  'missing/198', len(missing), 'ridge fail/tested', len(fail), len(rows)-len(missing),
                  'bank failures', sum(v[5] >= 60 for v in fail),
                  'worst tilt', round(worst[3], 4), worst[:3], 'first missing', missing[:1], flush=True)
