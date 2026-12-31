"""Repeat the *already open* control using the full native joint ranges.

Work back from a threaded finger so the near edge does not trap the search.
This is a geometry control, never an externally driven pickup or a load test.
"""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles
from model.pixel_harbour.control import field, reference
from model.pixel_harbour.reach import FRONT, REST, SEED, START, fit, rotation, show


def run(arm,angle,room,lower):
    cfg=reference()
    O=START-[0.,0.,lower]
    B=FRONT @ rotation('z',angle)
    mid=np.array(cfg["pivot"])+[0.,0.,cfg["radius"]]
    a=np.deg2rad(9.)
    normal=np.array([0.,-np.sin(a),-np.cos(a)])
    shaft=np.array([0.,np.cos(a),-np.sin(a)])
    q=SEED.copy()
    # Wider lateral spacing of the adjacent fingers, within the original model.
    q[[12,20,24]]=[.19,-.17,-.22]
    q[[11,13,14,19,21,22]]=[.03,.04,.05,.03,.04,.05]
    q[[15,17,18]]=[.12,.10,.08]
    poses=[]
    scene=Obstacles(arm,field(O,B,cfg,90.,0.,room),gap=.58,self_gap=.78,edge_segments=2)
    for distance in (18,12,6,0,-6,-12,-18):
        target=mid+distance*shaft
        if not poses:
            q=fit(arm,q,O,B,target,normal,shaft,0.,mode="hook",natural=True)
        q=fit(arm,q,O,B,target,normal,shaft,0.,mode="hook",check=scene,natural=True)
        show(arm,q,O,B)
        poses.append(q.tolist())
    return dict(start=O.tolist(),basis=FRONT.tolist(),diagonal=angle,yaw=0.,
                strategy="thread",left=REST.tolist(),control=cfg,room=room,
                fold=[90.]*len(poses),poses=poses[::-1])


if __name__=="__main__":
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    name,angle,room,drop=sys.argv[2:]
    record=run(NativeArm(),float(angle),room,float(drop))
    path=folder/(name+".json")
    path.write_text(json.dumps(record))
    target=folder/name
    target.mkdir(exist_ok=True)
    subprocess.run(["node","model/pixel_harbour/gesture.mjs",path,target,"--log",
                    folder/(name+".result")],check=True)
