"""Drive from beyond the USB end, before the finger enters the aperture.

This is an external overhang at the short edge with the complete loop on a
far hinge. Test geometric contact and available torque before designing a joint.
"""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np
from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles
from model.pixel_harbour.control import field
from model.pixel_harbour.reach import FRONT, SEED, START, REST, fit, show, rotation


def outside(radius,a,edge=1.8,z=4.2):
    # At first touch the pad centre lies outside the end. Strip the
    # shell back to z=0 immediately behind the lip. Include its corner.
    d=radius+edge
    h=z-d*np.sin(np.deg2rad(a))
    return max(0.,np.sqrt(max(0.,radius**2-max(h,0.)**2))-d*np.cos(np.deg2rad(a)))


def draw(arm,angle,protrusion,yaw):
    O=START-[0.,0.,55.]
    B=FRONT @ rotation("z",angle)
    r=15.8
    cfg=dict(pivot=[0.,-83.5-protrusion+2*r,4.2],radius=r,tube=1.8,
             body=[-40.5,40.5,-83.5,83.5,-10.,0.],
             mount=[-40.5,40.5,-18.,83.5,0.,7.],
             hinge=[-4.,4.,-59.,-49.,0.,6.])
    q=SEED.copy()
    q[[12,20,24]]=[.19,-.17,-.22]
    q[[11,13,14,19,21,22]]=[.03,.04,.05,.03,.04,.05]
    q[[15,17,18]]=[.12,.10,.08]
    path=[]
    folds=list(range(0,91,10))
    for fold in folds:
        # Keep the normal positively driving and try to reach the underside
        # of the crown as the middle finger advances towards the camera.
        a=np.deg2rad(28.-fold*.55)
        normal=np.array([0.,np.cos(a),np.sin(a)])
        shaft=np.array([0.,np.sin(a),-np.cos(a)])
        crown=cfg["pivot"]+rotation("z",yaw)@rotation("x",-fold)@[0.,-2*r,0.]
        target=crown-normal*(1.8+7.20)
        if not path:
            q=fit(arm,q,O,B,target,normal,shaft,0.,mode="hook",natural=True)
        scene=Obstacles(arm,field(O,B,cfg,fold,yaw,'pocket'),gap=.22,self_gap=.58,edge_segments=2)
        q=fit(arm,q,O,B,target,normal,shaft,0.,mode="hook",check=scene,natural=True)
        show(arm,q,O,B)
        path.append(q.tolist())
    return dict(control=cfg,poses=path,diagonal=angle,start=O.tolist(),basis=FRONT.tolist(),
                left=REST.tolist(),yaw=yaw,fold=folds,strategy='outside',room='pocket')


if __name__=="__main__":
    for r in [7.5,9.,13.2,18.7]:
        print("radius and minimum projection incl round edge",r,
              [round(outside(r,a)+1.8,2) for a in (15,28,40,55)])
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    arm=NativeArm()
    for diagonal,yaw in [(0,0),(24,0),(-24,0),(0,90),(0,180)]:
        label=f"out{diagonal}-{yaw}"
        record=draw(arm,diagonal,4.,yaw)
        path=folder/(label+".json")
        target=folder/label
        target.mkdir(exist_ok=True)
        path.write_text(json.dumps(record))
        subprocess.run(["node","model/pixel_harbour/gesture.mjs",path,target,
                        "--log",folder/(label+".result")],check=True)
