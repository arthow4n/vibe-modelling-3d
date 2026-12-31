"""One possible route past Flick's sill. The real release was not filmed."""
import json
from math import cos, radians, sin
import sys

import numpy as np

from execution.identity import digest
from model.squirrel_flick import motion, operate

EDGE = 29.12
PLAY = .14
PITCH = 20.75
TALL = (34., 76., 44.)   # stress posture within the three stops, outside the film


def centre(build, angles, chain=motion.chain, side=motion.SIDE, stub=False):
    """Repose the deposited material of the brush, excluding brim, support or block."""
    keys = ('stem', 'stub') if stub else operate.NAMES
    points = np.array([build[k]['path_centre_mm'] for k in keys])
    weights = np.array([build[k]['line_area_mm2'] for k in keys])
    for i, ((p, a), (q, b)) in enumerate(zip(chain(motion.PRINT), chain(angles), strict=True), 1):
        if i >= len(points):
            break
        c, s = cos(radians(b-a)), sin(radians(b-a))
        points[i, :2] = q + np.array([[c, -s], [s, c]]) @ (points[i, :2]-p)
    x, z, h = np.average(points, axis=0, weights=weights)
    return np.array([x, side-h, z])


def compare():
    old = json.loads((operate.DIR/'beds.json').read_text())['plates']
    for name in ('body', 'tail', 'trial'):
        if digest(operate.DIR/f'{name}.step') != old[name]['step_sha256']:
            raise ValueError(f'Check original Flick {name}')
    body, = operate.components('body')
    stem, *rest = operate.components('tail')
    angles = [0., 1., 2., 3., 4., 6., 8., 10., 12., 14., 16., 18., 20., PITCH]
    draws = [.3, .7, 1., 2., 3., 4., 6., 9., 12., 15., 19., 24.]
    def test(piece, pitch, dx):
        pose = motion.upright(piece).rotate((EDGE, 0, 10), (EDGE, 1, 10), pitch)
        overlap = body.intersect(pose.translate((dx, 0, 0))).Volume()
        print(pitch, dx, overlap, file=sys.stderr, flush=True)
        return overlap

    attempted = test(stem, 0, 2.)
    if attempted < 1:
        raise ValueError('Flick should still block a straight draw')
    samples = [(0., 0.)] + [(a, PLAY) for a in angles] + [(PITCH, d) for d in draws]
    worst = max(test(stem, a, d) for a, d in samples)
    # The other three parts ride up past the body. Under this rearward
    # pitch their side silhouettes must stay above or behind the body.
    chain = motion.from_bed([stem, *rest], TALL)
    # A horizontal or vertical axis can miss separation just above
    # the haunch. Project both solids along the diagonal as well.
    def diagonal(part):
        return part.rotate((0, 0, 0), (0, 1, 0), 45).BoundingBox()

    bounds = body.BoundingBox()
    corner = diagonal(body).xmax
    margin = 1e6
    for part in chain[1:]:
        for a, d in samples:
            piece = motion.upright(part).rotate((EDGE, 0, 10), (EDGE, 1, 10), a)
            q = piece.BoundingBox()
            margin = min(margin, max(q.zmin-bounds.zmax, q.xmin+d-bounds.xmax,
                                     diagonal(piece).xmin + d/2**.5 - corner))
    if worst > 1e-6 or margin < 0:
        raise ValueError((worst, margin))
    records = {}
    for key, turns in [('film_1076', motion.POSES[6][1]), ('upright_stress', TALL),
                       ('all_stops', motion.TRAVEL), ('short_trial', TALL)]:
        stub = key == 'short_trial'
        build = old['trial' if stub else 'tail']['build']
        cg = centre(build, turns, stub=stub)
        x, h = cg[0]+PLAY-EDGE, cg[2]-10
        max_rise = np.hypot(x, h)-h if x < 0 else 0.
        records[key] = dict(angles_deg=list(turns[:1] if stub else turns),
            cg_mm=cg.round(5).tolist(), rear_lever_mm=round(float(x), 5),
            height_above_edge_mm=round(float(h), 5),
            peak_rise_mm=round(float(max_rise), 5),
            height_change_mm=round(float(h*(cos(radians(PITCH))-1)-x*sin(radians(PITCH))), 5))
    if records['upright_stress']['rear_lever_mm'] <= 0 or records['upright_stress']['height_change_mm'] >= 0:
        raise ValueError('Missing downhill counterexample')
    return dict(pivot_xz_mm=[EDGE, 10.], shift_mm=PLAY, pitch_deg=angles, then_draw_x_mm=draws,
                straight_2mm_interference_mm3=round(attempted, 5), max_pitch_draw_interference_mm3=worst,
                other_links_box_margin_mm=round(margin, 5), loads=records)


if __name__ == '__main__':
    print(json.dumps(compare(), indent=2))
