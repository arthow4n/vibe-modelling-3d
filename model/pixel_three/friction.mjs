// Glide, side view. Compare the first ramps with the current ones.
// Assume the pin moves with the hoop and rubs on the slot roof.
// This is an incipient-slip scenario. No measured friction coefficients.
import assert from 'node:assert/strict'
import {camLimit,follower,centre,hinge,rad,level} from '../../docs/objects/three-model.mjs'
import {stroke} from './starts.mjs'

const length=30.5,pin=.875
const [,axis,height]=hinge('glide')
const top=level('glide')-height
const first=stroke('glide')(0)
const {point:[,y,z],force:[,fy,fz]}=first.hit
const direct=(v,w)=>(z-height)*v-(y-centre('glide')[1]-axis)*w
const fmt=x=>+x.toFixed(3)

// Reaction along the ramp and moment about the translating pin.
// t is signed tangential / normal force. The common scale drops out.
function heel({slope:k,radius,reach,drop},angle,t){
  const c=Math.cos(angle*rad),s=Math.sin(angle*rad),a=radius/Math.hypot(1,k)
  const y=-reach*c-drop*s+k*a,z=reach*s-drop*c-a
  const Y=-k+t,Z=1+k*t
  return {Y,Z,M:z*Y-y*Z}
}

// Look for impending forward sliding with 1 N pad normal and shear
// opposing upward motion. At this position the outer edge carries
// an unknown downward load. Use force and moment equilibrium.
function push(geometry,mu,shear){
  const {Y,Z,M}=heel(geometry,0,-mu)
  const v=fy+shear*fz,w=fz-shear*fy
  const solve=C=>{
    const N=(mu*C-v)/Y
    const load=(direct(v,w)+N*M-pin*mu*C)/length
    return {N,load,residual:w+N*Z-load-C}
  }
  const a=solve(0).residual,b=solve(1).residual
  const C=a/(a-b)
  const {N,load,residual}=solve(C)
  assert(C>0&&N>0&&Math.abs(residual)<1e-8)
  return load
}
assert(Math.abs(push(follower,0,0)*length-first.drive)<1e-6)

// Press down with 1 N at the outer corner and optionally draw the rim
// towards the free end. A positive residual opposes the return stroke.
function close(geometry,mu,angle,draw=0){
  const {Y,Z,M}=heel(geometry,angle,mu)
  const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
  const y=-length*c+top*s,z=length*s+top*c
  const N=(z*draw-y+pin*mu)/(M+pin*mu*Z)
  const C=N*Z-1
  assert(N>0&&C>0)
  return N*Y+mu*C-draw
}

function threshold(geometry,angle){
  let a=0,b=.8
  assert(close(geometry,a,angle)<0&&close(geometry,b,angle)>0)
  for(let i=0;i<32;i++){
    const m=(a+b)/2
    if(close(geometry,m,angle)>0)b=m
    else a=m
  }
  return (a+b)/2
}

const previous={reach:7.6,drop:.94,slope:.62,radius:.9}
for(const cam of [previous,follower]){
  console.log('Slope',cam.slope,'return thresholds at 0, 8 and 17 degrees',
    [0,8,Math.min(17,camLimit)].map(a=>fmt(threshold(cam,a))))
  for(const mu of [.25,.35,.40]){
    console.log('Friction',mu,'closing residual, then with .2 N draw',
      fmt(close(cam,mu,0)),fmt(close(cam,mu,0,.2)),
      'lift, then with .3 N opposing shear',fmt(push(cam,mu,0)),fmt(push(cam,mu,.3)))
  }
}
