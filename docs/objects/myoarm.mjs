// MyoSim 0.2.3 myoarm_r_chain.xml, 0a3e0814f68d01be9bd0700054d759236e1ea951.
// Copyright 2025 Vikash Kumar, Vittorio Caggiano. Apache 2.0, myosim-license.txt.
// Derived kinematics only. mm, radians. Shoulder reference is the midpoint
// between neutral humeral heads. At yaw zero face +Y, up +Z. Reflect the
// *whole* right chain in the person's sagittal plane for the left side.
import {hand,add,apply,mul,product,rotate,joints} from './myohand.mjs'

const elevationAxis=[.004799951,.999089206,.042399509]
// Intersect each driving joint's range with all its active affine dependents.
export const limits=[[-1.658,2.242],[0,.75/.242],[-1.571,2.094],[0,2.269],
                     ...joints.map(j=>j[3])]

// Cubic spline through equally spaced joint samples. Keep separate curves
// on each side of a mechanism change. Never clamp overshooting joints —
// reach() and the contact checks must see the actual interpolated pose.
export function jointPath(poses){
  const n=poses.length-1
  if(n<3||!poses[0].length||!poses.every(q=>q.length===poses[0].length&&q.every(Number.isFinite)))
    throw Error('Expected four or more uniform joint samples')
  // Second derivatives in sample units. With not-a-knot boundaries the
  // first and last interior derivatives are just second differences.
  const curves=poses[0].map((_,j)=>{
    const y=poses.map(q=>q[j]),m=[],upper=[]
    const diff=i=>y[i+1]-2*y[i]+y[i-1]
    m[1]=diff(1)
    m[n-1]=diff(n-1)
    upper[1]=0
    for(let i=2;i<n-1;i++){
      upper[i]=1/(4-upper[i-1])
      m[i]=(6*diff(i)-m[i-1])*upper[i]
    }
    for(let i=n-2;i>1;i--)m[i]-=m[i+1]*upper[i]
    m[0]=2*m[1]-m[2]
    m[n]=2*m[n-1]-m[n-2]
    return {y,m}
  })
  return t=>{
    if(!(t>=0&&t<=1))throw Error('Joint path fraction')
    const x=t*n,i=Math.min(n-1,Math.floor(x)),b=x-i,a=1-b
    return curves.map(({y,m})=>a*y[i]+b*y[i+1]+
      ((a*a*a-a)*m[i]+(b*b*b-b)*m[i+1])/6)
  }
}

export function reach(side,q,centre,yaw=0) {
  if(!['r','l'].includes(side)||q.length!==limits.length||!q.every(Number.isFinite)||
    !Number.isFinite(yaw)||
    !limits.every(([a,b],j)=>q[j]>=a-1e-8&&q[j]<=b+1e-8)||
    centre.length!==3||!centre.every(Number.isFinite))throw Error('MyoArm pose or setup')
  const [plane,elevation,rotation,bend]=q
  const sign=side==='r'?1:-1
  const facing=rotate([0,0,1],yaw)
  const trunk=product(facing,[[0,1,0],[0,0,1],[sign,0,0]])
  let R=trunk
  function turn(axis,angle){R=product(R,rotate(axis,angle))}
  const step=(p,v)=>add(p,apply(R,v))
  // The unrotscap and unrothum equality joints undo each group of
  // rotations in reverse order after the corresponding translation.
  const clavicle=add(centre,apply(facing,[25.465*sign,23.88,13.93]))
  turn([.015299995,.989298698,-.145099956],-.242*elevation)
  turn([-.994472544,0,-.104996952],.1025*elevation)
  const scapula=step(clavicle,[-14.33,20.07,135.5])
  R=trunk
  turn([.157094932,.947268593,-.27929088],-.049*elevation)
  turn([-.75408404,.297594016,.585487031],.396*elevation)
  turn([.637699853,.118599973,.761099825],.178*elevation)
  const shoulder=step(scapula,[-9.55,-34,9])
  R=trunk
  turn(elevationAxis,plane)
  turn([-.998261373,.002299911,.058897722],elevation)
  turn(elevationAxis,rotation-plane)
  const upper={name:'humerus_coll_r',a:step(shoulder,[0,10,0]),
    b:step(shoulder,[0,-270,0]),r:42}
  const elbow=step(shoulder,[6.1,-290.4,-12.3])
  turn([.049400411,.036600308,.998108219],bend)
  const ulna={name:'ulna_coll_r',a:step(elbow,[-20,0,5]),
    b:step(elbow,[5,-200,40]),r:15}
  const radius=step(elbow,[.4,-11.5,20])
  // hand() expects the location before pronation, and a proper rotation.
  const h=hand(side,q.slice(4),[R[0],R[1],mul(R[2],sign)],step(radius,[18,-242,25]))
  return {...h,arm:{centre,yaw,clavicle,shoulder,elbow,upper,ulna,q}}
}
