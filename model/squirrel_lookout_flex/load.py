"""Static whole-brush load on actual STEP seats. No grip or bearing friction."""
import json
from math import cos, radians, sin

import numpy as np

from model.squirrel_flick.operate import NAMES
from model.squirrel_lookout.balance import contact
from model.squirrel_lookout.bed import foot_distance
from model.squirrel_lookout_flex.loose import TALL
from model.squirrel_lookout_flex.motion import DIR, FIT, PIVOT, PIVOT_LINE, SIDE, UNLOCK, chain, installed, motion
from model.squirrel_lookout_flex.parts import components
from physical_analysis.statics import PointContact, PointLoad, equilibrium


def supports(body, stem):
    up = np.array([0., 0., 1.])
    ground, sole, pin = [], [], []
    def add(group, point, normal):
        contact(stem, point, normal)
        contact(body, point, -normal)
        group.append(PointContact('tail', tuple(point), tuple(normal), 0., other='body'))
    for side in (-1, 1):
        for x, y in ((-28., 10.), (22., 13.)):
            p = np.array([x, side*y, 0.])
            contact(body, p, up)
            ground.append(PointContact('body', tuple(p), tuple(up), 0.))
        for x in (1.7, 3.2):
            add(sole, PIVOT+np.array([x, side*1.5, -FIT.heel]), up)
        # Each pin has a 45 degree chamfer. The two inward reactions
        # on the matching ledges cancel sideways and act downwards.
        h = 1.65
        add(pin, PIVOT+np.array([.21, side*h, FIT.cheek-FIT.radius-h]),
            np.array([0., -side, -1.])/2**.5)
    return ground, sole, pin


def brush(build):
    """Exact centroid as a sum of three rotating lever arms, plus the stem.

    Bound each X contribution over its entire heading interval. Discarding
    correlations can only expand that interval. Axial Y does not change.
    """
    cg = np.array([build[k]['feed_centre_mm'] for k in NAMES])
    m = np.array([build[k]['feed_g'] for k in NAMES])
    origin = np.array([p for p, _ in chain(motion.PRINT)])
    base = (m[0]*cg[0, :2]+m[1:].sum()*origin[0])/m.sum()
    spans = (cg[1:, :2]-origin)*m[1:, None]
    for i in range(2):
        spans[i] += (origin[i+1]-origin[i])*m[i+2:].sum()
    u = (spans[:, 0]+1j*spans[:, 1])/m.sum()
    y = SIDE-np.average(cg[:, 2], weights=m)
    def pose(bends):
        q = np.radians(np.cumsum(np.subtract(motion.PRINT, bends)))
        d = np.exp(1j*q) @ u
        return np.array([base[0]+d.real, y, base[1]+d.imag])
    bounds = np.array([base[0], base[0]])
    for r, high, low in zip(np.abs(u), np.angle(u)+np.radians(np.cumsum(motion.PRINT)),
                            np.angle(u)+np.radians(np.cumsum(np.subtract(motion.PRINT, motion.TRAVEL))),
                            strict=True):
        values = [cos(low), cos(high)]
        values += [(-1.)**i for i in range(int(np.ceil(low/np.pi)), int(np.floor(high/np.pi))+1)]
        bounds += r*np.array([min(values), max(values)])
    return pose, bounds


def load(plates):
    body, = components(plates['body']['name'])
    ground, sole, pin = supports(body, installed(components('tail')[0]))
    b, t = plates['body'], plates['tail']
    pose, (lo, hi) = brush(t['build'])
    still = np.array(b['build']['body']['feed_centre_mm'])
    weight = lambda g: g*.00980665
    static = PointLoad('body', tuple(still), (0., 0., -weight(b['part_g'])))
    def reactions(cg, factor=1., control=False):
        loads = [static, PointLoad('tail', tuple(cg), (0., 0., -weight(t['part_g'])*factor))]
        result = equilibrium(loads, ground+sole+pin)
        if result.status != 'possible':
            raise ValueError((cg, result))
        forces = np.linalg.norm(result.forces_N, axis=1)
        data = dict(sole_N=round(float(forces[4:8].sum()), 5),
                    each_journal_N=np.round(forces[8:], 5).tolist())
        if control:
            data['no_ledge'] = equilibrium(loads, ground+sole).status
            data['no_heel'] = equilibrium(loads, ground+pin).status
            if (data['no_ledge'], data['no_heel']) != ('impossible', 'impossible'):
                raise ValueError('The upright load needs both kinds of restraint')
        return data

    cases = {}
    for key, bends in [*motion.POSES, ('as_printed', motion.PRINT),
                       ('upright_stress', TALL), ('all_stops', motion.TRAVEL)]:
        cg = pose(bends)
        if not lo <= cg[0] <= hi:
            raise ValueError('Load escaped X bounds')
        x, _, h = cg-PIVOT_LINE
        angle = min(radians(UNLOCK), np.arctan2(x, h))
        rise = x*sin(angle)+h*(cos(angle)-1)
        cases[str(key)] = dict(bends_deg=bends, cg_mm=cg.round(5).tolist(),
            gravity_moment_Nmm=round(float((cg[0]-PIVOT[0])*weight(t['part_g'])), 5),
            peak_rise_on_rock_mm=round(float(rise), 5),
            **reactions(cg, control=key in [1076, 1078, 'upright_stress', 'all_stops']))
    # With vertical gravity the wrench is affine in X. At constant Y,
    # interpolating two feasible contact solutions covers every X between.
    hull = np.array(b['paw_hull'])
    extremes = []
    for x in [lo, hi]:
        cg = pose(motion.FOLD)
        cg[0] = x
        for factor in (1., 1.05):
            g = t['part_g']*factor
            centre = (cg*g+still*b['part_g'])/(g+b['part_g'])
            margin = foot_distance(hull, centre[None, :])
            if margin <= 0 or x <= PIVOT_LINE[0]:
                raise ValueError((margin, x))
            extremes.append(dict(x_mm=round(float(x), 5), tail_mass_factor=factor,
               paw_margin_mm=round(margin, 5), **reactions(cg, factor)))
    return dict(body_g=b['part_g'], tail_g=t['part_g'], weight_N=round(weight(t['part_g']), 6),
                seam_points_mm=[np.round(c.point_mm, 6).tolist() for c in sole+pin],
                cases=cases, continuous_bounds=extremes)


if __name__ == '__main__':
    print(json.dumps(load(json.loads((DIR/'notes/beds.json').read_text())), indent=2))
