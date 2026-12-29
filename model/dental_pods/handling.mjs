// Run from the repository root with node model/dental_pods/handling.mjs.
// Check exactly the articulated poses the two dental reviews display.
// This checks sampled access. Forces, tissue compliance and arm reach are unknown.
import {readFileSync} from 'node:fs'
import {handling} from '../../docs/objects/dental-handling.mjs'
import {flesh,forearm,landmarks} from '../../docs/objects/palm.mjs'
import {inspectSurface,selfClear,crossings,encloses,between} from '../../examples/fit/hand-clearance.mjs'

const sequence=(length,step=1,start=0)=>Array.from({length},(_,i)=>start+step*i)
const enter=[-25,-18,-10,-6,-5,-4,-3,-2,-1]
const turn=[...enter,...sequence(6).flatMap(i=>[
  ...sequence(7,10,i*100),...i<5?[62,66,70,75,80,85,90,94,98].map(t=>t+i*100):[]
]),...sequence(10,10,570)]
const approach=sequence(20,1,-20)
const pickup=[-40,-31,-20,-12,-9,-7,...sequence(7,1,-6),...sequence(12,10,10),124]
const routes={
  pods:{tall:turn,short:turn,brush:pickup,paste:pickup},
  wrap:{
    band:[...enter,...sequence(34),...sequence(10,10,40),138],
    front:[...approach,0,1,2,4,6,9,15,26,38,51,63],
    tip:[...approach,...sequence(7)],
    paste:[...approach,...sequence(18),...sequence(12,5,22)],
    brush:[...approach,...sequence(6),...sequence(10,2,7),...sequence(7,4,29),...sequence(12,5,58)]
  }
}
// WebXR skin vertex indices at the proposed contacts. Keep all other
// digits, nails and complete forearms in the separate interference test.
const narrow=[['brush_case',33,334,401,173]],under=[['back',559,320]]
const pads={
  pods:{
    tall:[[['brush_lid',559,334]],narrow],short:[[['paste_lid',559,334]],narrow],
    brush:[[['handle',33,334]],narrow],paste:[[['paste',559,334]],narrow]
  },
  wrap:{
    band:[[['band',559,329,35,293]],[['face',559],['back',871,862]]],
    front:[[['face',559,329]],under],tip:[[['cap',334]],under],
    paste:[[['cap',35,327]],under],brush:[[['handle',33,332]],under]
  }
}

const index=new WeakMap(),postures=new Set()
function bounds(mesh) {
  const box=[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity]
  for(const p of mesh.points)for(let k=0;k<3;k++){
    box[k]=Math.min(box[k],p[k])
    box[k+3]=Math.max(box[k+3],p[k])
  }
  return box
}
function surface(mesh){
  if(!index.has(mesh))index.set(mesh,{box:bounds(mesh),...inspectSurface(mesh)})
  return index.get(mesh)
}

function check({hands,parts},probes,report) {
  const errors=[]
  const skin=hands.map(h=>forearm(h,225))
  if(between(...hands)<0||crossings(...skin).length)errors.push('hands meet')
  for(const [i,h] of hands.entries()){
    const m=flesh(h)
    // Posture shape is invariant under the rigid motion of a grip.
    const posture=h.side+JSON.stringify(h.shapes.map(s=>s.a||s.c).map(p=>p.map(x=>+x.toFixed(5))))
    if(!postures.has(posture)){
      if(Math.min(...selfClear(h))<0||crossings(m).length||
         landmarks(h).some(l=>!encloses(m,l.point)))errors.push('hand '+h.side)
      else postures.add(posture)
    }
    const box=bounds(skin[i])
    for(const {mesh,name} of parts){
      const target=surface(mesh)
      if(![0,1,2].some(j=>box[j+3]<target.box[j]||target.box[j+3]<box[j])){
        const hits=target.against(skin[i])
        if(hits.length)errors.push(h.side+' skin '+name+' '+hits.length)
      }
      if(h.shapes.some(s=>target.bound(s,1)<0))errors.push(h.side+' skeleton '+name)
    }
    if(probes)for(const [name,...ids] of probes[i]){
      const target=surface(parts.find(p=>p.name===name).mesh)
      const gap=ids.map(id=>{
        const a=m.points[id]
        return target.near({a,b:a,r:0},2).gap
      })
      if(report)console.log(h.side,name,gap.map(g=>g.toFixed(3)).join(' '),'mm')
      if(gap.some(g=>g>=1))errors.push(h.side+' far from '+name)
    }
  }
  return errors
}

let failed=0
for(const [name,steps] of Object.entries(routes)){
  if(process.argv[2]&&name!==process.argv[2])continue
  const path=new URL('../../docs/objects/dental-'+name+'.json',import.meta.url)
  const show=handling(name,JSON.parse(readFileSync(path)))
  for(const [step,times] of Object.entries(steps)){
    if(process.argv[3]&&step!==process.argv[3])continue
    let bad=0
    for(const t of times){
      const released=t<0||(['short','tall'].includes(step)&&t<560&&t%100>60)
      const issues=check(show(step,t),released?null:pads[name][step],t===0)
      if(issues.length){
        console.log('Check',name,step,t,issues.join(', '))
        bad++
      }
    }
    failed+=bad
    console.log(name,step,times.length-bad,'of',times.length,'sampled positions clear')
  }
}
if(failed)throw Error(failed+' positions need review')
