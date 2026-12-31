"""Fit a standing pocket draw before asking the case to support the hand.

Search a deliberately simple solid envelope, then replay both hand surfaces
against the actual case. Positive z points from the display to the case back.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from examples.fit.arm import NativeArm, Setup
from examples.fit.obstacles import Obstacles, bindings, box, union
from examples.fit.coordination import Coordination, FLEXION

SETUP = Setup((0., 0., 0.), 0.)
START = np.array([185., 89., -622.])
# A side pocket with the back exposed slightly forward. +Y on the phone
# points down the leg. The shoulder frame faces +Y in the room.
FRONT = Rotation.from_euler('z', 18, degrees=True).as_matrix() @ np.array(
    [[0.,0.,1.],[-1.,0.,0.],[0.,-1.,0.]])
SEED = np.array([-1.38,.42,-.01,.92,.15,.02,.15,.23,.11,.08,-.28,
                 .14,.08,.23,.13, .22,0,.62,.27,.11,-.045,.2,.14,.1,-.09,.15,.12])
REST = np.array([-.65,.24,-.05,.26,.23,.05,.07,.23,.11,.08,-.28,
                 .05,.10,.05,.15,.05,0,.05,.15,.05,-.03,.05,.14,.05,-.06,.05,.12])
HOLE = np.array([0.,-34.,0.])
AXIS = np.array([0.,13.4,3.2])


def rotation(axis, angle):
    return Rotation.from_euler(axis,angle,degrees=True).as_matrix()


def radial_box(p,lower,upper,rounding):
    r=np.linalg.norm(p[:,:2],axis=1)
    radial=p[:,:2]/np.maximum(1e-10,r)[:,None]
    radial[r<1e-10]=[1,0]
    h=np.column_stack((r,p[:,2]))
    d,n=box(h,np.array(lower)+rounding,np.array(upper)-rounding)
    return d-rounding,np.column_stack((n[:,0,None]*radial,n[:,1]))


def field(origin, basis, fold, yaw):
    swivel=rotation('z',yaw)
    lift=rotation('x',-fold)

    def geometry(points):
        phone=(points-origin) @ basis
        local=phone-HOLE
        d,n=box(phone,[-40.5,-83.5,-10],[40.5,83.5,7.])
        # Include the plate down to the inside floor. The conservative
        # ring envelope fills the small gap outside its axle.
        outer,g=radial_box(local,[18.75,-10.],[115.,7.],.4)
        use=outer>d
        shell=(np.maximum(outer,d),np.where(use[:,None],g,n))
        floor=box(phone,[-40.,-83.,-9.],[40.,83.,.7])
        ring=(local @ swivel - AXIS) @ lift + AXIS
        distance,direction=radial_box(ring,[12.45,1.1],[17.4,6.1],.8)
        hoop=(distance,direction @ lift.T @ swivel.T)
        # Thigh and pocket edge stay in place as the phone moves.
        room=(points-START) @ FRONT
        gap,direct=union(box(room,[-120.,-120.,-100.],[115.,160.,-13.]),
                         box(room,[-72.,-60.,54.],[72.,105.,56.]))
        product,normal=union(shell,floor,hoop)
        return union((product,normal @ basis.T),(gap,direct @ FRONT.T))
    return geometry


def distal(arm, xyz, R):
    body=arm.radius+19
    # Match the distal capsule and flexor direction used by myohand.mjs.
    # Use the actual geometry's oriented shaft instead of the anatomical Y.
    geo=arm.shapes[15]
    frame=SETUP.frame('r')
    middle=(arm.data.geom_xpos[geo]*1000-arm.midpoint) @ frame.T
    along=frame @ arm.data.geom_xmat[geo].reshape(3,3)[:,2]
    joint=frame @ arm.data.xaxis[arm.free[18]]
    normal=np.cross(joint,middle-xyz[body])
    normal-=along*(along @ normal)
    return middle+8*along, normal/np.linalg.norm(normal), along


def fit(arm, guess, origin, basis, target, toward, approach, target_lateral, *, mode, check=None, natural=False):
    """Optimise position, orientation and wrist approach within native limits."""
    prior=Coordination()
    scale=np.array([.8,.4,.65,.6,.7,.3,.45]+[.35]*20)
    # The reference coordinate across the distal capsule is the tangent
    # used by the independent opening calculation. This is a target only.
    def main(q):
        xyz,R=arm.pose(SETUP,'r',q)
        tip,n,u=distal(arm,xyz,R)
        wrist=(xyz[arm.radius+1]-origin) @ basis
        wrist_length=(xyz[arm.radius+17]-xyz[arm.radius+1]) @ basis
        if mode=="sweep":
            tip=sum(t["w"]*(xyz[arm.radius+t["j"]]+R[arm.radius+t["j"]]@t["p"])
                    for t in bindings()[0][401])
        vec=(tip-origin) @ basis - target
        errors=np.r_[vec*2.,(n@basis-toward)*5.,(u@basis-approach)*3.,
                     (wrist[0]-target_lateral)*.035, max(0.,wrist[1]+132)*.06,
                     max(0.,wrist[2]-55.)*.04, wrist_length[0]*.02,
                     (q-guess)/scale*.5,prior.cost(q[FLEXION])*.13]
        return errors,xyz,R

    # Only the shoulder, wrist and middle finger affect the target.
    # Retain exact sparse obstacle derivatives for the full hand.
    bounds=arm.bounds.T.copy()
    if not natural:
        # Original narrow posture search, preserved for direct comparison.
        bounds[0,0]=max(bounds[0,0],-1.6)
        bounds[:,6]=[-.34,.40]
        bounds[:,12]=[.045,.14]
        bounds[:,16]=[-.05,.03]
        bounds[:,20]=[-.075,-.02]
        bounds[:,24]=[-.14,-.07]
        bounds[:,5]=[-.15,.36]
    def residual(q):
        e,x,R=main(q)
        if check is None:return e
        misses,_=check.evaluate(SETUP,'r',x,R,arm.expand)
        return np.r_[e,misses*5]
    def jac(q):
        e,x,R=main(q)
        if check is not None:
            _,J=check.evaluate(SETUP,'r',x,R,arm.expand)
        D=np.zeros((len(e),27))
        D[-35:-8]=np.diag(.5/scale)
        D[-8:,FLEXION]=prior.matrix*.13
        for j in [0,1,2,3,4,5,6,15,16,17,18]:
            small=1e-6 if q[j]+1e-6<=bounds[1,j] else -1e-6
            q1=q.copy()
            q1[j]+=small
            D[:,j]=(main(q1)[0]-e)/small
        return D if check is None else np.vstack([D,J*5])
    solution=least_squares(residual,np.clip(guess,*bounds),jac=jac,bounds=bounds,ftol=1e-6,xtol=1e-6)
    return solution.x


def show(arm,q,origin,basis):
    xyz,R=arm.pose(SETUP,'r',q)
    p,n,u=distal(arm,xyz,R)
    print("wrist, tip, palmar, shaft, torso",np.round((xyz[arm.radius+1]-origin)@basis,1),
          np.round((p-origin)@basis,2),np.round(n@basis,2),np.round(u@basis,2),
          round(arm.body_gap()[0],2),flush=True)


def trial(arm, diagonal, search, fold, yaw, guess, mode):
    B=FRONT @ rotation('z',diagonal)
    O=START
    # Start near the bottom of the rounded crown, then follow that
    # material. Independently test back-facing and diagonal placements.
    mount=rotation('z',yaw)
    turn=mount @ rotation('x',-fold)
    offset=np.array([0.,-5.8,8.9]) @ mount
    target=HOLE+mount @ AXIS+turn @ (offset-AXIS)
    normal=turn @ mount.T @ np.array([0.,-.928,-.372])
    shaft=turn @ mount.T @ np.array([0.,.372,-.928])
    if mode=="sweep":
        a=np.deg2rad(63.)
        edge=np.array([0.,-13.25,5.3])
        along=np.array([0.,-np.cos(a),-np.sin(a)])
        target=HOLE+mount@AXIS+turn@(mount.T@(edge-along*1.04)-AXIS)
        normal=turn@mount.T@along
        shaft=turn@mount.T@np.array([0.,np.sin(a),-np.cos(a)])
    q=fit(arm,guess,O,B,target,normal,shaft,0.,mode=mode)
    if not search:show(arm,q,O,B)
    if search:
        scene=Obstacles(arm,field(O,B,fold,yaw),gap=.15,self_gap=.2)
        q=fit(arm,guess,O,B,target,normal,shaft,0.,mode=mode,check=scene)
        show(arm,q,O,B)
    return q


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fit",action="store_true")
    parser.add_argument("--save",type=Path)
    parser.add_argument("--fold",type=float,nargs="+",default=[0.])
    parser.add_argument("--diagonal",type=float,default=0.)
    parser.add_argument("--yaw",type=float,default=0.)
    parser.add_argument("--mode",choices=("sweep","hook"),required=True)
    args=parser.parse_args()
    arm=NativeArm()
    q=SEED
    poses=[]
    for a in args.fold:
        q=trial(arm,args.diagonal,args.fit,a,args.yaw,q,args.mode)
        poses.append(q.tolist())
    if args.save:
        args.save.write_text(json.dumps(dict(start=START.tolist(),basis=FRONT.tolist(),
            strategy=args.mode,diagonal=args.diagonal,fold=args.fold,yaw=args.yaw,left=REST.tolist(),poses=poses)))
