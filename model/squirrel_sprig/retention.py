"""Can gravity alone withdraw a rigid key across its nominal clearance?

In (u, y, n) coordinates, u is outward and n is up the normal to the
guide. See notes/load.md for the rotation and potential-energy bounds.
"""
import json
from pathlib import Path

import cadquery as cq
import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull

from bending import DIRECTION, ROOT, N, Y
from brush import BED, C, KEY, ROOM, S
from clear import pair
from loadcase import GRAVITY, edge_clearance
from paths import digest

HERE = Path(__file__).resolve().parent
AXES = np.array([DIRECTION, Y, N])
CORNERS = np.column_stack([BED - KEY[:, 1], KEY[:, 0]])
DEPTH = 18.
TRAVEL = 6.
THETA = np.deg2rad(7.)
WITNESS = .08


def prism(start, end, room):
    plane = cq.Plane(tuple(ROOT + start * DIRECTION), tuple(Y), tuple(DIRECTION))
    outline = cq.Workplane(plane).polyline([tuple(v) for v in CORNERS]).close()
    if room:
        outline = outline.offset2D(room, kind='intersection')
    return outline.extrude(end - start).val()


def check_faces(body, tail):
    # Require the entire wall and base, not just the vertices of each lip.
    ring = prism(-WITNESS, DEPTH, ROOM + WITNESS).cut(prism(0., DEPTH + .1, ROOM))
    stem = prism(.85, 24.2, 0.)
    clear = prism(.001, DEPTH, ROOM - .001)
    checks = {'missing_wall': ring.cut(body), 'missing_key': stem.cut(tail),
              'blocked_space': clear.intersect(body)}
    if any(not diff.isValid() or diff.Solids() for diff in checks.values()):
        raise ValueError('The delivered STEP pair does not contain the assumed guide and stem')
    return dict(depth_mm=DEPTH, witness_mm=WITNESS, ring_mm3=ring.Volume(),
                key_mm3=stem.Volume(), residual_mm3={k: v.Volume() for k, v in checks.items()})


def envelope(room):
    """Outer bounds for translation, tilt components and roll in the guide."""
    error = 1 - np.cos(THETA)
    reach = np.max(np.linalg.norm(CORNERS, axis=1)) * np.sin(THETA)
    start = max(.86, (reach + .01) / np.cos(THETA))
    end = DEPTH - TRAVEL - reach - .01
    if not start < end <= 24.2:
        raise ValueError('No two usable sections in the straight part of the key')
    planes = ConvexHull(CORNERS).equations
    rows, rhs = [], []
    for u in (start, end):
        for y, n in CORNERS:
            # Unknowns are offset_y, offset_n, (R u)_y, (R u)_n,
            # and sin(angle) times the axial component of the rotation axis.
            for py, pn, b in planes:
                rows.append([py, pn, u * py, u * pn, -py * n + pn * y])
                rhs.append(room - (py * y + pn * n + b) + error * np.hypot(y, n))

    def minimum(coefficients):
        result = linprog(coefficients, A_ub=rows, b_ub=rhs, bounds=(None, None))
        if not result.success:
            raise ValueError(result.message)
        return result.fun

    bounds = [max(-minimum(c), -minimum(-c)) for c in np.eye(5)]
    norm = np.linalg.norm(bounds[2:])

    def rise(centre, s=S, c=C):
        u, y, n = AXES @ (centre - ROOT)
        motion = minimum([0., c, -s * y, c * u - s * n, c * y])
        loss = error * (s * abs(u) + (s + c) * np.hypot(y, n))
        return s * TRAVEL + motion - loss

    return dict(clearance_mm=room, travel_mm=TRAVEL, sections_mm=[start, end],
                limit_degrees=np.rad2deg(THETA), component_bounds=bounds,
                norm_bound=norm, sine_limit=np.sin(THETA),
                angle_bounded=bool(norm + 1e-6 < np.sin(THETA))), rise


def screen(info):
    body, tail = (info['plates'][part] for part in ('body', 'tail'))
    for part in ('body', 'tail'):
        if digest(HERE/f'{part}.step') != info['plates'][part]['exchange']['step_sha256']:
            raise ValueError('Sliced STEP identity changed')
    wall = check_faces(*pair(HERE))
    bounds, rise = envelope(ROOM)
    enlarged, _ = envelope(ROOM + .10)
    wt, wb = tail['model_grams'], body['model_grams']
    centre = np.array(tail['centre_mm'])
    base = np.array(body['centre_mm'])
    hull = np.array(info['support_polygon_mm'])
    samples = []
    for name, state in info['states'].items():
        for pose in state['poses']:
            gravity = pose['gravity']
            total = np.array(gravity['centre_mm'])
            q = ((wb + wt) * total - wb * base) / wt
            heavier = (wb * base + 1.25 * wt * q) / (wb + 1.25 * wt)
            samples.append(dict(action=name, fraction=pose['fraction'], rise_mm=rise(q),
                                margin_heavier_mm=edge_clearance(heavier, hull)))
    height = rise(centre)
    return dict(geometry=wall, envelope=bounds, rest_rise_mm=height,
                work_floor_mJ=height * wt * GRAVITY, samples=samples,
                flat_guide_bound_mm=rise(centre, 0., 1.), enlarged=enlarged)


if __name__ == '__main__':
    source = json.loads((HERE/'notes/evidence.json').read_text())
    print(json.dumps(screen(source), indent=2, allow_nan=False))
