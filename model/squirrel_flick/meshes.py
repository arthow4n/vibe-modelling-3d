"""Generate review meshes from the same untracked solids supplied to OrcaSlicer."""
import json
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from vtkmodules.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
from vtkmodules.vtkCommonCore import vtkPoints
from vtkmodules.vtkCommonDataModel import vtkCellArray, vtkPolyData

from model.squirrel_flick.animal import CENTRE
from model.squirrel_flick.brush import GAP, RIM, WAIST, FLARE
from model.squirrel_flick.motion import DRAW, FIRST, LIFT, PITCH, POSES, PRINT, REST, SIDE, TRAVEL, chain
from model.squirrel_flick.operate import DIR, NAMES, order
from model.squirrel_lookout.meshes import decimate


def triangles(stl, name):
    xyz = np.memmap(stl, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1']
    points, indices = np.unique(xyz.reshape(-1, 3), axis=0, return_inverse=True)
    faces = indices.reshape(-1, 3)
    a, b = faces.ravel(), np.roll(faces, -1, axis=1).ravel()
    graph = coo_matrix((np.ones(len(a), dtype=bool), (a, b)), shape=(len(points),)*2)
    count, group = connected_components(graph, directed=False)
    for i in sorted(range(count), key=lambda k: order(name, *points[group == k].min(0)[:2])):
        select = faces[group[faces[:, 0]] == i]
        ids, local = np.unique(select, return_inverse=True)
        yield points[ids], local.reshape(-1, 3)


def surface(points, faces):
    xyz = vtkPoints()
    xyz.SetData(numpy_to_vtk(points, deep=True))
    cells = vtkCellArray()
    cells.SetData(3, numpy_to_vtkIdTypeArray(faces.ravel(), deep=True))
    out = vtkPolyData()
    out.SetPoints(xyz)
    out.SetPolys(cells)
    return out


def restore_rim(points, centre):
    # The flare and the vertical wall meet at a circular edge. Whole
    # hundredths can put one vertex just inside a neighbouring chord,
    # making a sliver of the mesh cross itself. Keep extra digits here.
    radius = RIM+GAP
    height = round(100*(4+(radius-WAIST)/FLARE))
    for k in range(0, len(points), 3):
        if points[k+2] != height:
            continue
        x, y = points[k]/100-centre[0], points[k+1]/100-centre[1]
        r = np.hypot(x, y)
        if abs(r-radius) <= .01:
            points[k] = round(100*(centre[0]+radius*x/r), 4)
            points[k+1] = round(100*(centre[1]+radius*y/r), 4)


def generate():
    detail = dict(body=37000, stem=11200, lower=9200, middle=9200, tip=4900)
    parts = {}
    for job, labels in [('body', ['body']), ('tail', NAMES)]:
        stl = DIR/'.execution'/f'{job}.stl'
        for key, pair in zip(labels, triangles(stl, job), strict=True):
            mesh = surface(*pair)
            print(key, mesh.GetNumberOfCells(), flush=True)
            parts[key] = decimate(mesh, detail[key], 0.)
    for key, (centre, _) in zip(NAMES[1:], chain(PRINT), strict=True):
        restore_rim(parts[key][0], centre)
    return dict(first=FIRST, pitch=PITCH, rest=REST, print=PRINT, travel=TRAVEL,
                side=SIDE, centre=CENTRE, lift=LIFT, draw=DRAW, poses=POSES, parts=parts)


def trial_parts():
    """Keep the original triangles of the first joint for the stop views."""
    local = DIR/'.execution'
    names = ('block', 'stem', 'end')
    split = triangles(local/'trial.stl', 'trial')
    parts = {key: dict(points=p.tolist(), faces=f.tolist())
             for key, (p, f) in zip(names, split, strict=True)}
    (local/'trial-parts.json').write_text(json.dumps(parts, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    trial_parts()
    path = Path('docs/objects/flick.json')
    path.write_text(json.dumps(generate(), separators=(',', ':'))+'\n')
