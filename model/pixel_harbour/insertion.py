"""Small forward increments after calibration, then a deliberate skew control."""
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from examples.fit.arm import NativeArm
from examples.fit.obstacles import Obstacles
from model.pixel_harbour.control import field
from model.pixel_harbour.reach import FRONT, fit, show


def advance(source):
    cfg=source["control"]
    O=np.array(source["start"])
    assert source['diagonal']==0 and source['room']=='pocket'
    mid=np.array(cfg["pivot"])+[0.,0.,cfg["radius"]]
    a=np.deg2rad(9.)
    normal=np.array([0.,-np.sin(a),-np.cos(a)])
    shaft=np.array([0.,np.cos(a),-np.sin(a)])
    q=np.array(source["poses"][0])
    arm=NativeArm()
    scene=Obstacles(arm,field(O,FRONT,cfg,90.,0.,"pocket"),
                    gap=.38,self_gap=.58,edge_segments=2)
    result=[]
    for distance in np.arange(-18.,21.,2.):
        q=fit(arm,q,O,FRONT,mid+distance*shaft,normal,shaft,0.,mode="hook",
              check=scene,natural=True)
        show(arm,q,O,FRONT)
        result.append(q.tolist())
    return dict(source,poses=result,fold=[90.]*len(result))


if __name__=="__main__":
    root=Path(sys.argv[1])
    record=advance(json.loads((root/"lower.json").read_text()))
    for name in ("advance","shift"):
        data=dict(record)
        if name=="shift":
            origin=np.array(record["start"])+FRONT@[12.,0.,0.]
            data['origins']=[origin.tolist()]*len(record['poses'])
        path=root/(name+".json")
        path.write_text(json.dumps(data))
        target=root/name
        target.mkdir(exist_ok=True)
        subprocess.run(["node","model/pixel_harbour/gesture.mjs",path,target,"--log",
                        root/(name+".result")],check=True)
