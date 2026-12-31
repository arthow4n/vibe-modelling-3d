"""Can distributed flexible supports take up height error on a full back?

Screen only, no CAD. Optimistically assume each small patch acts independently,
has no friction, no coupling to neighbours, no stop and no camera interference.
"""
from itertools import product
from math import atan, degrees

import numpy as np
from scipy.optimize import minimize

from model.pixel_bridge.seating import Face, fixtures, contact


def grid(pitch=6., aperture=25., centre=48.):
    # A full deck with room for a camera and the pickup. Gauge support
    # limited to the centre of each independently compliant patch.
    xy = np.mgrid[-36:36.01:pitch, -78:78.01:pitch].reshape(2,-1).T
    x,y = xy.T
    gap = np.hypot(x,y+centre)-aperture
    camera = np.hypot(np.maximum(abs(x)-21.6,0), y-55.45)-14.7
    return xy[(gap>0) & (camera>0)]


def solve(sites, height, point, force, spring):
    # Solve vertical force and moments at the applied load. No tensile force.
    # A slope is represented as its rise per 20 mm to condition the system.
    basis = np.c_[(sites-point)/20.,np.ones(len(sites))]
    target = np.array([0.,0.,force/spring])
    def quantities(q):
        return np.maximum(height-basis@q,0.)
    def residual(q):
        return quantities(q)@basis-target
    def derivative(q):
        live = basis[quantities(q)>0.]
        return -live.T@live

    q = np.array([0.,0.,min(height)-force/spring/len(height)])
    for _ in range(20):
        if np.max(abs(residual(q)))<1e-10:break
        try:q -= np.linalg.solve(derivative(q),residual(q))
        except np.linalg.LinAlgError:break
    if np.max(abs(residual(q)))>1.e-9:
        def energy(q):
            c=quantities(q)
            return .5*c@c+target@q,-residual(q)
        q=minimize(energy,[0.,0.,min(height)-force/spring/len(height)],
                   method="BFGS",jac=True,options={"gtol":1.e-10}).x
        if np.linalg.matrix_rank(derivative(q))==3:
            candidate=q-np.linalg.solve(derivative(q),residual(q))
            if np.linalg.norm(residual(candidate))<np.linalg.norm(residual(q)):
                q=candidate
    if np.max(abs(residual(q)))>1.e-8 or np.linalg.matrix_rank(derivative(q))<3:
        raise ArithmeticError("No unique equilibrium")
    slope=q[:2]/20.
    return np.r_[slope,q[2]-slope@point], quantities(q)


def test(f,xy,force,k):
    sites,support=contact(xy,f)
    if not support or support['residual_mm']<2.:
        raise ArithmeticError("Insufficient supporting material at "+f.label)
    for name,height in (("flat",np.zeros(len(sites))),
                        ("cross",-.2*np.minimum(1,abs(sites[:,1]-5)/20.)),
                        ("length",-.2*np.minimum(1,abs(sites[:,0]-5)/20.)),
                        ("diagonal",-.2*np.minimum(1,abs(sites.sum(axis=1))/np.sqrt(2)/20.))):
        for direction in ([0,0],[1,0],[-1,0],[0,1],[0,-1]):
            point = np.array([f.x,f.y])+f.load*np.array(direction)
            try:
                plane,c=solve(sites,height,point,force,k)
            except ArithmeticError as exc:
                yield {"unresolved":str(exc),"point":point.tolist(),"label":f.label}
                continue
            angle=degrees(atan(np.linalg.norm(plane[:2])))
            rise=f.span(plane[None,:2])[0]
            yield {"tilt":angle,"rise":rise,"travel":max(c),"profile":name,
                   "force":force,"point":point.tolist(),"label":f.label}


def main():

    bank=Face(65,100,0,0,0)
    disc=Face(40,0,0,5,0)
    faces=list(fixtures())+[Face(40,0,0,-20,0)]
    for centre in (48.,52.):
        xy=grid(centre=centre)
        print("centre",centre,"minimum residual",
              min((contact(xy,f)[1]['residual_mm'],f.label) for f in faces),flush=True)
    for L,thick,width in [(16.,.8,2.),(12.,.8,2.),(9.,1.2,2.),(8.,1.6,3.)]:
        # Free end of a slender rectangular cantilever, small deflections.
        k=1700*width*thick**3/(4*L**3)
        print("length, thickness, width, stiffness",L,thick,width,round(k,4))
        for which,force in product([[disc],[bank],faces],[.25,1.,3.]):
            results=[v for f in which for v in test(f,xy,force,k)]
            total=len(results)
            results=[v for v in results if 'unresolved' not in v]
            worst=max(results,key=lambda v:v['tilt'])
            fail=sum(v['tilt']>.5 or v['rise']>.65 for v in results)
            print(len(which),force,fail,"of",total,"unresolved",total-len(results),*(round(max(v[a] for v in results),4)
                  for a in ('tilt','rise','travel')),worst['label'],worst['profile'],worst['point'],flush=True)


if __name__=="__main__":
    main()
