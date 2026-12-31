"""External controls for the pocket and finger models, no product geometry.

Anchor approximate gauge sizes in published data. No claim that these are
measurements of the owner's working ring or a replica of either product.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles, box, union
from model.pixel_harbour.reach import (FRONT, REST, SEED, START, fit,
                                      radial_box, rotation, show)


def reference(bore=25.,top=7.,base=2.,place=-23.):
    tube=(top-base)/2-.2
    radius=bore/2+tube
    return dict(pivot=[0.,place,base+.2+tube],radius=radius,tube=tube,
                body=[-40.5,40.5,-83.5,83.5,-10.,0.],
                mount=[-19.,19.,place-28,place+20,0.,base],
                hinge=[-4.,4.,place-3.,place+3.,base,top])


def field(origin,basis,cfg,fold,yaw,room):
    turn=rotation('z',yaw)@rotation('x',-fold)
    r,t=cfg['radius'],cfg['tube']
    def geometry(points):
        back=(points-origin) @ basis
        local=(back-cfg['pivot']) @ turn + [0.,r,0.]
        dist,grad=radial_box(local,[r-t,-t],[r+t,t],t-.001)
        rectangles=[box(back,rect[::2],rect[1::2])
                    for rect in (cfg['body'],cfg['mount'],cfg['hinge'])]
        product,normal=union((dist,grad@turn.T),*rectangles)
        product=(product,normal@basis.T)
        if room=="open":return product
        thigh=(points-origin) @ FRONT
        gap,direct=union(box(thigh,[-120.,-120.,-100.],[115.,160.,-13.]),
                         box(thigh,[-72.,-60.,54.],[72.,105.,56.]))
        return union(product,(gap,direct@FRONT.T))
    return geometry


def poses(arm,cfg,diagonal,mode,room,yaw,drop,contact,*,initial=0.):
    origin=START-[0.,0.,drop]
    basis=FRONT @ rotation('z',diagonal)
    q=SEED
    path=[]
    output=[]
    radius,tube=cfg['radius'],cfg['tube']
    if mode=='thread':
        # Is the final held pose even available if the ring starts upright?
        phases=[(90.,distance) for distance in (-19.,-10.,0.,10.,19.)]
    elif mode=='touch':
        phases=[(initial,0.)]
    else:
        phases=[(a,0.) for a in (0.,10.,20.,35.,55.,80.)]
    for fold,distance in phases:
        yaw_matrix=rotation('z',yaw)
        axis=yaw_matrix@rotation('x',-fold)
        mid=cfg['pivot']+axis@[0.,-radius,0.]
        if mode=='thread':
            a=np.deg2rad(12.)
            normal=np.array([0.,-np.sin(a),-np.cos(a)])
            shaft=np.array([0.,np.cos(a),-np.sin(a)])
            target=mid+distance*shaft
            strategy="hook"
        else:
            # Favour the inner rim on the USB side even if the hinge turns.
            a=np.deg2rad(contact)
            local=axis@yaw_matrix.T
            edge=mid+local@[0.,-radius,0.]
            normal=local@[0.,-np.cos(a),-np.sin(a)]
            shaft=local@[0.,np.sin(a),-np.cos(a)]
            strategy="hook" if mode=="hook" else "sweep"
            target=edge-normal*(tube+(.18 if strategy=="sweep" else 7.18))
        if not path:
            q=fit(arm,q,origin,basis,target,normal,shaft,0.,mode=strategy)
        check=Obstacles(arm,field(origin,basis,cfg,fold,yaw,room),gap=.16,self_gap=.22)
        q=fit(arm,q,origin,basis,target,normal,shaft,0.,mode=strategy,check=check)
        show(arm,q,origin,basis)
        path.append(q.tolist())
        output.append(fold)
    return dict(start=origin.tolist(),basis=FRONT.tolist(),diagonal=diagonal,yaw=yaw,
                strategy=mode,left=REST.tolist(),control=cfg,room=room,
                fold=output,poses=path)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save",type=Path,required=True)
    p.add_argument("--mode",choices=("sweep","hook","touch","thread"),default="sweep")
    p.add_argument("--room",choices=("open","pocket"),default="pocket")
    for option,value in dict(bore=25.,top=7.,base=2.,place=-23.,yaw=0.,drop=0.,
                             diagonal=0.,contact=63.).items():
        p.add_argument("--"+option,type=float,default=value)
    args=p.parse_args()
    gauge=reference(args.bore,args.top,args.base,args.place)
    args.save.write_text(json.dumps(poses(NativeArm(),gauge,args.diagonal,args.mode,
        args.room,args.yaw,args.drop,args.contact)))
