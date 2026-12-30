"""Lookout on the Q2C bed. Supply the retained trial, body and tail runs in that order."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import cadquery as cq
import numpy as np
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from scipy.spatial import ConvexHull, cKDTree

from cad_inspection.exchange import compare
from cad_inspection.sliced import retained_plate
from execution.identity import digest
from model.squirrel_lookout.joint import FIT, PIVOT
from physical_analysis.manufacturing import orca_linear_paths


def geometry(step, run, stl, xyz):
    # The fast, fixed-order shell integral in the common exchange check
    # missed nearly 1% on a fluted prototype. Keep all its topology,
    # provenance and placement checks, then integrate each component
    # adaptively against its exact triangles and require a closer match.
    checks = compare(step, mm=.06, fraction=.0035, slice_run=run, mesh_path=stl)
    if checks['enclosed_voids'] or checks['solids'] != (2 if step.stem == 'trial' else 1):
        raise ValueError('Check number of closed surfaces')
    parts = cq.importers.importStep(str(step)).solids().vals()
    parts.sort(key=lambda p: p.BoundingBox().xmin)
    if len(parts) == 1:
        groups = [xyz]
    else:
        # X=-9 lies between the two separate trial pieces on this bed.
        front, back = xyz[:, :, 0].max(axis=1) < -9, xyz[:, :, 0].min(axis=1) > -9
        if not (front | back).all():
            raise ValueError('Check the space between the trial pieces')
        groups = [xyz[front], xyz[back]]
    results = []
    for shape, triangles in zip(parts, groups, strict=True):
        props = GProp_GProps()
        BRepGProp.VolumeProperties_s(shape.wrapped, props, 1e-7)
        a, b, c = np.moveaxis(triangles.astype(float), 1, 0)
        volumes = np.einsum('ij,ij->i', a, np.cross(b, c))/6
        centre = volumes @ (a+b+c)/(4*volumes.sum())
        dm = float(abs(volumes.sum()/props.Mass()-1))
        dc = float(np.linalg.norm(centre-props.CentreOfMass().Coord()))
        box = shape.BoundingBox()
        err = max(abs(triangles.min((0, 1))-np.array([box.xmin, box.ymin, box.zmin])).max(),
                  abs(triangles.max((0, 1))-np.array([box.xmax, box.ymax, box.zmax])).max())
        if dc > .02 or dm > .0005 or err > .02:
            raise ValueError(f'Check adaptive comparison at {step.stem}: {dc}, {dm}, {err}')
        results.append(dict(volume_mm3=round(props.Mass(), 3),
                            volume_difference_fraction=round(dm, 8),
                            centre_difference_mm=round(dc, 6), box_difference_mm=round(float(err), 6),
                            size_mm=[round(d, 3) for d in (box.xlen, box.ylen, box.zlen)]))
    checks['adaptive'] = results
    return checks


def foot_distance(hull, points):
    """Signed margin within the hull of first-layer outer-wall centrelines."""
    return float(-(points[:, :2] @ hull[:, :2].T + hull[:, 2]).max())


def material(paths):
    # All parts use a constant 0.20 mm layer. Weight by length times
    # nominal line width, excluding brim, support and skirt. This ignores
    # flow changes at bridges and approximates each bead by a rectangle.
    layers = defaultdict(lambda: np.zeros(4))
    wall = []
    for x, y, u, v, z, width, role in paths:
        mass = np.hypot(u-x, v-y)*width
        layers[z] += mass*np.array([(x+u)/2, (y+v)/2, z-.1, 1])
        if z == .2 and role == 'Outer wall':
            wall.extend(((x, y), (u, v)))
    if not np.allclose(sorted(layers), .2*np.arange(1, len(layers)+1), atol=.001):
        raise ValueError('Expected consecutive 0.20 mm layers')
    sums = np.cumsum([value for _, value in sorted(layers.items())], axis=0)
    hull = ConvexHull(wall).equations
    centres = sums[:, :3]/sums[:, 3:]
    margin = foot_distance(hull, centres)
    if margin <= 0:
        raise ValueError(f'The growing part tips outside the footprint by {-margin:g} mm')
    return hull, centres[-1], sums[-1, 3], dict(layers=len(layers),
        path_centre_mm=centres[-1].round(4).tolist(), least_build_margin_mm=round(margin, 3))


def wall_screen(paths):
    """Flag exterior lines without bead overlap below, including intentional bridges.

    At each sampled point on an exterior wall, find the nearest previous
    layer sample and subtract both half widths. Sampling at most 0.08 mm
    apart can overstate a gap by up to 0.04 mm on equal-width straight lines.
    Changing widths, walls laid beside other walls, speed and material flow
    require judgement. No claim about adhesion, a failed print or sag.
    """
    layers = defaultdict(list)
    for x, y, u, v, z, width, role in paths:
        layers[z].append((x, y, u, v, width, role in ('Outer wall', 'Overhang wall')))
    tree = None
    worst = (0., None)
    for z, rows in sorted(layers.items()):
        a = np.array(rows)
        delta = a[:, 2:4] - a[:, :2]
        n = np.maximum(1, np.ceil(np.linalg.norm(delta, axis=1)/.08)).astype(int)
        idx = np.repeat(np.arange(len(n)), n)
        distance = np.arange(len(idx))+.5-np.repeat(n.cumsum()-n, n)
        xy = a[idx, :2]+delta[idx]*(distance/n[idx])[:, None]
        w = a[idx, 4]
        which = a[idx, 5].astype(bool)
        if tree is not None and which.any():
            d, k = tree.query(xy[which])
            gaps = d-.5*(widths[k]+w[which])
            i = np.argmax(gaps)
            if gaps[i] > worst[0]:
                worst = (float(gaps[i]), [*xy[which][i], z])
        tree, widths = cKDTree(xy), w
    return dict(max_flag_mm=round(worst[0], 3),
                xyz_mm=None if worst[1] is None else np.round(worst[1], 3).tolist())


def jobs(run, step):
    source, stl, code = retained_plate(run)
    xyz = np.memmap(stl, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1']
    lo, hi = xyz.min((0, 1)), xyz.max((0, 1))
    if abs(lo[2]) > .001:
        raise ValueError('Expected the model on the bed')
    report = geometry(step, run, stl, xyz)
    dx, dy = np.array([135, 135])-.5*(lo+hi)[:2]
    settings = source['effective_settings']
    paths, bridge = [], []
    for x, y, u, v, z, w, role in orca_linear_paths(code):
        if role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            continue
        paths.append((x-dx, y-dy, u-dx, v-dy, z, w, role))
        if role == 'Bridge':
            bridge.append((np.hypot(u-x, v-y), x-dx, y-dy, u-dx, v-dy, z))
    auto = Path(run)/'support_probe'/'plate_1.gcode'
    support = defaultdict(list)
    for x, y, u, v, z, w, role in orca_linear_paths(auto):
        if role.startswith('Support'):
            support[role].extend(((x-dx, y-dy, z), (u-dx, v-dy, z)))
    report.update(settings=settings, wall_screen=wall_screen(paths),
                  longest_bridge_length_and_xyxy_z=None if not bridge else np.round(max(bridge), 3).tolist(),
                  support_bounds_mm={role: np.round([np.min(p, 0), np.max(p, 0)], 2).tolist()
                                     for role, p in support.items()}, probe_sha256=digest(auto))
    groups = [paths]
    if step.stem == 'trial':
        groups = [[row for row in paths if row[0] < -9], [row for row in paths if row[0] > -9]]
    report['build'] = []
    for group in groups:
        hull, centre, weight, item = material(group)
        report['build'].append(item)
        data = (hull, centre, weight)
    return report, data


def assess(folder, runs):
    receipts, parts = {}, {}
    for part, run in zip(('trial', 'body', 'tail'), runs, strict=True):
        receipt, piece = jobs(run, folder/f'{part}.step')
        receipts[part] = receipt
        parts[part] = piece
    hull, still, b = parts['body']
    _, tip, t = parts['tail']
    x, y, z = tip-[0, 0, FIT.heel]
    ang = np.radians(np.linspace(-FIT.arc, 0, 113))
    c, s = np.cos(ang), np.sin(ang)
    centres = np.stack((x*c+z*s, np.full_like(ang, y), z*c-x*s), axis=1)
    margin = foot_distance(hull, (b*still + t*(centres+PIVOT))/(b+t))
    if margin <= 0:
        raise ValueError('Check the assembled balance')
    return dict(plates=receipts, least_paw_margin_mm=round(margin, 3),
                brush_centres_from_axis_mm=centres[[0, -1]].round(4).tolist())


if __name__ == '__main__':
    print(json.dumps(assess(Path('model/squirrel_lookout'), sys.argv[1:]), ensure_ascii=False, indent=2))
