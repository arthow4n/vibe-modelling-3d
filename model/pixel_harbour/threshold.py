"""Leading treadle outside the opening. Optimistic clearance before bearings.

The middle finger encounters the treadle first, advances through the arch
while maintaining normal pressure, then attempts a curl toward the USB end.
The displacement law is only a target. No contact means no available drive.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles, box, union
from model.pixel_harbour.reach import FRONT, REST, SEED, START, fit, rotation, show

AXIS = np.array([0.,-39.,4.])
FRAME = [[-18.,-14.,0.,27.,-2.,2.],[14.,18.,0.,27.,-2.,2.],
         [-14.,14.,23.,27.,-2.,2.]]


def field(basis,origin,parts,angle,yaw):
    lift=rotation('z',yaw)@rotation('x',angle)
    def rect(points,bounds):
        return box(points,bounds[::2],bounds[1::2])
    def geometry(points):
        phone=(points-origin) @ basis
        local=(phone-AXIS)@lift
        ring,n=union(*(rect(local,r) for r in FRAME))
        product,normal=union((ring,n@lift.T),*(rect(phone,r) for r in parts))
        room=(points-origin) @ FRONT
        gap,direct=union(box(room,[-120.,-120.,-100.],[115.,160.,-13.]),
                         box(room,[-72.,-60.,54.],[72.,105.,56.]))
        return union((product,normal@basis.T),(gap,direct@FRONT.T))
    return geometry


def trial(arm,diagonal,mode,yaw,drop):
    origin=START-[0.,0.,drop]
    q=SEED
    poses=[]
    basis=FRONT @ rotation('z',diagonal)
    motion=[]
    # Depress the uninterrupted plate BEFORE crossing the pivot plane.
    # After the stroke, keep pressing along the same surface.
    for t,y,distal in [(0.,-58.,9.),(.25,-58.,9.),(.5,-58.,9.),(.75,-58.,9.),
                       (1.,-58.,9.),(1.,-51.,8.),(1.,-44.,7.),(1.,-37.,6.),
                       (1.,-30.,6.),(1.,-23.,10.),(1.,-21.,30.),(1.,-21.,58.)]:
        height=6.-3.8*t
        angle=87.*t
        parts=[[-40.5,40.5,-83.5,83.5,-10.,.7],
               [-40.5,-25.,-83.5,83.5,.7,7.],[25.,40.5,-83.5,83.5,.7,7.],
               [-25.,25.,-8.,83.5,.7,7.],[-12.5,12.5,-74.,-17.5,height-1.3,height]]
        a=np.deg2rad(distal)
        normal=np.array([0.,-np.sin(a),-np.cos(a)])
        shaft=np.array([0.,np.cos(a),-np.sin(a)])
        target=np.array([0.,y,height+.12 if mode=="sweep" else height+7.13])
        if not poses:
            q=fit(arm,q,origin,basis,target,normal,shaft,0.,mode=mode)
        scene=Obstacles(arm,field(basis,origin,parts,angle,yaw),gap=.16,self_gap=.2)
        q=fit(arm,q,origin,basis,target,normal,shaft,0.,mode=mode,check=scene)
        show(arm,q,origin,basis)
        poses.append(q.tolist())
        motion.append(dict(parts=parts,angle=angle))
    return dict(start=origin.tolist(),basis=FRONT.tolist(),diagonal=diagonal,yaw=yaw,
                strategy=mode,left=REST.tolist(),frame=FRAME,centre=AXIS.tolist(),
                motion=motion,poses=poses)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save",type=Path,required=True)
    parser.add_argument("--diagonal",type=float,default=0.)
    parser.add_argument("--drop",type=float,default=0.)
    parser.add_argument("--yaw",type=float,default=0.)
    parser.add_argument("--mode",choices=("sweep","hook"),required=True)
    args=parser.parse_args()
    args.save.write_text(json.dumps(trial(NativeArm(),args.diagonal,args.mode,args.yaw,args.drop)))
