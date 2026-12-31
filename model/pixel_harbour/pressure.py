"""Can the finger actually depress a yielding floor inside a rising rim?"""
import argparse
import json
from pathlib import Path

import numpy as np

from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles, box, union
from model.pixel_harbour.reach import (FRONT, REST, SEED, SETUP, START, fit,
                                      radial_box, rotation, show)

CENTRE = np.array([0.,-48.,0.])


def envelope(basis, fraction, travel):
    floor=6.-4.2*fraction
    h=4.2+travel*fraction

    def geometry(points):
        phone=(points-START) @ basis
        local=phone-CENTRE
        d,n=box(phone,[-40.5,-83.5,-10],[40.5,83.5,7.])
        outer,g=radial_box(local,[25.,-10.],[170.,7.],.4)
        use=outer>d
        shell=(np.maximum(outer,d),np.where(use[:,None],g,n))
        back=box(phone,[-40.,-83.,-9.],[40.,83.,.6])
        plate=radial_box(local,[-25.,.6],[12.8,floor],.45)
        hoop=radial_box(local,[14.,h-1.8],[17.6,h+1.8],1.79)
        room=(points-START) @ FRONT
        gap,direct=union(box(room,[-120.,-120.,-100.],[115.,160.,-13.]),
                         box(room,[-72.,-60.,54.],[72.,105.,56.]))
        product,normal=union(shell,back,plate,hoop)
        return union((product,normal @ basis.T),(gap,direct @ FRONT.T))
    return geometry


def trial(arm,angle,diagonal,mode,travel,offset):
    q=SEED
    poses=[]
    basis=FRONT @ rotation('z',diagonal)
    a=np.deg2rad(angle)
    normal=np.array([0.,-np.sin(a),-np.cos(a)])
    shaft=np.array([0.,np.cos(a),-np.sin(a)])
    for fraction in (0.,.25,.5,.75,1.):
        # The lever ratio is an optimistic imposed displacement. A position
        # only counts as a possible drive when the tested pad can reach it.
        target=CENTRE+np.array([0.,offset,6.-4.2*fraction+7.1])
        if mode=="sweep":
            target=target+np.array([0.,-4.,-7.])
        if not poses:
            q=fit(arm,q,START,basis,target,normal,shaft,0.,mode=mode)
        scene=Obstacles(arm,envelope(basis,fraction,travel),gap=.15,self_gap=.2)
        q=fit(arm,q,START,basis,target,normal,shaft,0.,mode=mode,check=scene)
        show(arm,q,START,basis)
        poses.append(q.tolist())
    return dict(start=START.tolist(),basis=FRONT.tolist(),diagonal=diagonal,
                strategy=mode,left=REST.tolist(),lift=travel,centre=CENTRE.tolist(),
                poses=poses)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save",type=Path,required=True)
    parser.add_argument("--diagonal",type=float,default=0.)
    parser.add_argument("--angle",type=float,default=53.)
    parser.add_argument("--travel",type=float,default=8.)
    parser.add_argument("--offset",type=float,default=3.5)
    parser.add_argument("--mode",choices=("sweep","hook"),required=True)
    args=parser.parse_args()
    args.save.write_text(json.dumps(trial(NativeArm(),args.angle,args.diagonal,args.mode,
                                          args.travel,args.offset)))
