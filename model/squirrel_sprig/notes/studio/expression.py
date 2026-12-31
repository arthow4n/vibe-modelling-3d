"""Last clay pair. A low drink and the lighter, lifting stance."""
from pathlib import Path
import argparse

import numpy as np
from scipy.spatial.transform import Rotation

from studies import Clay


def head(c,at,angles,sipping,detail=True):
    rot=Rotation.from_euler('ZYX',angles,degrees=True)
    def mark(p,r,k,angle=0,roll=0,turn=0,**opts):
        p = np.asarray(at) + rot.apply(p)
        angles=(rot*Rotation.from_euler('ZYX',[turn,angle,roll],degrees=True)).as_euler('ZYX',degrees=True)
        c.ell(p,r,k,angles[1],angles[0],angles[2],**opts)
    # Tilt both cheek line and brow with the skull. The very short lip is narrower than either.
    mark((0,0,0),(16.4,14.5,14.3),6)
    mark((-9.4,0,-1.7),(12.3,10.5,9),5,-18)
    mark((-17.2,0,-5.7),(6.1,7.5,5.9),3.7)
    if detail:
        mark((-22.7,0,-4.5),(2.65,4.35,2.4),.84)
    for s in (-1,1):
        mark((1.1,s*9,-4),(10.7,6.6,8.65),3.9)
        if detail:
            mark((-8.8,s*10.4,4.4),(6.4,3.8,3.6),2.6,-2,s*8,-s*28)
        if detail:
            mark((-9.3,s*12.6,2.9),(5.4,3.4,4.3),1.1,10,s*10,-s*28,hollow=True)
            mark((-9.2,s*11.3,3.05),(4.1,2.9,3.42),.94,10,s*10,-s*28)
        rake=50 if sipping else 10
        x=9.9 if sipping else 6.1
        z=13.1 if sipping else 17.1
        h=12.4 if sipping else 14.8
        mark((x,s*9.1,z),(5.1,5.8,h),3.1,rake+s*4,-s*13,-s*13,taper=.44)
        if detail:
            mark((x-3.85,s*10.7,z+(3.8 if sipping else 1.2)),
                 (3.4,4.1,h*.71),1.3,rake+s*4,-s*13,-s*13,taper=.42,hollow=True)


def eddy(c,tail=True,detail=True):
    c.ell((7,4,36),(38,15.7,15),10,-25,6)
    c.ell((25,6,43),(20.5,17,17.1),9)
    c.ell((-18,0,24),(24,13.4,14.2),9,-21,14)
    for s in (-1,1):
        c.ell((22-s*1.6,6+s*12,32),(13.7,9.7,20),4,32)
        c.ell((23-s*1.6,6+s*14,14),(6.1,5.9,17.5),3,-39)
        c.ell((18-s*1.6,6+s*15,2.8),(16.5,5.7,4.5),2,-4,-s*10)
        c.ell((-14,s*11.4,19),(7.7,5.9,13.5),3.7,-23)
        c.ell((-20-s*2,s*13,8.4),(14,4.8,4.9),2.6, -24,3)
        c.ell((-32-s*4,-1+s*14.5,2.2),(10,4.6,3.7),2,-4,-s*6)
    head(c,(-41,-6,19.5),[24,-31,2],True,detail)
    if tail:
        c.brush([(34,6,45,6,6),(44,6,54,8,7.5),(51,6,69,10,9.5),
                 (46,6,85,14,11),(31,6,94,16.5,13),(11,6,92,15,12),
                 (-7,6,89,11,8),(-25,6,96,2,2)])


def sprig(c,tail=True,detail=True):
    c.ell((5,0,22),(22,18.3,25.4),6)
    c.ell((0,-.8,44),(15.8,15.4,31),10,-13,6)
    c.ell((-6,-3.1,59),(14,14.2,24.8),8,-16,20)
    for s in (-1,1):
        c.ell((-4,s*13,19),(15.6,12.1,21),3.7,-39)
        c.ell((-13+s*1.1,s*14,3.3),(18,6.6,5.4),2.8,-3,-s*10)
        c.ell((-5,-.4+s*12.4,52),(6.5,5.8,13),4,13)
        c.ell((-15,-2+s*11,45.5+s*2),(11,5.1,5.1),2.5,8,-s*29)
        c.ell((-23,-3+s*5.5,43+s*2),(4.9,4.45,7.8),2.6,23,-s*14)
    head(c,(-16,-6.8,75),[32,12,-7],False,detail)
    if tail:
        c.brush([(17,0,18,8,8),(33,0,23,9,8),(48,0,32,11,9),
                 (52,0,49,13,11),(46,0,67,16.7,13),(32,0,83,15.6,13),
                 (25,0,99,10,9),(30,0,112,2,2)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--step', type=float,default=.55)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for study in (eddy,sprig):
        clay = Clay(args.step)
        study(clay)
        clay.write(args.out / f'{study.__name__}.ply')
        del clay
