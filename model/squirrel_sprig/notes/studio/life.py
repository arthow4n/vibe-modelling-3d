"""Form development. Use the same board, lights and millimetre scale as studies."""
from pathlib import Path
import argparse
import numpy as np
from scipy.spatial.transform import Rotation

from studies import Clay


def mask(c,base,pitch,yaw,style):
    rotation=Rotation.from_euler('ZY',[yaw,pitch], degrees=True)
    def mark(p,r,k,angle=0,roll=0,**opts):
        p = np.asarray(base) + rotation.apply(np.asarray(p))
        c.ell(p,r,k,pitch+angle,yaw,roll,**opts)
    # Face lengths, widths, eye recess and ear axes vary with the gesture.
    if style=='sip':
        mark((0,0,0),(15,13,13.2),6)
        mark((-9.3,0,-1.7),(12.8,9,8.5),4,-14)
        mark((-17.2,0,-5.3),(6.1,7,5.6),3.6)
        mark((-22.5,0,-4),(2.3,3.8,2.1),1)
        for s in (-1,1):
            mark((-.5,s*7.9,-4),(9.8,6.1,8),3.4)
            mark((-8.8,s*10.4,1.9),(5.25,2.3,2.45),.65,7,0,hollow=True)
            mark((-8.3,s*9,2.35),(3.75,1.85,1.7),.8,7)
            mark((8.8,s*8.9,14.4),(4.5,4.6,13),
                 3.2,45,-s*19,taper=.49)
            mark((5.5,s*10.4,15.7),(2.9,2.85,9),1,45,-s*19,taper=.41,hollow=True)
    if style=='watch':
        mark((0,0,0),(16,14,13.6),5)
        mark((-10,0,-1.2),(11.3,11.4,7.8),6,-22)
        mark((-19,0,-2.8),(3.7,5.5,3.5),3.6)
        for s in (-1,1):
            mark((-6.8,s*12.7,3.1),(3.1,2.85,2.75),.7,0,hollow=True)
            mark((5.8,s*8.1,16.3),(4.7,6,13.6),
                 3.6,0,-s*12,taper=.35)
            mark((2.3,s*9.9,16.9),(3.8,4,9),1.2,-2,-s*13,taper=.45,hollow=True)
    if style=='wake':
        mark((0,0,0),(14.6,15,14),4)
        mark((-9.3,0,-2.4),(11.9,10,7.0),5,-10)
        mark((-20,0,-2.4),(3.2,4.4,2.7),1)
        for s in (-1,1):
            mark((-7.3,s*12.25,2.9),(5,2.1,1.4),.45,7,s*14,hollow=True)
            mark((3.5,s*8.6,15.4),(5,5.4,11.6),
                 2.8,18,-s*24,taper=.56)


def rill(c, tail=True):
    c.ell((6,3,33),(37,15.5,15),10,-24,5)
    c.ell((25,4,41),(20.5,17,17.1),9)
    c.ell((-21,0,22),(25,13,14.6),9,-20,12)
    for s in (-1,1):
        c.ell((22-s*1.6,4+s*12,30),(12.9,9.7,20),4,32)
        c.ell((23-s*1.6,4+s*14,13),(6.1,5.9,15.5),3,-39)
        c.ell((18-s*1.6,4+s*15,2.8),(16.5,5.7,4.5),2,-4,-s*10)
        c.ell((-15,s*11.4,18),(7.7,5.9,13.5),3.7,-23)
        c.ell((-22-s*2,s*13,7.7),(14,4.8,4.9),2.6, -23,3)
        c.ell((-34-s*4,-1+s*14.5,2.2),(10,4.6,3.7),2,-4,-s*6)
    mask(c,(-43,-5,18.3),-32,21,'sip')
    if tail:
        c.brush([(34,5,45,6,6),(44,5,54,8,7.5),(51,5,70,10,9.5),
                 (46,4,87,14,11),(31,3,96,16.5,13),(11,2,94,15,12),
                 (-7,1,92,11,8),(-25,0,100,2,2)])


def sentry(c):
    c.ell((7,0,28),(22,18.5,30),7)
    c.ell((2,0,51),(15,15,30),8,-14)
    c.ell((-3,0,65),(14.3,14,24),8,-12)
    for s in (-1,1):
        c.ell((-4,s*13,19),(16,12,22),4.4,-32)
        c.ell((-12,s*14,3.5),(18.6,6.6,5.2),3.2,-2,-s*9)
        c.ell((-3,s*11.9,56),(7,6,13),4,9)
        c.ell((-14,s*10,54+s*2),(11,5.4,5),2,18,-s*29)
        c.ell((-21,s*4.9,56+s*2),(5,4.1,7),2.6,12)
    mask(c,(-12,-1,79),9,15,'watch')
    c.brush([(20,0,17,8,8),(33,0,18,9,8),(46,2,27,11,9),
             (51,3,44,13,11),(46,3,61,15,13),(36,2,77,16,13),
             (30,0,94,13,11),(41,-5,113,2,2)])


def dawn(c):
    c.ell((12,4,18),(26,20,20.5),9)
    c.ell((-8,6,32),(17,18,25),11,-28)
    c.ell((-18,0,46),(14,14,21),9,-14)
    for s in (-1,1):
        c.ell((5,4+s*14,16),(18,11,18.6),4,-38)
        c.ell((-9,2+s*13,3.2),(17,7,5.8),3.8,-5,-s*19)
        c.ell((-21+s*5,s*10,28),(8,7,15),4,-13)
        c.ell((-28+s*4,s*9,15),(6.0,5.4,12.5),2.5,4)
        c.ell((-33+s*4,s*9,2.4),(9,5.1,4.0),2.4,-5,-s*13)
    mask(c,(-20,-8,61),7,67,'wake')
    c.brush([(26,4,18,7,7),(38,6,23,9,8),(50,6,38,12,10),
             (50,2,57,15,13),(39,-6,72,17,13),(22,-12,78,13,10),
             (10,-15,89,2,2)])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--step', type=float,default=.48)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    for study in (rill,sentry,dawn):
        clay = Clay(args.step)
        study(clay)
        clay.write(args.out / f'{study.__name__}.ply')
        del clay
