"""Normal thickness samples through the two rolled ear cups on the STEP."""
import json
from pathlib import Path

import cadquery as cq
import numpy as np
from OCP.BRepIntCurveSurface import BRepIntCurveSurface_Inter
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt

from execution.identity import digest

DIR = Path('model/squirrel_bramble')


def measure():
    body, = cq.importers.importStep(str(DIR/'body.step')).solids().vals()

    def first(origin, direction):
        line = gp_Lin(gp_Pnt(*origin), gp_Dir(*direction))
        probe = BRepIntCurveSurface_Inter()
        probe.Init(body.wrapped, line, 1.e-7)
        hits = []
        while probe.More():
            p = np.array(probe.Pnt().Coord())
            distance = (p-origin) @ direction
            if distance > 1.e-5:
                hits.append((distance, p, cq.Face(probe.Face())))
            probe.Next()
        return min(hits, key=lambda row: row[0])

    result = dict(step_sha256=digest(DIR/'body.step'))
    for side, centre, look in [('near', (-27.8, -11.9, 40.5), (.57, .82, 0.)),
                               ('far', (-34., 8.2, 41.), (1., .07, 0.))]:
        rows = []
        ray = np.array(look)/np.linalg.norm(look)
        across = np.cross(ray, [0., 0., 1.])
        for z in (-1.4, 0., 1.4):
            for lateral in (-1., 0., 1.):
                _, point, face = first(centre-ray*9.+across*lateral+[0., 0., z], ray)
                inward = -np.array(face.normalAt(cq.Vector(*point)).toTuple())
                if ray@inward <= 0.:
                    raise ValueError('Check surface orientation')
                stock, other, _ = first(point, inward)
                rows.append(dict(start_mm=point.round(4).tolist(), exit_mm=other.round(4).tolist(),
                                 thickness_mm=round(float(stock), 5)))
        result[side] = rows
    return result


if __name__ == '__main__':
    print(json.dumps(measure(), indent=2))
