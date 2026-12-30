"""One independent flat-accessory question for both designs. mm, degrees.

The gauge is a solid, with no relief above a hinge or a camera. No downward
magnetic preload is assumed. Loads are normal to the back. A face can touch
only the *highest* land under it. A guaranteed bound for the full assembly
can certify all swivel angles, including those between samples.
"""
from dataclasses import dataclass
from itertools import product
from math import atan, cos, degrees, radians, sin

import cadquery as cq
import numpy as np
from scipy.spatial import ConvexHull

from model.pixel_bridge.contract import inventory

SPEC = inventory()['gauges']
STEP = .5
TURN = tuple(range(0, 360, SPEC['swivel_step_deg']))


@dataclass(frozen=True)
class Face:
    width: int
    length: int   # zero denotes a circle
    x: int
    y: int
    yaw: int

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


def coverage(poses):
    """Match exact full footprints and pose keys. A count alone is insufficient."""
    required = set(product(fixtures(), TURN))
    actual = set(poses)
    if actual != required or len(poses) != len(required):
        example = min((f.label for f, _ in required - actual), default='unexpected or duplicate')
        raise ValueError(f'Incomplete accessory coverage: {example}')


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


def contact(xy, face):
    """Worst signed distance over the entire disc of admissible load points."""
    sites = xy[face.inside(xy, SPEC['edge_reserve_mm'])]
    if len(sites) < 3 or np.linalg.matrix_rank(sites - sites[0]) < 2:
        return sites, None
    hull = ConvexHull(sites)
    distance = -(hull.equations[:, :2] @ (face.x, face.y) + hull.equations[:, 2])
    return sites, dict(sites=len(sites), hull_mm2=float(hull.volume),
                       centre_mm=float(min(distance)), residual_mm=float(min(distance)-face.load))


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


def warp(sites, face, *, whole):
    """Distort the printed datum once, then cut out each contact area.

    A centred crown/dish, both twists and one end/side curling are separate
    smooth or piecewise-linear deviations. A local step or string is a fault.
    """
    profiles = {
        'crown': lambda x, y: -(x*x+y*y), 'dish': lambda x, y: x*x+y*y,
        'twist': lambda x, y: x*y, 'reverse': lambda x, y: -x*y,
        'left': lambda x, y: np.minimum(x, 0.), 'right': lambda x, y: np.minimum(-x, 0.),
        'USB': lambda x, y: np.maximum(y, 0.), 'camera': lambda x, y: np.maximum(-y, 0.)
    }
    results = []
    for name, profile in profiles.items():
        field = profile(*whole.T)
        dz = ((profile(*sites.T)-field.max()) * SPEC['land_spread_mm'] /
              max(np.ptp(field), 1e-9))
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
    for face in fixtures():
        sites, result = contact(xy, face)
        record = dict(face=face.label, contact=result, shape='bank' if face.bank else 'discs')
        if not obstructed and result and result['residual_mm'] >= SPEC['residual_margin_mm']:
            cases = warp(sites, face, whole=xy)
            warped.extend(dict(**w, face=face.label) for w in cases)
            record['height'] = {k: v[k] for k, v in limits(cases).items()}
        rows.append(record)
        # Fixed supports have the same coordinates for every swivel angle.
        # The independent height proof below encloses the *entire* moving set.
        poses.extend((face, angle) for angle in TURN)
    coverage(poses)
    groups = {}
    for key in ('bank', 'discs'):
        group = [r for r in rows if r['shape'] == key]
        worst = min(group, key=lambda r: r['contact']['residual_mm'] if r['contact'] else -1e6)
        groups[key] = dict(placements=len(group), turns=len(TURN), worst=worst,
                           without_support=sum(r['contact'] is None for r in group),
                           unstable=sum('height' not in r for r in group))
    return dict(groups=groups, poses=len(poses), height=limits(warped) if warped else {}, rows=rows)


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
    result = supports(land(parts['plate'], plane), obstructed=min(gaps.values()) <= 0)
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
        fits[kind] = clear and all(row['contact'] for row in rows)
    fits['balance'] = clear and all(
        r['contact'] and r['contact']['residual_mm'] >= SPEC['residual_margin_mm']
        for r in study['rows'])
    fits['height'] = bool(fits['balance'] and study['worst_gap_mm'] and
        min(study['worst_gap_mm'].values()) > 0 and
        all('height' in r and r['height']['tilt_deg'] <= SPEC['max_tilt_deg'] and
            max(r['height']['reversal_mm'], r['height']['rise_mm']) <= SPEC['max_face_rise_mm']
            for r in study['rows']))
    return fits
