// A deliberately separate recovery from a missed reach. The finger
// finds the side of the folded loop, turns it, backs out and tries again.
// The hand stays pointed towards the camera, with no second hand.
import assert from 'node:assert/strict'
import {centre,turn} from '../../docs/objects/three-model.mjs'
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
