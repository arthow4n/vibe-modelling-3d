"""Send the light display meshes and CAD travel to stdout. Use the STEP files for printing."""
import json
from pathlib import Path
from execution.print_mesh import temporary_mesh

import cadquery as cq
import numpy as np
from vtkmodules.vtkFiltersCore import vtkQuadricDecimation
from vtkmodules.vtkIOGeometry import vtkSTLReader

from cad_inspection.review import compact_surface
from model.squirrel.animal import stump
from model.squirrel.check_joint import route
from model.squirrel.lock import AXIS, FIT, SEAT
from model.squirrel.plume import tail


def display(stl, count):
    source = vtkSTLReader()
    with temporary_mesh(stl) as snapshot:
        source.SetFileName(str(snapshot))
        source.Update()
    size = source.GetOutput().GetNumberOfPolys()
    if size <= count:
        raise ValueError('Check the export before reducing its triangles')
    reduced = vtkQuadricDecimation()
    reduced.SetInputData(source.GetOutput())
    reduced.SetTargetReduction(1 - count/size)
    reduced.VolumePreservationOn()
    reduced.Update()
    mesh = reduced.GetOutput()
    points = np.asarray(mesh.GetPoints().GetData())
    faces = np.asarray(mesh.GetPolys().GetConnectivityArray())
    return [np.rint(points*100).astype(int).ravel().tolist(), faces.tolist()]


def review(folder):
    # Keep a separate, unreduced section through the real post and
    # lower socket. Align the origin with the post's bearing surface.
    bore = tail().intersect(cq.Solid.makeBox(40, 40, 23, (-20, -20, 0)))
    foot = stump(FIT).translate((-AXIS, 0, -SEAT))
    points = route()
    return dict(axis=AXIS, seat=SEAT, swing=FIT.swing,
                remove=[points[4], *points[6:10]], refit=points[:5],
                parts=dict(body=display(folder/'body.stl', 36000),
                           tail=display(folder/'tail.stl', 21000),
                           root=compact_surface(foot, tolerance=.018, angular=.15),
                           socket=compact_surface(bore, tolerance=.018, angular=.15)))


if __name__ == '__main__':
    print(json.dumps(review(Path(__file__).parent), separators=(',', ':')))
