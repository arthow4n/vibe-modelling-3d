"""Check the quarter-steps between sampled open-control positions."""
from pathlib import Path
import subprocess
import json
import sys
import numpy as np

from examples.fit.arm import NativeArm
from model.pixel_harbour.reach import SETUP, FRONT, distal

root=Path(sys.argv[1])
data=json.loads((root/"advance.json").read_text())
q=np.array(data['poses'])
dense=[a+(b-a)*t/4 for a,b in zip(q,q[1:]) for t in range(4)]+[q[-1]]
arm=NativeArm()
for angles in dense:
    xyz,R=arm.pose(SETUP,"r",angles)
    p,n,u=distal(arm,xyz,R)
    tip=(p-data["start"])@FRONT
    print("position, relative to ring, torso",np.round(tip,3),
          round(tip[1]-data['control']['pivot'][1],4),round(arm.body_gap()[0],3))
data.update(poses=np.array(dense).tolist(),fold=[90.]*len(dense))
source=root/"dense.json"
source.write_text(json.dumps(data))
subprocess.run(["node","model/pixel_harbour/gesture.mjs",source,"--log",root/"dense.result"],check=True)
