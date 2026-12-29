// Sensitivity of the first fraction of motion. All forces are illustrative.
// A positive value is a work balance, not a way of measuring friction.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {cam,camLimit,follower,ridge,spanLimit} from '../../docs/objects/three-model.mjs'
import {stroke} from './starts.mjs'

const fmt=v=>+v.toFixed(3)
const {slope:k,reach,drop,radius}=follower
const r=radius/Math.hypot(1,k)

// While a follower bears on the ramp, the horizontal component of ramp
// reaction balances the forward push, ignoring slot friction. Resolve a
// normal and an opposing sliding force at the actual point of tangency.
// This returns an effective moment arm in mm.
function leverage(mu){
  return drop+r+(reach-k*r)*(1-k*mu)/(k+mu)
}
assert(Math.abs(leverage(0)-cam(0).rate)<1e-8)

function start(type){
  const first=stroke(type)(0)
  const {point:[,y,z],force:[,fy,fz]}=first.hit
  for(const ramp of type==='glide'?[0,.25]:[0]){
    const [u,v]=type==='span'?[1/ridge(0,0).gain,1]:
      [z-3.04+(type==='glide'?leverage(ramp):0),-(y+(type==='bow'?20.6:21.6))]
    const normal=u*fy+v*fz
    const tangent=Math.hypot(u*fz-v*fy)
    if(!ramp)assert(Math.abs(normal-first.drive)<1e-5)
    const arm=type==='bow'?31.5:type==='glide'?30.5:1
    console.log(type,'ramp friction',ramp,'gain',fmt(normal/arm),
      'input at 0.2 N',fmt(.2*arm/normal),'tangential / normal to cancel',fmt(normal/tangent),
      'gain with 0.3 adverse shear',fmt((normal-.3*tangent)/arm))
  }
}

function end(slide,rise){
  // Raising the hinge by h uses h/k of travel before the ramp lifts.
  let lo=0,hi=camLimit
  for(let i=0;i<32;i++){
    const mid=(lo+hi)/2
    if(cam(mid).s<slide-rise/k)lo=mid
    else hi=mid
  }
  const b=lo*Math.PI/180
  // Track the outer lower corner of the unrounded blank.
  const up=rise+30.5*Math.sin(b)+.56*(Math.cos(b)-1)
  console.log('Glide travel, rise, end angle, tip lift',slide,rise,fmt(lo),fmt(up))
}

const data=JSON.parse(fs.readFileSync(new URL('../../docs/objects/three-reaches.json',import.meta.url)))
for(const type of ['bow','glide','span']){
  start(type)
  // How much brake torque would keep the assumed yaw at first lift?
  // Use each reach's own first contact on the moving part.
  const arm=type==='bow'?31.5:type==='glide'?30.5:1
  for(const name of ['straight','diagonal','other','skew','opposite','offset']){
    const row=data[type][name]
    if(!row)continue
    const p=row.poses[row.at]
    const press=.2*arm/p.drive
    console.log(type,name,'normal, thrust towards camera, swivel torque',
      fmt(press),fmt(press*p.force[1]),fmt(press*p.twist))
  }
}
for(const [s,h] of [[3.6,0],[3.6,.4],[3.2,.4],[3.2,.6]])end(s,h)

// Check the matched 1:1 roof and taper at the stud tip
// and root of the taper for nominal and displaced link positions.
for(const shift of [-.32,0,.32]){
  const roof=x=>5.98-(x+shift-15.32)
  const gap=Math.min(roof(16.38)-2.75-1.64,roof(17.76)-2.75-.26)
  console.log('Span stud shift, overhead gap',shift,fmt(gap))
  assert(gap>.2)
}
for(const t of [0,.4,4,spanLimit]){
  const {gain}=ridge(t,0)
  console.log('Span near travel, height, near slope',t,fmt(ridge(t,0).z),fmt(gain/2))
}

// With only track end stops the closed links could go over centre.
// Account separately for the two central lands under the sleeve ends
// and the inner eyes. Assumes centred, aligned parts and a rigid back.
const extension=Math.hypot(21.3,2.65)-21.3
assert(extension<.27)
const sleeve=3.05+2.35-.29, eye=2.92+2.35, lash=(2.15-1.75)/2
const rise=eye-(2.75+.85)
console.log('Span extension to flatten, lowest sleeve, inner eye, pin, eye rise over lifted foot',
  fmt(extension),fmt(sleeve),fmt(eye),fmt(eye-lash),fmt(rise))
assert(rise>1.6&&sleeve>5&&eye-lash>5)

// One simply supported, round, straight pin with two symmetric point loads.
// The lever measured from each support to the nearer load matters more
// than the average shear value. N / mm² is MPa. No material allowables.
for(const load of [2.8,8]){
  const d=1.75, shear=load/(2*Math.PI*(d/2)**2)
  const stress=a=>fmt((load/2)*a*32/(Math.PI*d**3))
  console.log(load,'N, double shear, hoop leg, Span ends inner/outer, hypothetical midspan',
    fmt(shear),stress(4.65),stress(1.85),stress(8.45),stress(13.45))
}
