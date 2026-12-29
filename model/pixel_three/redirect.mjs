// A deliberately separate recovery from a missed reach. The finger
// finds the side of the folded loop, turns it, backs out and tries again.
// The hand stays pointed towards the camera, with no second hand.
import assert from 'node:assert/strict'
import {centre,level,turn} from '../../docs/objects/three-model.mjs'
import {designs} from './objects.mjs'
import {surface,work} from './contact.mjs'
import {approach} from './sweep.mjs'
import {sequence} from './motion.mjs'

function nudge(type,angle){
  const [u,v]=turn([43,-18,0],angle)
  const dir=turn([-1,0,0],angle)
  const p={x:u+1.66,y:v+centre(type)[1]+8,z:type==='bow'?5:4,bend:13,tilt:7,angle}
  const hit=approach(surface(p),dir)(designs[type].item('ring',p).mesh,undefined,0)
  assert(hit.point,'no side contact')
  const state={...p,x:p.x+dir[0]*(hit.travel-.0005),y:p.y+dir[1]*(hit.travel-.0005)}
  const {twist,drive}=work(type,state,hit)
  assert(twist<0&&drive<=0,'must turn and stay folded at '+angle)
  return {state,hit,twist,drive,steering:true}
}

export function redirect(type,rows,density){
  const start=rows.at(-1).state.angle
  const stop=18
  // The hand can come away, but the swivel must stay put during that time.
  function free(goal,count,last=false){
    const from={tilt:2,bend:8,...rows.at(-1).state}
    const n=count*density
    const to={...from,...goal}
    assert(to.angle===from.angle)
    for(let i=1;i<=(last?n-1:n);i++){
      const state={...from}
      for(const k of ['x','y','z','tilt','bend'])state[k]=from[k]+(to[k]-from[k])*i/n
      rows.push({state})
    }
  }
  const first=nudge(type,start)
  const {x,y,z}=first.state
  free({z:8.25,tilt:7,bend:13},4)
  free({x:x-3,y},14)
  free({z},3)
  free(first.state,2,true)
  rows.push(first)
  const n=36*density
  for(let i=1;i<=n;i++)rows.push(nudge(type,start+(stop-start)*i/n))
  const p=rows.at(-1).state
  free({x:p.x+4,y:p.y+1.3,z:p.z+1},2)
  free({x:20,y:-57,z:8.1},7)
  free({x:1.66,y:-59,z:4,bend:8,tilt:2},5)
  free({y:-54.8,z:.81},2)
  const again=sequence(type,{angle:stop},density).filter(r=>r.hit)
  free(again[0].state,2,true)
  return rows.concat(again)
}

// A separate response to a crosswise stop. Lay the pad on the
// flat shoulder. Follow one point on it in static friction, then
// lift the hand clear and try again. Normal pressure alone cannot turn it.
export function rub(rows,density){
  const relaxed={x:1.66,y:-59,z:8.5,angle:0,head:0,open:0,bank:0,bend:8,wrist:0,thumb:[.2,-.25,-.2,0]}
  function free(goal,count,omit=false){
    const from={...relaxed,...rows.at(-1).state},to={...from,...goal}
    const n=count*density
    assert(from.angle===to.angle)
    for(let i=1;i<=n-(omit?1:0);i++){
      const state={angle:from.angle}
      const mix=(x,y)=>x+(y-x)*i/n
      for(const k of ['x','y','z','head','open','bank','bend','wrist'])state[k]=mix(from[k],to[k])
      state.thumb=from.thumb.map((x,j)=>mix(x,to.thumb[j]))
      rows.push({state})
    }
  }
  const pad={x:0,y:0,z:0,open:7,bank:5,wrist:2,bend:11,thumb:[.30,-.375,-.2,0]}
  // Track one vertex of the visible pad. Both material points stay
  // together. The complete hand, including the wrist, is checked below.
  const neutral=surface(pad).points
  const low=neutral.findIndex(([,y,z])=>y>-30&&Math.abs(z)<1e-7)
  const tip=neutral[low]
  const radius=26
  const at=angle=>{
    const head=12*Math.cos(angle*Math.PI/180)
    const [u,v]=turn(tip,head)
    const [x,y]=turn([-radius,0,0],angle)
    const state={...pad,head,angle,x:x-u,y:y+centre('span')[1]-v,z:level('span')+.0005}
    const skin=surface(state)
    const mesh=designs.span.item('hub',state).mesh
    const hit=approach(skin,[0,0,-1])(mesh)
    hit.key='hub'
    assert(hit.point&&Math.abs(hit.travel-.0005)<1e-6&&hit.force[2]<-.99999)
    const [a,b]=skin.points[low]
    assert(Math.hypot(a-hit.point[0],b-hit.point[1])<1e-5)
    // One newton of normal load and a hypothetical tangential
    // load of 0.30 N. Retain the actual contact normal separately.
    state.shear=turn([0,.30,0],angle)
    const force=hit.force.map((v,i)=>v+state.shear[i])
    const {twist}=work('span',state,{...hit,force})
    assert(Math.abs(twist+7.8)<1e-5)
    return {state,hit,twist,steering:true}
  }
  const start=at(90)
  free({z:8.5,y:rows.at(-1).state.y-.8},4)
  free({...start.state,z:8.5},6)
  free(start.state,2,true)
  const n=30*density
  for(let i=0;i<=n;i++)rows.push(at(90*(1-i/n)))
  free({z:8.5},2)
  free(relaxed,16)
  const again=sequence('span',{hook:true},density).slice(8*density)
  free(again[0].state,4,true)
  return rows.concat(again)
}
