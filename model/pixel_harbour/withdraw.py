"""Probe the withdrawal stroke with no adhesive or tangential pad traction.

A guided eye moves up the case as the user begins the draw. Test a favourable
clear channel around it. No follower, retainer or swivel obstructs the hand.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles, box, union
from model.pixel_harbour.reach import (FRONT, REST, SEED, START, fit,
                                      radial_box, rotation, show)

LANE = (-21.,21.,-78.,-15.)
LENGTH = 18.


def position(t):
    return np.array([0.,-37.-LENGTH*t,4.2+LENGTH*(.07*t+.29*t**2)])


def envelope(basis, centre, origin):
    def geometry(points):
        phone=(points-origin) @ basis
        local=phone-centre
        x0,x1,y0,y1=LANE
        shell=union(box(phone,[-40.5,-83.5,-10],[x0,83.5,7.]),
                    box(phone,[x1,-83.5,-10],[40.5,83.5,7.]),
                    box(phone,[x0,-83.5,-10],[x1,y0,7.]),
                    box(phone,[x0,y1,-10],[x1,83.5,7.]))
        back=box(phone,[-40.5,-83.5,-10.],[40.5,83.5,.7])
        hoop=radial_box(local,[14.,-1.8],[17.6,1.8],1.799)
        room=(points-origin) @ FRONT
        gap,direct=union(box(room,[-120.,-120.,-100.],[115.,160.,-13.]),
                         box(room,[-72.,-60.,54.],[72.,105.,56.]))
        product,normal=union(shell,back,hoop)
        return union((product,normal @ basis.T),(gap,direct @ FRONT.T))
    return geometry


def trial(arm,diagonal,mode,azimuth,drop):
    origin=START-[0.,0.,drop]
    q=SEED
    poses=[]
    basis=FRONT @ rotation('z',diagonal)
    side=rotation('z',azimuth)
    motion=[]
    for t in np.linspace(0,1,7):
        centre=position(t)
        a=np.deg2rad(63.-31.*t)
        normal=side @ np.array([0.,-np.cos(a),-np.sin(a)])
        shaft=side @ np.array([0.,np.sin(a),-np.cos(a)])
        tip=centre+side@np.array([0.,-15.8,0.])
        target=tip-normal*(1.8+(.16 if mode=="sweep" else 7.16))
        if not poses:
            q=fit(arm,q,origin,basis,target,normal,shaft,0.,mode=mode)
        scene=Obstacles(arm,envelope(basis,centre,origin),gap=.18,self_gap=.22)
        q=fit(arm,q,origin,basis,target,normal,shaft,0.,mode=mode,check=scene)
        show(arm,q,origin,basis)
        poses.append(q.tolist())
        motion.append(dict(eye=centre.tolist(),slope=.07+.58*t))
    return dict(start=origin.tolist(),basis=FRONT.tolist(),diagonal=diagonal,
                strategy=mode,left=REST.tolist(),lane=LANE,centre=position(0).tolist(),
                motion=motion,poses=poses)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save",type=Path,required=True)
    parser.add_argument("--diagonal",type=float,default=0.)
    parser.add_argument("--drop",type=float,default=0.)
    parser.add_argument("--azimuth",type=float,default=0.)
    parser.add_argument("--mode",choices=("sweep","hook"),required=True)
    args=parser.parse_args()
    args.save.write_text(json.dumps(trial(NativeArm(),args.diagonal,args.mode,args.azimuth,args.drop)))
