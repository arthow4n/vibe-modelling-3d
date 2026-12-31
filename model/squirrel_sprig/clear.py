"""Reopen the delivered solids, follow the brush poses and screen surface gaps."""
from pathlib import Path
import numpy as np
import cadquery as cq
from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
from vtkmodules.vtkCommonCore import vtkPoints,vtkDoubleArray
from vtkmodules.vtkCommonDataModel import vtkCellArray,vtkPolyData
from vtkmodules.vtkFiltersCore import vtkImplicitPolyDataDistance
from bending import DIRECTION, ROOT, N, SOLE, BED, START, FINISH, mapped
from scipy.spatial.transform import Rotation


def mesh(part, angle=.13):
    p, f = part.copy(mesh=False).tessellate(.06,angle)
    xyz,ix = np.unique(np.array([v.toTuple() for v in p]).round(6),axis=0,return_inverse=True)
    triangles=ix.ravel()[np.array(f)]
    edges=np.vstack([triangles[:,[j,(j+1)%3]] for j in range(3)])
    if len(np.unique(edges,axis=0))!=len(edges) or len(np.unique(np.sort(edges,axis=1),axis=0))*2 != len(edges):
        raise ValueError('Check display topology at the chosen resolution')
    return xyz,triangles


def distance(surface):
    points,triangles=surface
    vtkpoints=vtkPoints()
    vtkpoints.SetData(numpy_to_vtk(points,deep=True))
    cells=vtkCellArray()
    cells.SetData(3,numpy_to_vtkIdTypeArray(triangles.astype(np.int64).ravel(),deep=True))
    body=vtkPolyData()
    body.SetPoints(vtkpoints)
    body.SetPolys(cells)
    field=vtkImplicitPolyDataDistance()
    field.SetInput(body)
    def query(p):
        result=vtkDoubleArray()
        result.SetNumberOfTuples(len(p))
        field.FunctionValue(numpy_to_vtk(p,deep=True),result)
        return vtk_to_numpy(result).copy()
    return query


def pair(folder):
    body,tail=[cq.importers.importStep(str(folder/(part+'.step'))).val() for part in ('body','tail')]
    tail = tail.translate((36,62,-BED)).rotate((0,0,0),(1,0,0),90).translate((0,0,SOLE))
    return body,tail


def flight(body,tail,curvature,play):
    xyz,ids=tail
    edges=np.unique(np.sort(np.vstack([ids[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0)
    p=np.vstack([xyz, xyz[ids].mean(1),xyz[edges].mean(1)])
    u=(p-ROOT)@DIRECTION
    moving=u>START
    crown=u>FINISH
    gap=distance(body)
    results=[]
    for f in np.linspace(0,1,9):
        pose=mapped(p,curvature*f)
        d=gap(pose)
        row=dict(fraction=f,root=d[~moving].min(),stem=d[moving&~crown].min(),
                 crown=d[crown].min(), swing=pose[xyz[:,2].argmax()])
        if f==1:
            for name,sign in [('forward',1),('backward',-1)]:
                pivot=ROOT+10*DIRECTION
                tilt=Rotation.from_euler('y',-play*sign,degrees=True)
                tilted=tilt.apply(pose[crown]-pivot)+pivot
                row[name]=gap(tilted).min()
        results.append(row)
    return results
