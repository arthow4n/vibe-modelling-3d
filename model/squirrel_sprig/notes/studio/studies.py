"""Loose virtual clay studies. Millimetres, floor at Z=0, nose towards -X.

These are deliberately independent of a kernel, a fitting or printable beds.
The ellipsoids, strokes and scoops describe silhouettes only.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
from vtkmodules.util.numpy_support import numpy_to_vtk
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkWindowedSincPolyDataFilter
from vtkmodules.vtkIOPLY import vtkPLYWriter


def blend(a, b, k):
    return np.minimum(a, b) - np.maximum(0, k - np.abs(a - b))**2 / (4*k)


class Clay:
    """A sparse evaluation of a soft minimum near each new stroke."""

    def __init__(self, step):
        self.step = step
        self.axes = [np.arange(a, b, step, dtype='f') for a,b in
                     [(-90,105),(-75,65),(-10,160)]]
        self.field = np.full(tuple(map(len,self.axes)), 150, dtype='f')

    def ell(self, centre, radii, k, pitch=0, yaw=0, roll=0, *, hollow=False, taper=0):
        m = Rotation.from_euler('ZYX',[yaw,pitch,roll],degrees=True).as_matrix()
        extent = abs(m) @ np.asarray(radii) * (1.1 + abs(taper)) + k + 1
        bounds = tuple(slice(*axis.searchsorted([x-d, x+d]))
                       for axis,x,d in zip(self.axes,centre,extent))
        box = self.field[bounds]
        x,y,z = np.ix_(*(a[b]-p for a,b,p in zip(self.axes,bounds,centre)))
        u,v,w = [(x*a+y*b+z*c)/r for (a,b,c),r in zip(m.astype('f').T,radii)]
        if taper:
            f = np.maximum(.25,1-taper*w)
            u, v = u/f,v/f
        field = (np.sqrt(u*u+v*v+w*w)-1)*min(radii)
        box[:] = -blend(-box,field,k) if hollow else blend(box,field,k)

    def brush(self, points):
        # x, y, z, radius in the sweep plane, plumpness across the brush.
        path = np.array(points,float)
        s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path[:,:3],axis=0),axis=1))]
        for x,y,z,r,d in CubicSpline(s,path)(np.linspace(0,s[-1], int(s[-1]/.95))):
            self.ell((x,y,z),(r,d,r),.16)

    def write(self, out, *, floor=0):
        x,y,z = np.ix_(*self.axes)
        self.field[:] = np.maximum(self.field,floor-z)
        grid = vtkImageData()
        grid.SetSpacing(*[self.step]*3)
        grid.SetOrigin(*[float(x[0]) for x in self.axes])
        grid.SetDimensions(*self.field.shape)
        grid.GetPointData().SetScalars(numpy_to_vtk(self.field.ravel(order='F'), deep=True))
        contour = vtkFlyingEdges3D()
        contour.SetInputData(grid)
        contour.SetValue(0,0)
        smooth = vtkWindowedSincPolyDataFilter()
        smooth.SetInputConnection(contour.GetOutputPort())
        smooth.SetNumberOfIterations(15)
        smooth.SetPassBand(.12)
        smooth.NormalizeCoordinatesOn()
        smooth.Update()
        writer = vtkPLYWriter()
        writer.SetFileName(str(out))
        writer.SetInputConnection(smooth.GetOutputPort())
        if not writer.Write():
            raise RuntimeError(out)
        print(out,smooth.GetOutput().GetBounds(),flush=True)


def portrait(c, base, pitch, yaw, *, size=1, snout=1, tip=1, lift=0, gaze=1):
    """Treat the forehead, nose line, chin, orbit and pointed ear as one gesture."""
    orient = Rotation.from_euler('ZY',[yaw,pitch], degrees=True)
    def mark(p,r,k,angle=0,roll=0,**opts):
        p = np.asarray(base) + orient.apply(np.asarray(p)*size)
        c.ell(p,np.asarray(r)*size,k*size,pitch+angle,yaw,roll,**opts)
    mark((0,0,0),(16,14,14.4),6.5)
    mark((-9*snout,0,-2.8),(12*snout,10.6,8.9),6,-17)
    mark((-18.9*snout,0,-4.5),(3.4,5.1,3.8),2.6)
    mark((-21*snout,0,-3.3),(2.15,3.35,2.1),.6)
    for s in (-1,1):
        mark((1,s*7.8,-4.4),(10,7,9),4)
        mark((-8,s*11.85,2.3),(6.3,3.95,5.1),1.6,10,s*6,hollow=True)
        mark((-8,s*10.6,2.5),(4.1*gaze,3.0*gaze,3.75*gaze),.65,10,s*6)
        mark((5.5+lift,s*8.6,16.3),(5.4,5.75,11.8*tip),
             2.8,16+lift*3,-s*10,taper=.42)
        mark((1.1+lift,s*10.3,17),(3.2,3.7,8.0*tip),1.4,16+lift*3,-s*12,
             taper=.36,hollow=True)


def drink(c):
    # Hind legs straightening together, bent elbows, jaw tucked to the surface.
    c.ell((3,0,30),(38,17,17),9,-21)
    c.ell((24,0,39),(21,19,18.5),9)
    c.ell((-25,0,20),(25,14.4,13.8),9,-22)
    for s in (-1,1):
        c.ell((20,s*12,28),(14,10.8,21),5,27)
        c.ell((22,s*14.5,12),(6.5,6.4,15),3,-35)
        c.ell((19,s*15,2.7),(15,6.2,4.7),2,-4,s*6)
        c.ell((-16,s*10.2,16),(7.7,6.2,13.5),3.7,-23)
        c.ell((-22,s*12,7.3),(13,5.2,5.4),2.8, -24)
        c.ell((-32,s*12.7,2.1),(10,4.9,3.6),2.2,-4,-s*8)
    portrait(c,(-44,-1,15),-31,8,size=.88,snout=1.05,tip=.95,gaze=.89)
    c.brush([(32,0,46,6,6),(44,0,56,8,7.2),(50,1,71,11,9.5),
             (44,2,85,14,12),(27,3,91,16,13),(9,2,90,13.4,11),
             (-6,0,93,9,7),(-18,-3,103,2,1.8)])


def kernel(c):
    # A seated, folded figure, nose nearly touching the seed.
    c.ell((6,0,25),(24,20.5,27.2),7)
    c.ell((-1,0,43),(19,18,26),10,-30)
    c.ell((-12,0,52),(20,16,17.5),8)
    for s in (-1,1):
        c.ell((0,s*13,18),(17,11.2,20.5),4,-26)
        c.ell((-10,s*14,3.6),(18,7.5,5.9),3.6,-4,-s*8)
        c.ell((-9,s*13.4,43),(9.5,7,15),3.5,-19)
        c.ell((-19,s*13,36),(14,5.9,6.1),2.4,13,-s*19)
        c.ell((-30,s*7,40.5),(6,4.5,7.1),1.8,-31)
    c.ell((-34,0,42),(8.2,8.3,8.7),1)
    portrait(c,(-22,0,62),-21,-4,size=1.03,snout=.91,tip=1.1,gaze=1.03)
    c.brush([(22,0,17,8,8),(33,0,23,9,8.6),(40,0,40,11,9),
             (40,0,58,14,12),(34,-2,75,16,13.5),(20,-4,88,15.2,13),
             (8,-5,98,10,9),(5,-6,111,2,2)])


def updraft(c):
    # The legs take the weight, forepaws are lifted and the muzzle tests the air.
    c.ell((4,0,26),(21,19,28),6)
    c.ell((1,0,51),(15.5,15,32),9,-8)
    c.ell((-4,0,69),(14,14.4,20),9,-20)
    for s in (-1,1):
        c.ell((-2,s*13,19),(15,11.6,21),4.4,-30)
        c.ell((-9,s*14,3.5),(17.4,6.8,5.3),3.2,-2,-s*9)
        c.ell((-2,s*11.9,56),(7,6,13),4,9)
        c.ell((-12,s*11,50+s*2),(11,5.4,5),2,8,-s*20)
        c.ell((-19,s*7.5,47+s*2),(4.4,4.2,7.7),2.6,18)
    portrait(c,(-11,-1,85),21,28,size=.93,snout=1.03,tip=.97,lift=2,gaze=.95)
    c.brush([(18,0,14,8,8),(34,1,11,9.8,9),(47,3,17,11.5,11),
             (54,4,34,14,12.5),(52,4,52,15.6,14),(41,3,69,13,12),
             (36,-1,83,9,8),(43,-3,96,2,1.9)])


def turning(c):
    # A curled torso viewed over one shoulder, feet stowed beneath the chin.
    c.ell((8,3,19),(27,20,20.5),9)
    c.ell((-9,6,31),(17,18,25),11,-28)
    c.ell((-22,0,45),(14,15,21),9,-15)
    for s in (-1,1):
        c.ell((0,3+s*14,16),(18,11,18.6),4,-42)
        c.ell((-13,2+s*13,3.2),(17,7,5.8),3.8,-5,-s*19)
        c.ell((-22+s*5,s*9,28),(8,7,15),4,-13)
        c.ell((-29+s*4,s*7,15),(6.0,5.4,12.5),2.5,4)
        c.ell((-34+s*4,s*7,2.4),(9,5.1,4.0),2.4,-5,-s*13)
    portrait(c,(-18,-8,55),-8,116,size=1.02,snout=.92,tip=1.05,lift=1,gaze=.94)
    c.brush([(21,4,24,7,7),(33,2,31,9,8),(40,-4,48,13,11),
             (36,-13,64,15,13),(24,-22,69,14,12),(14,-27,62,10,9),
             (10,-27,48,2,2)])


STUDIES = (drink,kernel,updraft,turning)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--step', type=float,default=.55)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for study in STUDIES:
        clay = Clay(args.step)
        study(clay)
        clay.write(args.out / f'{study.__name__}.ply')
        del clay
