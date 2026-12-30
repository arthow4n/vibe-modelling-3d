// Two independent ways of asking which way a USB-side push acts.
// These first-touch tests prescribe a backed case. They make no claim
// about force transmission through the pocket or the rest of the reach.
import assert from 'node:assert/strict'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import * as arc from './engage.mjs'

export function compare({review,entries,lane},tilt=2){

const fixed=entries(0).filter(p=>p.key!=='ring')
const ring=inspectSurface(review.base.ring)
const raised=inspectSurface(review.raised(.05))
const dipped=inspectSurface(review.raised(-.05))
const middle=h=>h.shapes.filter(p=>p.name.includes('ph3_'))
const low=s=>s.a?Math.min(s.a[2],s.b[2])-s.r:
  s.c[2]-Math.hypot(...s.size.map((r,i)=>r*s.R[i][2]))

// Keep the full set of anatomical primitives in their original pose.
// Re-seat the lowest middle finger primitive at the stated height.
// Find the contact using the true ellipsoid test, including the nail.
function native(z){
  const init={x:1.66,y:-57.5,z:0,tilt}
  const up=z-Math.min(...middle(reaching(init)).map(low))
  function hand(y){return reaching({...init,z:up,y})}
  function touches(y){return middle(hand(y)).some(s=>ring.bound(s)<0)}
  let a=-65,b=-50
  assert(!touches(a)&&touches(b))
  for(let i=0;i<24;i++){
    const m=(a+b)/2
    if(touches(m))b=m
    else a=m
  }
  const h=hand(a),skin=forearm(h,144)
  const contact=h.shapes.filter(s=>ring.bound(s)<1e-5)
  assert.equal(contact.length,1)
  const [s]=contact
  assert(middle(h).includes(s))
  let gap=5
  for(const p of fixed){
    assert(!p.index.against(skin).length)
    for(const shape of h.shapes)gap=Math.min(gap,p.index.bound(shape,5))
  }
  assert(gap>0)
  const opens=raised.bound(s)>0
  assert(opens===(dipped.bound(s)<0))
  const skinGap=ring.closest(skin,5)?.gap
  return {z,pad:up,part:s.name,opens,clearance:gap,skinGap,
    skinCrosses:ring.against(skin).length>0}
}

// Try a low central stroke and the same aim shifted 6 mm either side.
// A number is the opening moment in N mm for 1 N along the normal.
const rigid=[.65,1.15,2.15,3.8].map(native)
const angles=[-180,-150,-120,-90,-60,-45,-30,-20,-10,0,10,20,30,45,60,90,120,150]
const survey=[-4.34,1.66,7.66].map(x=>{
  const result=angles.map(lane(x)).map(p=>p.block||+p.drive.toFixed(3))
  return {x,z:1.15,result}
})
return {rigid,angles,survey}
}
if(import.meta.main){
  const result=compare(arc)
  assert.deepEqual(result.rigid.map(p=>p.opens),[true,true,true,false])
  assert(result.rigid.every(p=>!p.skinCrosses&&p.skinGap>1))
  console.log(JSON.stringify(result,null,2))
}
