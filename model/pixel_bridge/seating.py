"""One independent flat-accessory question for both designs. mm, degrees.

The gauge is a solid, with no relief above a hinge or a camera. No downward
magnetic preload is assumed. Loads are normal to the back. A face can touch
only the *highest* land under it. A guaranteed bound for the full assembly
can certify all swivel angles, including those between samples.
"""
from dataclasses import dataclass
from itertools import combinations, product
from math import asin, atan, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tan

import cadquery as cq
import numpy as np
from scipy.spatial import ConvexHull, cKDTree
from scipy.stats import qmc

from model.pixel_bridge.contract import inventory

SPEC = inventory()['gauges']
STEP = .5
TURN = tuple(range(0, 360, SPEC['swivel_step_deg']))


@dataclass(frozen=True)
class Face:
    width: int
    length: int   # zero denotes a circle
    x: float
    y: float
    yaw: float

    @property
    def bank(self):
        return bool(self.length)

    @property
    def label(self):
        shape = f'{self.width}x{self.length}' if self.bank else f'D{self.width}'
        return f'{shape} @ {self.x},{self.y} / {self.yaw}deg'

    @property
    def load(self):
        return SPEC['bank_load_radius_mm' if self.bank else 'disc_load_radius_mm']

    @property
    def axes(self):
        a = radians(self.yaw)
        return np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])

    def inside(self, xy, reserve):
        local = (xy - (self.x, self.y)) @ self.axes
        if self.bank:
            return (np.abs(local) <= np.array([self.width, self.length]) / 2 - reserve).all(axis=1)
        return np.sum(local**2, axis=1) <= (self.width / 2 - reserve)**2

    def span(self, slopes):
        if self.bank:
            return np.abs(slopes @ self.axes) @ [self.width, self.length]
        return self.width * np.linalg.norm(slopes, axis=1)

    def gauge(self, z):
        origin = (self.x, self.y, z)
        work = cq.Workplane('XY', origin=origin)
        if self.bank:
            work = work.rect(self.width, self.length).extrude(9.)
            return work.rotate(origin, (self.x, self.y, z + 1), self.yaw).val()
        return work.circle(self.width / 2).extrude(9.).val()


def fixtures():
    offsets = SPEC['xy_offsets_mm']
    for w, h in SPEC['rectangles_mm']:
        for base, x, y, yaw in product(SPEC['rectangle_centres_y_mm'], offsets, offsets,
                                        SPEC['bank_yaw_deg']):
            yield Face(w, h, x, y + base, yaw)
    for d, (x, y) in product(SPEC['disc_diameters_mm'], product(offsets, repeat=2)):
        yield Face(d, 0, x, y, 0)


def intermediate():
    """Additional off-grid heights. Keep the original gauges and turns intact."""
    shifts = SPEC['xy_offsets_mm']
    a, b = min(shifts), max(shifts)
    positions = SPEC['rectangle_centres_y_mm']
    orientations = SPEC['bank_yaw_deg']
    sequence = qmc.Halton(3, scramble=False)
    sequence.fast_forward(1)  # Skip the shared lower corner.
    shapes = [*SPEC['rectangles_mm'], *((d, 0) for d in SPEC['disc_diameters_mm'])]
    for w, h in shapes:
        lo, hi = (a+min(positions), b+max(positions)) if h else (a, b)
        yaw = max(map(abs, orientations)) if h else 0
        for u, v, t in sequence.random(64):
            yield Face(w, h, round(a+(b-a)*u, 4), round(lo+(hi-lo)*v, 4),
                       round((2*t-1)*yaw, 4))


def coverage(poses):
    """Match exact full footprints and pose keys. A count alone is insufficient."""
    # Do not let the generator under test define the expected coverage.
    spec = inventory()['gauges']
    offsets = spec['xy_offsets_mm']
    shapes = {Face(w, h, x, y+base, yaw)
              for (w, h), base, x, y, yaw in product(
                  spec['rectangles_mm'], spec['rectangle_centres_y_mm'],
                  offsets, offsets, spec['bank_yaw_deg'])}
    shapes.update(Face(d, 0, x, y, 0) for d, x, y in product(
        spec['disc_diameters_mm'], offsets, offsets))
    required = set(product(shapes, range(0, 360, spec['swivel_step_deg'])))
    actual = set(poses)
    if actual != required or len(poses) != len(required):
        example = min((f.label for f, _ in required - actual), default='unexpected or duplicate')
        raise ValueError(f'Incomplete accessory coverage: {example}')


def measure(face, z):
    """Check the solid itself. A right label on a small or relieved tool fails."""
    solid = face.gauge(z)
    level = [f for f in solid.Faces() if f.geomType() == 'PLANE' and
             f.normalAt().z < -.999999 and abs(f.Center().z-z) < 1e-6]
    area = face.width*face.length if face.bank else pi*(face.width/2)**2
    flat = solid.rotate((face.x, face.y, z), (face.x, face.y, z+1), -face.yaw)
    box = flat.BoundingBox()
    error = [box.xlen-face.width, box.ylen-(face.length or face.width), box.zlen-9.,
             box.center.x-face.x, box.center.y-face.y, box.zmin-z,
             solid.Volume()-area*9, sum(f.Area() for f in level)-area]
    if (len(level) != 1 or len(solid.Solids()) != 1 or
            not solid.isValid() or max(map(abs, error)) > .00001):
        raise ValueError(f'Undersized, incomplete or misplaced tool {face.label}')
    return area


def land(part, z):
    """Sample actual upward CAD faces at z. Keep holes and curved boundaries.

    Only credit interior half-mm grid sites with their four neighbour sites on
    the same level. This also erodes the tessellated edge and removes slivers.
    """
    inside = set()
    for face in part.Faces():
        if (face.geomType() != 'PLANE' or face.normalAt().z < .999999 or
                abs(face.Center().z - z) > 1e-5):
            continue
        points, triangles = face.tessellate(.005, .08)
        vertices = np.array([(p.x, p.y) for p in points]) / STEP
        for indices in triangles:
            t = vertices[list(indices)]
            a, b = np.ceil(t.min(axis=0)).astype(int)
            c, d = np.floor(t.max(axis=0)).astype(int)
            grid = np.mgrid[a:c+1, b:d+1].reshape(2, -1).T
            if len(grid):
                diff = np.roll(t, -1, axis=0) - t
                cross = (grid[:, None, 1] - t[:, 1]) * diff[:, 0] - (grid[:, None, 0] - t[:, 0]) * diff[:, 1]
                keep = (cross >= -1e-8).all(axis=1) | (cross <= 1e-8).all(axis=1)
                inside.update(map(tuple, grid[keep]))
    points = [(x, y) for x, y in sorted(inside) if all((x+i, y+j) in inside for i, j in
                                                        ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    return np.array(points, dtype=float).reshape(-1, 2) * STEP


def contact(xy, face, *, extra=0.):
    """Worst signed distance over the entire disc of admissible load points."""
    sites = xy[face.inside(xy, SPEC['edge_reserve_mm'] + extra)]
    if len(sites) < 3 or np.linalg.matrix_rank(sites - sites[0]) < 2:
        return sites, None
    hull = ConvexHull(sites)
    distance = -(hull.equations[:, :2] @ (face.x, face.y) + hull.equations[:, 2])
    return sites, dict(sites=len(sites), hull_mm2=float(hull.volume),
                       centre_mm=float(min(distance)), residual_mm=float(min(distance)-face.load))


def continuous(xy):
    """Conservative nominal balance between sampled positions and yaw.

    Every 1 mm cell uses only sites inside the smallest full face throughout
    that cell. A site moves in face coordinates by at most half the diagonal
    plus the chord at the furthest corner under yaw. The load centre can
    also move half a diagonal towards any edge of the resulting hull.
    """
    a, b = min(SPEC['xy_offsets_mm']), max(SPEC['xy_offsets_mm'])
    shift = hypot(.5, .5)
    rectangles = SPEC['rectangles_mm']
    result = {}
    for kind in ('bank', 'discs'):
        lo, hi = a, b
        if kind == 'bank':
            w, h = (min(dim) for dim in zip(*rectangles))
            yaw = max(map(abs, SPEC['bank_yaw_deg']))
            lo += min(SPEC['rectangle_centres_y_mm'])
            hi += max(SPEC['rectangle_centres_y_mm'])
        else:
            w, h, yaw = min(SPEC['disc_diameters_mm']), 0, 0
        extra = shift + sin(radians(yaw/2)) * hypot(w, h)
        margins = []
        for x, y in product(range(a, b), range(lo, hi)):
            face = Face(w, h, x+.5, y+.5, 0)
            _, hull = contact(xy, face, extra=extra)
            if hull:
                margins.append((hull['residual_mm'] - shift, face.label))
        worst, where = min(margins, default=(None, None))
        result[kind] = dict(cells=(b-a)*(hi-lo), covered=len(margins),
                            extra_inset_mm=extra, residual_mm=worst, at=where)
    return result


def upper(sites, dz, face):
    """Supporting planes of a rigid gauge, including changing contact tripods.

    A load can balance on a triangle iff its projection lies in that triangle.
    Include every upper facet whose projected triangle touches the *whole*
    admissible load disc, even at a transition where two slopes can balance.
    """
    cloud = np.column_stack((sites, dz))
    if np.ptp(dz) < 1e-8:
        return np.array([[0., 0., dz[0]]])
    if np.linalg.matrix_rank(cloud-cloud[0], tol=1e-8) < 3:
        coeff, _, rank, _ = np.linalg.lstsq(np.c_[sites, np.ones(len(sites))], dz, rcond=None)
        if rank != 3:
            raise ValueError(f'Singular balance on {face.label}')
        return coeff[None, :]
    hull = ConvexHull(cloud)
    mask = hull.equations[:, 2] > 1e-8
    equations, triangles = hull.equations[mask], hull.simplices[mask]
    t = sites[triangles] - [face.x, face.y]
    edges = np.roll(t, -1, axis=1) - t
    cross = t[:, :, 0] * edges[:, :, 1] - t[:, :, 1] * edges[:, :, 0]
    inside = (cross >= -1e-8).all(axis=1) | (cross <= 1e-8).all(axis=1)
    u = -np.sum(t * edges, axis=2) / np.sum(edges**2, axis=2)
    nearest = t + np.clip(u, 0., 1.)[:, :, None] * edges
    touch = np.min(np.sum(nearest**2, axis=2), axis=1) <= face.load**2 + 1.e-7
    eq = equations[inside | touch]
    if not len(eq):
        raise ValueError(f'No equilibrium on {face.label}')
    return np.unique(np.round(-eq[:, (0, 1, 3)] / eq[:, 2:3], 10), axis=0)


def patches(xy):
    """Components of the eroded CAD contact grid. Preserve separate pads."""
    tree = cKDTree(xy)
    group = np.full(len(xy),-1)
    count = 0
    for i in range(len(xy)):
        if group[i] >= 0:
            continue
        pending = {i}
        while pending:
            j = pending.pop()
            group[j] = count
            pending.update(k for k in tree.query_ball_point(xy[j], STEP+.001) if group[k] < 0)
        count += 1
    return group


def warp(sites, face, *, whole, separate=None):
    """Distort the printed datum once, then cut out each contact area.

    A centred crown/dish, both twists and one end/side curling are separate
    smooth or piecewise-linear deviations. Also lift or drop each separate
    contact patch through one full course while all other patches stay put.
    """
    profiles = {
        'crown': lambda x, y: -(x*x+y*y), 'dish': lambda x, y: x*x+y*y,
        'twist': lambda x, y: x*y, 'reverse': lambda x, y: -x*y,
        'left': lambda x, y: np.minimum(x, 0.), 'right': lambda x, y: np.minimum(-x, 0.),
        'USB': lambda x, y: np.maximum(y, 0.), 'camera': lambda x, y: np.maximum(-y, 0.)
    }
    # Local ridges across both sides, away from the centre of curvature
    # of the full back. A common high strip can act as a rocking axis.
    for y0 in (-20, 0, 15):
        for sign in (-1, 1):
            profiles[f'cross {y0} {sign}'] = lambda x, y, t=y0, s=sign: s*np.minimum(abs(y-t), 40.)

    fields = {}
    for name, profile in profiles.items():
        field = profile(*whole.T)
        dz = ((profile(*sites.T)-field.max()) * SPEC['land_spread_mm'] /
              max(np.ptp(field), 1e-9))
        fields[name] = dz
    if separate is not None:
        for count in (1, 2):
            for ids in combinations(np.unique(separate), count):
                label = ','.join(map(str, ids))
                selected = np.isin(separate, ids)
                fields[f'pad {label} low'] = -SPEC['land_spread_mm']*selected
                fields[f'pad {label} high'] = -SPEC['land_spread_mm']*~selected
    results = []
    for name, dz in fields.items():
        planes = upper(sites, dz, face)
        slope = planes[:, :2]
        rise = face.span(slope)
        centre = slope @ (face.x, face.y) + planes[:, 2]
        # Include the gauge corners beyond the supporting lands. For switching
        # tripods, measure worst change of plane across the *same* face.
        if face.bank:
            corners = np.array(list(product((-1, 1), repeat=2))) * [face.width/2, face.length/2]
            rocking = np.ptp(centre[:, None] + slope @ face.axes @ corners.T, axis=0).max()
        else:
            # At any edge point, the range is at most the range at centre
            # plus the slope diameter times the face radius.
            rocking = np.ptp(centre) + np.linalg.norm(np.ptp(slope, axis=0)) * face.width / 2
        results.append(dict(profile=name, planes=len(planes),
                            tilt_deg=degrees(atan(np.linalg.norm(slope, axis=1).max())),
                            rise_mm=float(max(rise)), drop_mm=float(max(rise/2 - centre)),
                            reversal_mm=float(rocking)))
    return results


def limits(rows):
    return {key: max(rows, key=lambda r: r[key]) for key in
            ('tilt_deg', 'rise_mm', 'reversal_mm', 'drop_mm')}


def supports(xy, *, obstructed=False):
    poses, rows, warped = [], [], []
    grid_groups = patches(xy)
    for face in fixtures():
        sites, result = contact(xy, face)
        record = dict(face=face.label, contact=result, shape='bank' if face.bank else 'discs')
        if not obstructed and result and result['residual_mm'] >= SPEC['residual_margin_mm']:
            separate = grid_groups[face.inside(xy, SPEC['edge_reserve_mm'])]
            record['patches'] = len(set(separate))
            cases = warp(sites, face, whole=xy, separate=separate)
            record['height_cases'] = len(cases)
            warped.extend(dict(**w, face=face.label) for w in cases)
            record['height'] = {k: v[k] for k, v in limits(cases).items()}
        rows.append(record)
        # Fixed supports have the same coordinates for every swivel angle.
        # The independent height proof below encloses the *entire* moving set.
        poses.extend((face, angle) for angle in TURN)
    coverage(poses)
    grid_cases = len(warped)
    extra = {}
    if not obstructed and all('height' in r for r in rows):
        for face in intermediate():
            sites, result = contact(xy, face)
            if not result or result['residual_mm'] < SPEC['residual_margin_mm']:
                continue
            separate = grid_groups[face.inside(xy, SPEC['edge_reserve_mm'])]
            cases = warp(sites, face, whole=xy, separate=separate)
            if len(cases) != 14 + len(set(separate))*(len(set(separate))+1):
                raise ValueError(f'Incomplete height perturbations on {face.label}')
            extra[face] = len(cases)
            warped.extend(dict(**w, face=face.label) for w in cases)
    groups = {}
    for key in ('bank', 'discs'):
        group = [r for r in rows if r['shape'] == key]
        worst = min(group, key=lambda r: r['contact']['residual_mm'] if r['contact'] else -1e6)
        groups[key] = dict(placements=len(group), turns=len(TURN), worst=worst,
                           without_support=sum(r['contact'] is None for r in group),
                           uncertified=sum('height' not in r for r in group))
    return dict(groups=groups, poses=len(poses), height_cases=len(warped),
                grid_cases=grid_cases, off_grid=dict(placements=len(extra), cases=sum(extra.values())),
                patches=len(set(grid_groups)), height=limits(warped) if warped else {}, rows=rows)


def witness(parts, face, z, bearing, angle):
    """Exact B-rep intersections for a complete gauge at the given pose."""
    tool = face.gauge(z)
    result = {}
    for key, part in parts.items():
        if key in ('ring', 'rotor'):
            part = part.rotate((0, bearing, 0), (0, bearing, 1), angle)
        if part.BoundingBox().zmax <= z+1.e-6:
            continue
        volume = part.intersect(tool).Volume()
        if volume > 1.e-6:
            result[key] = volume
    return result


def survey(parts, *, bearing, play):
    """A full-case height bound, plus exact witnesses if that bound fails.

    The upper face of the stationary rigid back is the candidate plane.
    Neither the elastic band nor the moving grip is credited as a support.
    """
    heights = {k: p.BoundingBox().zmax for k, p in parts.items()}
    heights['dummy'] = max(4.6, heights['dummy'])
    plane = heights['plate']
    # A full 360-degree rotation about Z does not change any Z coordinate.
    # A lower bound over *all* XY, even outside the footprint, covers corners,
    # non-planar ridges, any swivel and any lateral error of the moving set.
    gaps = {k: plane-v for k, v in heights.items() if k != 'plate'}
    xy = land(parts['plate'], plane)
    result = supports(xy, obstructed=min(gaps.values()) <= 0)
    if min(gaps.values()) > 0:
        result['continuous'] = continuous(xy)
    for row, face in zip(result['rows'], fixtures(), strict=True):
        row['face_area_mm2'] = measure(face, plane)
    drop = result['height'].get('drop_mm', {}).get('drop_mm')
    adverse = None if drop is None else {
        k: g - play.get(k, 0.) - 2*SPEC['height_each_mm'] - drop for k, g in gaps.items()}
    probes = {}
    if min(gaps.values()) <= 0:
        for f, angle in [(Face(65, 100, 0, 0, 0), 0), (Face(65, 100, 0, -15, 0), 0),
                         (Face(56, 0, 0, 0, 0), 0), (Face(56, 0, 0, 0, 0), 6),
                         (Face(56, 0, 0, -2, 0), 0)]:
            probes[f'{f.label} turn {angle}'] = witness(parts, f, plane, bearing, angle)
        # If both arch tops are the first contact, deliberately give them
        # full credit here. Even this generous test fails on the old bank.
        highest = max(heights, key=heights.get)
        xy = land(parts[highest], heights[highest])
        contacts = []
        for angle in TURN:
            a = radians(angle)
            axes = np.array([[cos(a), -sin(a)], [sin(a), cos(a)]])
            turned = (xy-(0, bearing)) @ axes.T + (0, bearing)
            for y in (0, -15):
                f = Face(65, 100, 0, y, 0)
                _, c = contact(turned, f)
                contacts.append(dict(angle=angle, y=y, land=c))
        result['first_contact'] = dict(part=highest, z=heights[highest], at_zero=contacts[:2],
                                       unstable=sum(not row['land'] or row['land']['centre_mm'] <= 0
                                                    for row in contacts))
    result.update(plane_mm=plane, heights_mm=heights, nominal_gap_mm=gaps,
                  play_mm=play, worst_gap_mm=adverse, witness_mm3=probes)
    return result


def judge(study):
    """Four independent verdicts. A missing row is a broken study, never a pass."""
    required = list(fixtures())
    if (study['poses'] != len(required)*len(TURN) or
            [r['face'] for r in study['rows']] != [f.label for f in required]):
        raise ValueError('Missing or changed face coverage')
    clear = min(study['nominal_gap_mm'].values()) > 0
    fits = {}
    for kind in ('bank', 'discs'):
        rows = [r for f, r in zip(required, study['rows']) if f.bank == (kind == 'bank')]
        fits[kind] = clear and all(row['contact'] and row['face_area_mm2'] > 0 for row in rows)
    fits['balance'] = clear and all(
        study['continuous'][k]['covered'] == study['continuous'][k]['cells'] == n and
        study['continuous'][k]['residual_mm'] >= SPEC['residual_margin_mm']
        for k, n in [('bank', 250), ('discs', 100)]) and all(
        r['contact'] and r['contact']['residual_mm'] >= SPEC['residual_margin_mm']
        for r in study['rows'])
    fits['height'] = bool(fits['balance'] and study['worst_gap_mm'] and
        min(study['worst_gap_mm'].values()) > 0 and
        study['grid_cases'] == sum(r['height_cases'] for r in study['rows']) and
        study['off_grid']['placements'] == 320 and
        study['height_cases'] == study['grid_cases'] + study['off_grid']['cases'] and
        all('height' in r and r['height_cases'] == 14+r['patches']*(r['patches']+1)
            for r in study['rows']) and
        study['height']['tilt_deg']['tilt_deg'] <= SPEC['max_tilt_deg'] and
        max(study['height'][k][k] for k in ('rise_mm', 'reversal_mm')) <= SPEC['max_face_rise_mm'])
    return fits


def arc_tip(parts):
    """Check the Arc comparison against the real fillet, bow and camera rim.

    Tangency at the two side edges of the rectangle. Keep testing the
    full gauge at first touch, halfway and at the second contact.
    """
    rim_y = 54.70 - sqrt(14.81**2-10.05**2)
    span, offset = 24.89 + rim_y, 7.50 - 5.20 - 1.14
    limit = atan2(offset, span) + asin(1.14/hypot(offset, span))
    rows = []
    for fraction in (0., .5, 1.):
        a = limit*fraction
        z = 7.5-24.89*tan(a)+1.14*(1/cos(a)-1)
        gauge = Face(65, 100, 0, 0, 0).gauge(z).rotate((0, 0, z), (1, 0, z), -degrees(a))
        contacts = {}
        for k, part in parts.items():
            if part.distance(gauge) < 1.e-6:
                assert abs(part.intersect(gauge).Volume()) < 1.e-6
                contacts[k] = part.intersect(gauge.translate((0, 0, -.03))).Volume()
                assert contacts[k] > 1.e-5
        assert set(contacts) == ({'rotor', 'sleeve'} if fraction == 1 else {'rotor'})
        rows.append(dict(tilt_deg=degrees(a), difference_mm=100*sin(a),
                         lowered_003_mm3=contacts))
    return rows
