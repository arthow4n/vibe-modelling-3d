// After entry, can the SAME hand bring the phone back towards USB?
// Continue a straight reach to first touch on the back, then close the
// neighbours. The force problem at each stop is separate (withdraw.py).
import assert from 'node:assert/strict'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {check} from './audit.mjs'
import {vertices} from '../../docs/objects/webxr-hand.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {designs} from './objects.mjs'
import {above,target,surface,work} from './contact.mjs'
import {approach} from './sweep.mjs'

const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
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

// Solve height under the part already above the finger. A projection
// through the bottom of the hinge would catch the finger on the wrong
// side. The entire solid, including both legs, is checked in audit.mjs.
function top(type,p){
  const {mesh}=designs[type].item(target(type),p)
  const lift=approach(surface({...p,z:0}),[0,0,1])
  // Select in part coordinates. The heel itself rises past the
  // old world-height cutoff at deep flexion in the search bracket.
  const hoop=designs[type].local.ring
  const hit=lift(mesh,ids=>type==='span'||ids.some(i=>hoop.points[i][1]<-20))
  assert(hit.point&&hit.point[2]>15,'Lost the upper contact')
  const state={...p,z:hit.travel-.0005}
  return {state,hit,...work(type,state,hit)}
}

function seat(type,start){
  const gap=p=>{
    const {state}=top(type,p)
    return state.z-above(type,state).z
  }
  // With the arch held at the end of the curl, advance the last few
  // millimetres. On a hoop, continue 8 mm and flex until the pad lands.
  if(type==='span'){
    const slide=t=>({...start,y:start.y+3*t})
    const t=boundary(v=>gap(slide(v))<=.00025)
    return v=>slide(v*t)
  }
  const bend=(t,c)=>({...start,y:start.y+8*t,fold:start.fold+10*t,
    thumb:mix([.2,-.25,-.2,0],[.30,-.375,-.2,0],t),curl:start.curl+c*t})
  const c=boundary(v=>gap(bend(1,v))<=.00025)
  return t=>bend(t,c)
}

const digits={thumb:0,index:1,middle:2,ring:3,little:4}
function lip(entries){
  const shell=entries.find(e=>e.key==='shell').index
  for(const x of [-38.15,38.15])for(const y of [-62,62]){
    const a=[x,y,-10]
    assert(shell.near({a,b:a,r:0},.1).gap<.0001,'Leg force off the screen lip')
  }
}
function skinOf(p,key){
  const id=digits[key]
  const ids=vertices.map(v=>v.slice(3).some((j,i)=>i%2===0&&Math.floor(j/5)===id&&j%5>=1))
  const faces=surface(p).faces.filter(f=>f.every(i=>ids[i]))
  return state=>({points:surface(state).points,faces})
}

// Close each digit at its real joints. The approach direction below
// measures a residual gap only. It doesn't displace any displayed digit.
function pad(entries,p,key){
  const skin=skinOf(p,key)(p)
  const dir=key==='thumb'?[1,0,0]:key==='little'?[-1,0,0]:[0,0,-1]
  const probe=approach(skin,dir)
  const contacts=entries.map(({key,mesh})=>({key,...probe(mesh,undefined,0)}))
  const c=contacts.sort((a,b)=>a.travel-b.travel)[0]
  assert(c.travel<.001,key+' misses by '+c.travel)
  assert(['shell','hub','shield'].includes(c.key))
  return {finger:key,...c}
}

function stop(entries,p,key,at){
  const skin=skinOf(p,key)
  const t=boundary(step=>{
    const part=skin({...p,[key]:at(step)})
    return entries.some(e=>e.index.against(part).length)
  })
  const allowance=['thumb','little'].includes(key) ? .000009 : .000007
  return at(t-allowance)
}

export function pull(type,rows,density){
  const span=type==='span',start=rows.at(-1).state
  const through=rows.length-1
  const touch=seat(type,start)
  const entries=designs[type].model(touch(1),{glass:false})
    .map(({key,mesh})=>({key,mesh,index:inspectSurface(mesh)}))
  lip(entries)
  const pads=[]
  function phase(n,motion,keys=[]){
    for(let i=1;i<=n*density;i++){
      const row=top(type,motion(i/(n*density)))
      if(span)assert(row.near>0&&Math.abs(row.far)<.06,'Arch needs more drag')
      if(i===n*density)pads.push(...keys)
      if(pads.length)row.state.pads=pads.map(k=>pad(entries,row.state,k))
      rows.push(row)
    }
    return rows.at(-1).state
  }
  const p=phase(10,touch,['middle'])
  const index=stop(entries,p,'index',t=>.58*t)
  const ring=stop(entries,p,'ring',t=>.58*t)
  const q=phase(8,t=>({...p,index:index*t,ring:ring*t}),['index','ring'])
  // Give the thumb and little finger room around the casing before
  // opposing them. Only the hand already holding the grip participates.
  // R3 has screw lands at the corners. Bring the thumb onto the side
  // just above the land before opposing it. Other fingers stay as recorded.
  const thumb=[.30,designs[type].thumbAbduction??-.20,-.26,-.32],little=[.13,-.246,.05,.05]
  const neutral=[0,-.145-.112*(q.spread||0),.03,.015]
  const r=phase(7,t=>({...q,thumb:mix(q.thumb,thumb,t),little:mix(neutral,little,t)}))
  const a=stop(entries,r,'thumb',t=>mix(thumb,[.18,-.21,-.51,-.48],t))
  const b=stop(entries,r,'little',t=>mix(little,[.175,-.12,.06,.04],t))
  phase(4,t=>({...r,thumb:mix(thumb,a,t),little:mix(little,b,t)}),['thumb','little'])
  // A half turn interchanges the two pairs of links. Check the same
  // follow-through on that assembly too, including the side contacts.
  if(span){
    for(const {state,hit} of rows.slice(through)){
      const p={...state,angle:180,camera:state.usb,usb:state.camera,second:false}
      check(type,p,reaching(p),'reversed Span pull',{hit,name:'roller'})
      for(const {key,point} of state.pads||[]){
        const mesh=designs.span.item(key,p).mesh
        const dist=inspectSurface(mesh).near({a:point,b:point,r:0},.1)
        assert(dist.gap<.001,'Missing reversed pad contact on '+key)
      }
    }
  }
  return rows
}
