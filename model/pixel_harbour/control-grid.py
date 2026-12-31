"""Reproduce the external checks including failed poses. Run at repository root."""
import json
from pathlib import Path
import subprocess
import sys

from model.pixel_harbour.control import NativeArm, poses, reference

out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
arm=NativeArm()
jobs=[]
for mode,diagonal,room in [('sweep',0,'pocket'),('sweep',24,'pocket'),('hook',0,'pocket'),
                           ('thread',0,'pocket'),('thread',24,'pocket'),('thread',0,'open')]:
    jobs.append((mode+str(diagonal)+room,reference(),diagonal,mode,room,0,0.,63.))
for j,gauge in enumerate((reference(22.,6.4,2.,-17.),reference(),reference(25.,7.,1.5,-30.))):
    for yaw in range(0,360,90):
        jobs.append((f"flat{j}-{yaw}",gauge,24,'touch','pocket',yaw,0.,63.))

for name,*args in jobs:
    state=poses(arm,*args)
    source=out/(name+'.json')
    source.write_text(json.dumps(state))
    folder=out/name
    folder.mkdir(exist_ok=True)
    subprocess.run(['node','model/pixel_harbour/gesture.mjs',source,folder,
                    '--log',out/(name+'.result')],check=True)
