"""Generate just the new brush. Reuse Lookout's review body after the bed identity check."""
import json
from pathlib import Path

import numpy as np

from execution.identity import digest
from model.squirrel_flick.meshes import restore_rim, surface, triangles
from model.squirrel_flick.operate import NAMES
from model.squirrel_lookout.meshes import decimate
from model.squirrel_lookout_flex.motion import DIR, DRAW, FIRST, FIT, PIVOT_LINE, SIDE, UNLOCK, chain, motion


def generate():
    check = json.loads((DIR/'notes/beds.json').read_text())
    old = json.loads((DIR.parent/'squirrel_lookout/beds.json').read_text())['plates']['body']
    if old['stl_sha256'] != check['body']['stl_sha256']:
        raise ValueError('Check that the two bodies still agree')
    bed = DIR/'.execution/tail.stl'
    if digest(bed) != check['tail']['stl_sha256']:
        raise ValueError('Check sliced tail')
    # At the left elbow the hundredth-mm Lookout display mesh has
    # one vertex just across another facet. Restore a point from the
    # full resolution body for this view only. Both STEP beds stay as is.
    coords = json.loads(Path('docs/objects/lookout.json').read_text())['parts']['body'][0]
    target = np.array([-12.15, -13., 19.22])
    view = np.asarray(coords).reshape(-1, 3)/100.
    index, = np.flatnonzero((view == target).all(axis=1))
    body = DIR/'.execution/body.stl'
    if digest(body) != old['stl_sha256']:
        raise ValueError('Check body reference')
    vertices = np.memmap(body, mode='r', offset=84, dtype='3<f4,(3,3)<f4,<u2')['f1'].reshape(-1, 3)
    nearest = np.argmin(np.sum((vertices-target)**2, axis=1))
    patch = [int(index), (vertices[nearest].astype(float)*100).round(5).tolist()]
    parts = {}
    detail = [10800, 9700, 9600, 5900]
    for name, pair, count in zip(NAMES, triangles(bed, 'tail'), detail, strict=True):
        # Retain thousandths on these near-tangent lips. The shared
        # quantiser stores hundredths and reports error at input scale.
        mesh = surface(pair[0]*10., pair[1])
        print(name, mesh.GetNumberOfCells(), flush=True)
        for k in [count, count+900, count-700, count-1300, count-2000]:
            try:
                parts[name] = decimate(mesh, k, 0.)
            except ValueError:
                continue
            parts[name][0] = [v/10 for v in parts[name][0]]
            print('detail', k, flush=True)
            break
        else:
            raise ValueError(f'Check {name} resolution')
    for key, (centre, _) in zip(NAMES[1:], chain(motion.PRINT), strict=True):
        restore_rim(parts[key][0], centre)
    crouch = DIR/'.execution/flick_body.stl'
    flick = json.loads((DIR/'notes/flick/beds.json').read_text())
    if digest(crouch) != flick['body']['stl_sha256']:
        raise ValueError('Check crouching body')
    # Quadric collapse at the pocket left a non-manifold edge even
    # at 0.0001 mm resolution. Retain the original vertex coordinates.
    from vtkmodules.vtkIOGeometry import vtkSTLReader
    from vtkmodules.vtkFiltersCore import vtkDecimatePro
    from vtkmodules.util.numpy_support import vtk_to_numpy

    reader = vtkSTLReader()
    reader.SetFileName(str(crouch))
    reader.Update()
    mesh = reader.GetOutput()
    reducer = vtkDecimatePro()
    reducer.SetInputData(mesh)
    reducer.PreserveTopologyOn()
    reducer.SplittingOff()
    reducer.SetTargetReduction(1-38000/mesh.GetNumberOfCells())
    reducer.Update()
    out = reducer.GetOutput()
    xyz = vtk_to_numpy(out.GetPoints().GetData()).astype(float)
    tri = vtk_to_numpy(out.GetPolys().GetConnectivityArray()).reshape(-1, 3)
    edges = np.sort((tri*len(xyz)+np.roll(tri, -1, axis=1)).ravel())
    back = np.sort((tri*len(xyz)+np.roll(tri, 1, axis=1)).ravel())
    if not np.array_equal(edges, back) or np.any(np.diff(edges) == 0):
        raise ValueError('Check crouching body edges')
    obj = dict(parts=dict(body=[(xyz*100).round(5).ravel().tolist(), tri.ravel().tolist()]))
    Path('docs/objects/flick-flex.json').write_text(json.dumps(obj, separators=(',', ':'))+'\n')
    return dict(first=FIRST, pitch=motion.PITCH, rest=motion.REST, print=motion.PRINT,
                travel=motion.TRAVEL, side=SIDE, centre=1.62, pivot=PIVOT_LINE,
                unlock=UNLOCK, incline=FIT.incline, draw=DRAW, lift=0,
                poses=motion.POSES, elbow=patch, parts=parts)


if __name__ == '__main__':
    path = Path('docs/objects/lookout-flex.json')
    path.write_text(json.dumps(generate(), separators=(',', ':'))+'\n')
