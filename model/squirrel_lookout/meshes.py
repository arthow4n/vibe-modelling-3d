"""Generate both review resolutions from the matched, ignored bed meshes."""
import json
from pathlib import Path

import numpy as np
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkFiltersCore import vtkQuadricDecimation
from vtkmodules.vtkFiltersGeneral import vtkDistancePolyDataFilter
from vtkmodules.vtkIOGeometry import vtkSTLReader

from model.squirrel_lookout.joint import FIT, PIVOT


def decimate(mesh, count, heel):
    tool = vtkQuadricDecimation()
    tool.SetInputData(mesh)
    tool.SetTargetReduction(1-count/mesh.GetNumberOfCells())
    tool.VolumePreservationOn()
    tool.Update()
    out = tool.GetOutput()
    floats = vtk_to_numpy(out.GetPoints().GetData())
    result = np.rint((floats-[0., 0., heel])*100).astype(int)
    triangles = vtk_to_numpy(out.GetPolys().GetConnectivityArray()).reshape(-1, 3)
    p, meshid = np.unique(result, axis=0, return_inverse=True)
    t = meshid[triangles]
    a, b, c = np.moveaxis(p[t], 1, 0)
    area = np.cross(b-a, c-a)
    t = t[np.any(area, axis=1)]
    e = np.sort((t*len(p)+np.roll(t, -1, axis=1)).ravel())
    back = np.sort((t*len(p)+np.roll(t, 1, axis=1)).ravel())
    if len(t) != len(triangles) or not np.array_equal(e, back) or np.any(np.diff(e) == 0):
        raise ValueError('Check for a collapsed triangle or an open edge')
    floats[:] = result*.01+[0., 0., heel]
    out.GetPoints().Modified()
    check = vtkDistancePolyDataFilter()
    check.SetInputData(0, mesh)
    check.SetInputData(1, out)
    check.SignedDistanceOff()
    check.ComputeCellCenterDistanceOff()
    check.Update()
    for part in (check.GetOutput(), check.GetSecondDistanceOutput()):
        values = vtk_to_numpy(part.GetPointData().GetArray('Distance'))
        print('vertex to surface', np.percentile(values, [50, 95, 99, 100]).round(4), flush=True)
    return [p.ravel().tolist(), t.ravel().tolist()]


def emit(directory):
    cad = Path('model/squirrel_lookout')
    parts, hand = {}, {}
    for part, detail, reach in [('body', 35000, 6400), ('tail', 24000, 4300)]:
        reader = vtkSTLReader()
        reader.SetFileName(str(cad/'.execution'/f'{part}.stl'))
        reader.Update()
        mesh = reader.GetOutput()
        print(part, mesh.GetNumberOfCells(), flush=True)
        for group, n in ((parts, detail), (hand, reach)):
            group[part] = decimate(mesh, n, FIT.heel if part == 'tail' else 0)
    for group, file in [(parts, 'lookout'), (hand, 'lookout-grip')]:
        obj = dict(pivot=PIVOT, arc=FIT.arc, release=FIT.release, incline=FIT.incline,
                   draw=25., parts=group)
        (directory/f'{file}.json').write_text(json.dumps(obj, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    emit(Path('docs/objects'))
