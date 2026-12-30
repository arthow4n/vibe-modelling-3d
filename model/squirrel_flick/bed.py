"""Compare each exported bed and its actual paths. Run after the three retained slices."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import numpy as np
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from scipy.spatial import cKDTree
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkPolyData
from vtkmodules.vtkFiltersModeling import vtkSelectEnclosedPoints

from cad_inspection.exchange import compare
from cad_inspection.sliced import retained_plate
from execution.identity import digest
from model.squirrel_flick.meshes import surface, triangles
from model.squirrel_flick.motion import POSES, PRINT, SIDE, TRAVEL, chain
from model.squirrel_flick.operate import DIR, NAMES, components
from model.squirrel_lookout.bed import foot_distance, material, wall_screen
from physical_analysis.manufacturing import orca_linear_paths


def retained(name):
    report = json.loads(Path(f'.execution/flick-{name}.json').read_text())
    if not report['ok'] or not report['slice']['ok']:
        raise ValueError(f'Slice failed for {name}')
    return Path(report['slice']['kept_run_directory'])


def adaptive(shape, points, faces):
    # Like Lookout, check the per-solid adaptive integral as well as
    # applying the common exchange check with fixed integration order.
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, props, 1e-7)
    a, b, c = np.moveaxis(points[faces].astype(float), 1, 0)
    dv = np.einsum('ij,ij->i', a, np.cross(b, c))/6
    centre = dv @ (a+b+c)/(4*dv.sum())
    dm = float(abs(dv.sum()/props.Mass()-1))
    dc = float(np.linalg.norm(centre-props.CentreOfMass().Coord()))
    box = shape.BoundingBox()
    err = max(abs(points.min(0)-np.array([box.xmin, box.ymin, box.zmin])).max(),
              abs(points.max(0)-np.array([box.xmax, box.ymax, box.zmax])).max())
    if dc > .02 or dm > .0005 or err > .06 or abs(box.zmin) > .001:
        raise ValueError(f'Check adaptive comparison: {dc}, {dm}, {err}, {box.zmin}')
    return dict(volume_mm3=round(props.Mass(), 3), volume_difference_fraction=round(dm, 8),
                centre_difference_mm=round(dc, 6), box_difference_mm=round(float(err), 6),
                size_mm=[round(d, 3) for d in (box.xlen, box.ylen, box.zlen)])


def distribute(groups, paths):
    """Estimate mass by link. Classify each deposited line by its midpoint.

    A nominal path at the underside of an overhang or a bridge may be
    outside every mesh. For those, use the nearest classified path midpoint
    and report the fraction of line area assigned this way.
    """
    if len(groups) == 1:
        return [paths], 0.
    centres = np.array([[(x+u)/2, (y+v)/2, z-.1] for x, y, u, v, z, *_ in paths])
    xyz = vtkPoints()
    xyz.SetData(numpy_to_vtk(centres, deep=True))
    points = vtkPolyData()
    points.SetPoints(xyz)
    ids = np.full(len(centres), -1)
    for i, pair in enumerate(groups):
        query = vtkSelectEnclosedPoints()
        query.SetTolerance(1e-6)
        query.SetInputData(points)
        query.SetSurfaceData(surface(*pair))
        query.Update()
        yes = vtk_to_numpy(query.GetOutput().GetPointData().GetArray('SelectedPoints')).astype(bool)
        if (ids[yes] >= 0).any():
            raise ValueError('Ambiguous midpoint')
        ids[yes] = i
    missed = ids < 0
    if missed.any():
        _, who = cKDTree(centres[~missed]).query(centres[missed])
        ids[missed] = ids[~missed][who]
    weights = np.array([np.hypot(u-x, v-y)*w for x, y, u, v, z, w, role in paths])
    if weights[missed].sum() > .01*weights.sum():
        raise ValueError('Check unassigned material')
    return [[paths[k] for k in np.flatnonzero(ids == j)] for j in range(len(groups))], float(
        weights[missed].sum()/weights.sum())


def plate(name):
    run = retained(name)
    source, stl, code = retained_plate(run)
    report = compare(DIR/f'{name}.step', mm=.06, fraction=.0035, slice_run=run, mesh_path=stl)
    meshes = list(triangles(stl, name))
    if report['enclosed_voids'] or report['solids'] != len(meshes):
        raise ValueError('Unexpected shell count')
    report['adaptive'] = [adaptive(s, *m) for s, m in zip(components(name), meshes, strict=True)]
    lo = np.min([pts.min(0) for pts, _ in meshes], 0)
    hi = np.max([pts.max(0) for pts, _ in meshes], 0)
    dx, dy = np.array([135, 135])-.5*(lo+hi)[:2]
    settings = source['effective_settings']
    trees = name == 'body'
    if (settings['enable_support'] == '1') != trees or source['support_probe']['generated'] != trees:
        raise ValueError(f'Check support use on {name}')
    paths, bridge = [], []
    for x, y, u, v, z, w, role in orca_linear_paths(code):
        if role.startswith(('Brim', 'Support', 'Skirt', 'Wipe', 'Ironing')):
            continue
        paths.append((x-dx, y-dy, u-dx, v-dy, z, w, role))
        if role == 'Bridge':
            bridge.append((np.hypot(u-x, v-y), x-dx, y-dy, u-dx, v-dy, z))
    auto = code if trees else run/'support_probe'/'plate_1.gcode'
    support = defaultdict(list)
    for x, y, u, v, z, w, role in orca_linear_paths(auto):
        if role.startswith('Support'):
            support[role].extend(((x-dx, y-dy, z), (u-dx, v-dy, z)))
    if any(max(x for x, _, _ in points) > 0. for points in support.values()):
        raise ValueError('Check support near the moving parts')
    subpaths, missed = distribute(meshes, paths)
    records, data = {}, []
    labels = {'trial': ['block', 'stem', 'stub'], 'body': ['body'], 'tail': NAMES}
    for key, group in zip(labels[name], subpaths, strict=True):
        hull, centre, weight, item = material(group)
        records[key] = {**item, 'line_area_mm2': round(float(weight), 4)}
        data.append((hull, centre, weight))
    report.update(settings=settings, size_mm=np.round((hi-lo).astype(float), 3).tolist(),
                  wall_screen=wall_screen(paths), build=records,
                  reassigned_line_area_fraction=round(missed, 7),
                  longest_bridge_length_and_xyxy_z=None if not bridge else np.round(max(bridge), 3).tolist(),
                  support_bounds_mm={role: np.round([np.min(p, 0), np.max(p, 0)], 2).tolist()
                                     for role, p in support.items()}, probe_sha256=digest(auto))
    print(name, records, 'missed', missed, file=sys.stderr, flush=True)
    return report, data


def balance(body, tail):
    (hull, still, b), = body
    centres = np.array([c for _, c, _ in tail])
    weights = np.array([w for _, _, w in tail])

    def pose(bends):
        out = centres.copy()
        for i, ((p, a), (q, angle)) in enumerate(zip(chain(PRINT), chain(bends), strict=True), 1):
            u = np.deg2rad(angle-a)
            c, s = np.cos(u), np.sin(u)
            out[i, :2] = np.array(q) + np.array([[c, -s], [s, c]]) @ (centres[i, :2]-p)
        world = out[:, [0, 2, 1]].copy()
        world[:, 1] = SIDE-world[:, 1]
        brush = np.average(world, axis=0, weights=weights)
        return (b*still+weights.sum()*brush)/(b+weights.sum()), brush

    stations = np.array([angles for _, angles in POSES])
    samples = [a+(b-a)*t for a, b in zip(stations[:-1], stations[1:], strict=True)
               for t in np.arange(100)/100]+[stations[-1]]
    positions, tips = map(np.array, zip(*(pose(angles) for angles in samples), strict=True))
    margin = foot_distance(hull, positions)
    worst = np.array([pose(TRAVEL)[0]])
    if margin <= 0 or foot_distance(hull, worst) <= 0:
        raise ValueError('Check the assembled balance')
    return dict(samples=len(samples), least_paw_margin_mm=round(margin, 3),
                at_all_limits_mm=round(foot_distance(hull, worst), 3),
                brush_centres_mm=tips[::100].round(4).tolist())


if __name__ == '__main__':
    plates, parts = {}, {}
    for job in ['tail', 'trial', 'body']:
        plates[job], parts[job] = plate(job)
    print(json.dumps(dict(plates=plates, balance=balance(parts['body'], parts['tail'])), indent=2))
