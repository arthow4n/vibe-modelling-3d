// Diagnostic only. Probe Arc using the actual review triangles, including
// the scoop and the fitted rim. The arm and static balances are independent
// tests in handling.py. No moving-hand view is published from this search.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {arc} from '../../docs/objects/pixel-arc.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {subtract} from '../../docs/objects/solids.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {vertices} from '../../docs/objects/webxr-hand.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../pixel_three/sweep.mjs'

const source=new URL('../../docs/objects/pixel-arc.json',import.meta.url)
export const data=JSON.parse(fs.readFileSync(source))
export const review=arc(data)

// Keep both candidates on the same recorded hand, motion and contacts.
export function pickup(data,review){
const {gauge,...bodies}=review.base
const pose=a=>({...bodies,ring:review.raised(a)})
const surface=p=>forearm(reaching(p),144)
const clamp=v=>Math.min(1,Math.max(0,v))
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
const fixed=Object.entries(bodies).filter(([k])=>k!=='ring')
const around=Object.fromEntries(fixed.map(([k,m])=>[k,inspectSurface(m)]))
function entries(a,yaw=0){
  if(yaw){
    assert.equal(a,0)
    return review.pose({page:'mount',at:yaw}).parts.filter(p=>p.key!=='gauge')
      .map(({key,mesh})=>({key,mesh,index:key==='rotor'||key==='ring'?
        inspectSurface(mesh):around[key]}))
  }
  return Object.entries(pose(a)).map(([key,mesh])=>({
    key,mesh,index:around[key]||inspectSurface(mesh)
  }))
}
const distance=(index,a)=>index.near({a,b:a,r:0},.2).gap

// Positive work per N corresponds to opening. Swivel torque also matters
// because an oblique push can turn the hub away from the finger.
function work(hit){
  const [x,y,z]=subtract(hit.point,data.pivot),[u,v,w]=hit.force
  return {drive:z*v-y*w,twist:x*v-(hit.point[1]-data.bearing)*u}
}

function load(a,x=1.66){
  const z=a<6?1.15+a*.04:a<12?1.39+(a-6)*.15:a<25?2.29+(a-12)*.235:
    a<40?5.345+(a-25)*.21:8.495+(a-40)*.07-Math.max(0,a-81)*.2
  const p={a,x,y:-112,z,ext:clamp((a-55)/36),curl:Math.max(0,a-81)/25}
  const hit=approach(surface(p),[0,1,0])(review.raised(a))
  assert(hit.point,'Missed the ring')
  p.y+=hit.travel-.0005
  return {p,hit,...work(hit)}
}

// Height for the middle pad, screening against the whole assembly below it.
function above(p){
  const down=approach(surface({...p,z:0}),[0,0,-1])
  return Math.max(...fixed.map(([,m])=>-down(m).travel))
}

// On the way through, bring the back of the finger to the underside
// of the bow. Reject a first hit on a lower arm or a heel.
function top(p){
  const hit=approach(surface({...p,z:0}),[0,0,1])(review.raised(p.a),
    ids=>ids.some(i=>bodies.ring.points[i][1]<-47))
  assert(hit.point&&hit.point[2]>15,'Lost the upper contact')
  return {p:{...p,z:hit.travel-.0005},hit,...work(hit)}
}

function boundary(f){
  let a=0,b=1
  assert(!f(a)&&f(b),'Contact outside bracket')
  for(let i=0;i<20;i++){
    const t=(a+b)/2
    if(f(t))b=t
    else a=t
  }
  return a
}

// Eight millimetres further, flexing until a palmar pad also touches.
// The same unscaled hand supplies all the neighbouring fingers.
function seat(s,angle){
  const bend=(t,c)=>({...s,y:s.y+8*t,a:s.a+(angle-s.a)*t,
    thumb:mix([.2,-.25,-.2,0],[.30,-.375,-.2,0],t),curl:s.curl+c*t})
  const c=boundary(v=>{
    const {p}=top(bend(1,v))
    return p.z-above(p)<.00025
  })
  return t=>bend(t,c)
}

const names=['thumb','index','middle','ring','little']
function digit(skin,key){
  const id=names.indexOf(key)
  const ids=vertices.map(v=>v.slice(3).some((j,i)=>i%2===0&&Math.floor(j/5)===id&&j%5>=1))
  const faces=skin.faces.filter(f=>f.every(i=>ids[i]))
  return {points:skin.points,faces}
}
function stop(parts,p,key,at){
  const {faces}=digit(surface(p),key)
  const t=boundary(step=>{
    const mesh={points:surface({...p,[key]:at(step)}).points,faces}
    return parts.some(e=>e.index.against(mesh).length)
  })
  return at(t-.000008)
}
function pad(parts,p,finger){
  const dir=finger==='thumb'?[1,0,0]:finger==='little'?[-1,0,0]:[0,0,-1]
  const probe=approach(digit(surface(p),finger),dir)
  const c=parts.map(({key,mesh})=>({key,...probe(mesh,undefined,0)}))
    .sort((a,b)=>a.travel-b.travel)[0]
  assert(c.travel<.001&&['plate','rotor','sleeve'].includes(c.key),finger+' missed')
  return {finger,...c}
}

function grip(rows,angle){
  const start=rows.at(-1).p
  const parts=entries(angle)
  function phase(name,n,move,keys=[]){
    for(let i=1;i<=n;i++){
      const row=top(move(i/n))
      if(i===n&&keys.length)row.pads=keys.map(k=>pad(parts,row.p,k))
      rows.push({...row,phase:name})
    }
    return rows.at(-1).p
  }
  const p=phase('curl',angle-95,seat(start,angle),['middle'])
  const index=stop(parts,p,'index',t=>.58*t)
  const ring=stop(parts,p,'ring',t=>.58*t)
  const q=phase('brace',8,t=>({...p,index:index*t,ring:ring*t}),names.slice(1,4))
  const thumb=[.30,-.20,-.26,-.32],little=[.13,-.246,.05,.05]
  const r=phase('spread',7,t=>({...q,thumb:mix(q.thumb,thumb,t),little:mix([0,-.145,.03,.015],little,t)}))
  const a=stop(parts,r,'thumb',t=>mix(thumb,[.18,-.21,-.51,-.48],t))
  const b=stop(parts,r,'little',t=>mix(little,[.175,-.12,.06,.04],t))
  phase('edge',6,t=>({...r,thumb:mix(thumb,a,t),little:mix(little,b,t)}),names)
  return p
}

// Test a high miss and skewed entries on the same closed bow, including
// the tendency to drive the swivel before the hinge has opened.
function first(head,z){
  const angle=head*Math.PI/180
  const dir=[-Math.sin(angle),Math.cos(angle),0]
  const p={head,a:0,x:1.66-dir[0]*40,y:-57.5-dir[1]*40,z}
  const hit=approach(surface(p),dir)(bodies.ring)
  p.x+=dir[0]*(hit.travel-.0005)
  p.y+=dir[1]*(hit.travel-.0005)
  return {head,z,...work(hit),floor:above(p)}
}

// Check the same low, straight entry with the case parked off its marks.
// Undo the swivel for the hinge moment but keep every obstacle in the
// actual turned pose. This screens first touch only.
function lane(x=1.66,z=1.15){
  const reach=y=>surface({x,y,z})
  const probe=approach(reach(-60),[0,1,0])
  return function parked(at){
    const scene=review.pose({page:'mount',at}).parts
    const rotor=scene.find(p=>p.key==='rotor')
    const bow=scene.find(p=>p.key==='ring')
    const hit=probe(bow.mesh)
    if(!hit.point)return {block:'miss'}
    if(probe(rotor.mesh).travel<=hit.travel)return {block:'rotor'}
    const skin=reach(-60+hit.travel-.0005)
    for(const [key,index] of Object.entries(around))
      if(key!=='rotor'&&index.against(skin).length)return {block:key}
    const c=Math.cos(at*Math.PI/180),s=Math.sin(at*Math.PI/180)
    function undo([x,y,z],origin){
      y-=origin
      return [x*c+y*s,origin-x*s+y*c,z]
    }
    return work({point:undo(hit.point,data.bearing),force:undo(hit.force,0)})
  }
}

// If the bow turned away in a pocket, use a flat roof as the finger
// target. The same material point of the pad follows the same arch.
// A vertical normal alone produces no swivel torque. The tangential
// force below is conditional on sticking, with no load on the bow.
function recover(first){
  const high=Math.max(...bodies.rotor.points.map(p=>p[2]))
  const p={head:0,tilt:7,bend:13,x:0,y:0,z:0,a:0,ext:0,curl:0}
  const sole=surface(p).points
  const i=sole.findIndex(t=>Math.abs(t[2])<1e-7)
  assert(i>0&&Math.min(...sole.map(t=>t[2]))>-.0001)
  const [dx,dy]=sole[i],u=-20.5,v=data.pivot[1]-data.bearing
  const r=Math.hypot(u,v)
  const rows=[]
  function touch(yaw){
    const c=Math.cos(yaw*Math.PI/180),s=Math.sin(yaw*Math.PI/180)
    const x=u*c-v*s,y=u*s+v*c
    const finger={...p,x:x-dx,y:y+data.bearing-dy,z:high+.0005}
    const rotor=review.pose({page:'mount',at:yaw}).parts.find(k=>k.key==='rotor')
    const skin=surface(finger)
    const hit=approach(skin,[0,0,-1])(rotor.mesh)
    assert(hit.force[2]<-.99999&&Math.abs(hit.travel-.0005)<1e-5)
    assert(Math.hypot(...subtract(skin.points[i],hit.point))<.00051)
    const force=[.30*y/r,-.30*x/r,-1.]
    const {twist}=work({...hit,force})
    assert(Math.abs(twist+.30*r)<1.e-5)
    return {p:finger,phase:'redirect',yaw,hit:{key:'rotor',...hit},twist}
  }
  function free(goal,count,omit=false){
    const prior=rows.at(-1),start=prior.p
    for(let n=1;n<=(omit?count-1:count);n++){
      const target={...start}
      for(const [k,to] of Object.entries(goal))target[k]=start[k]+n*(to-start[k])/count
      rows.push({p:target,phase:'reach again',yaw:prior.yaw})
    }
  }
  const start=touch(180)
  rows.push({p:{...p,x:start.p.x,y:-95,z:9},phase:'find',yaw:180})
  free({y:start.p.y},40)
  free({z:start.p.z},4,true)
  for(let angle=180;angle>=0;angle-=2)rows.push(touch(angle))
  free({z:9},4)
  free({x:first.x,y:first.y},40)
  free({z:first.z,bend:8,tilt:2},12,true)
  return rows
}

function path(angle){
  for(const x of [-38.15,38.15])for(const y of [-62,62])
    assert(distance(around.sleeve,[x,y,-10])<.0001,'Leg reaction off the screen lip')
  const rows=[]
  const start=load(0)
  for(let y=-95;y<start.p.y;y++){
    const p={...start.p,y}
    p.z=Math.max(1.15,Math.min(5.6,1.15+(-y-58)*.44),above(p)+.12)
    rows.push({phase:'reach',p})
  }
  if(angle===105)rows.unshift(...recover(rows[0].p))
  for(let a=0;a<=95;a++)rows.push({phase:'hook',...load(a)})
  const p=grip(rows,angle)
  const end=rows.at(-1)
  // Pull the rigid assembly and hand up together. Replace it on its
  // support before relaxing the side fingers. No invisible table.
  for(let mm=5;mm<=110;mm+=5)rows.push({...end,phase:'raise',mm})
  for(let mm=105;mm>=0;mm-=5)rows.push({...end,phase:'return',mm})
  for(const row of rows.filter(r=>['curl','brace','spread','edge'].includes(r.phase)&&r.p.a===angle)
      .reverse().slice(1))rows.push({...row,phase:'loosen'})
  // Back on its support, ease the grip before turning. A hard hold on
  // the edges blocks the motion. Compare with the very same right hand
  // and a contact higher up the finger, keeping all fingers off the rim.
  let exit=p
  if(angle===105){
    for(let d=1;d<=16;d++)rows.push({phase:'free',...top({...p,y:p.y-d})})
    exit=rows.at(-1).p
  }
  // With the dummy supported, keep the bow open to clear the finger.
  for(let dy=1;dy<=98;dy++)rows.push({phase:'out',p:{...exit,y:exit.y-dy,z:Math.max(exit.z,Math.min(5.6,exit.z+dy*.27))}})
  const trials=[-25,-15,0,15,25].map(h=>first(h,1.15)).concat(first(0,3.8))
  assert(trials.at(-1).drive<0)
  // Same angle, no penetration, but the driver was removed.
  const miss=load(25).p
  miss.y-=2
  const lost=inspectSurface(review.raised(25)).closest(surface(miss),3)
  assert(lost.gap>.05,'Failure control still in contact')
  return {rows,trials,lost:lost.gap}
}

return {entries,distance,digit,lane,recover,path,above,first,load}
}
export const {entries,distance,digit,lane,recover,path}=pickup(data,review)
