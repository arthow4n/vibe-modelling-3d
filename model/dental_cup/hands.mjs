// Check the positions a reader sees in the review. All distances in mm.
// Skin triangles catch palm and fingertip conflicts missed by the primitives.
// The native sites and the full reference forearms are independent screens.
import fs from 'node:fs'
import {checkUse} from './action.mjs'
import {grasp,pickup,scenes,stroke,unpack} from '../../docs/objects/dental-cup.mjs'
import {flesh,forearm,landmarks} from '../../docs/objects/palm.mjs'
import {between,crossings,encloses,inspectSurface,selfClear} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/dental-cup.json',import.meta.url)
const build=scenes(unpack(JSON.parse(fs.readFileSync(file))))
const min=Math.min
const fmt=x=>+x.toFixed(3)
const indexes=new WeakMap()
function index(mesh) {
  if(!indexes.has(mesh))indexes.set(mesh,inspectSurface(mesh))
  return indexes.get(mesh)
}
function world({mesh,shift}) {
  if(!shift||shift.every(v=>v===0))return mesh
  return {faces:mesh.faces,points:mesh.points.map(p=>p.map((v,i)=>v+shift[i]))}
}

function check(task,frames) {
  const opening=task==='open',tube=task==='tube'
  const result={task,frames,skinCrossings:0,selfCrossings:0,outsideLandmarks:0,
    negativeBounds:[],selfGap:Infinity,otherHandGap:Infinity}
  const bad=[]
  for(const at of frames) {
    const {press,lift,approach}=stroke(at)
    const scene=opening?build('open',at):build('reach',tube?2:1,at)
    const {moving,held}=opening?{}:pickup(tube,at)
    const hands=opening?grasp(press,lift,approach):[moving,held].filter(Boolean)
    const skins=hands.map(h=>forearm(h,225))
    if(hands.length===2){
      result.otherHandGap=min(result.otherHandGap,between(...hands))
      result.skinCrossings+=crossings(...skins).length
    }
    const parts=scene.parts.filter(p=>!p.name.endsWith('hand')).map(p=>[p.name,world(p)])
    for(const [i,h] of hands.entries()) {
      // The lower hand is unchanged during pickups, but still faces the moving item.
      const surface=skins[i]
      const m=flesh(h)
      result.selfCrossings+=crossings(m).length
      result.outsideLandmarks+=landmarks(h).filter(l=>!encloses(m,l.point)).length
      result.selfGap=min(result.selfGap,...selfClear(h))
      for(const [part,mesh] of parts) {
        const c=index(mesh).against(surface)
        if(c.length){
          result.skinCrossings+=c.length
          bad.push([at,i,part,c.length,c[0].point.map(fmt)])
        }
        const shape=index(mesh).near
        const gap=min(...h.shapes.map(s=>shape(s,1).gap))
        if(gap<0)result.negativeBounds.push([at,i,part,fmt(gap)])
      }
      if(opening&&i===0&&at>=0&&at<=12){
        // Is there even a pad near the moving part? Probe just 0.1 mm
        // outwards. A gap on both meshes could otherwise pass every check.
        const leaf=parts.find(([name])=>name==='thumb release')[1]
        const hits=crossings(surface,world({mesh:leaf,shift:[0,-.1,0]}))
        if(!hits.length||hits.some(({point:[x,,z]})=>Math.abs(x-15.75)>8||Math.abs(z-69)>5))
          throw Error('Lost pad at '+at)
        result.padProbes=(result.padProbes??0)+1
      }
      if(!opening&&i===0&&at===0){
        const target=index(parts.find(([name])=>name===(tube?'paste':'handle'))[1]).near
        // Fixed WebXR vertex IDs at the two pads. A near miss is not a contact.
        result.padDistances=(tube?[559,334]:[33,334]).map(k=>{
          const a=m.points[k],d=target({a,b:a,r:0},10)
          return {id:k,point:a.map(fmt),gap:fmt(d.gap)}
        })
      }
      if(!opening) {
        const bottom=min(...surface.points.map(p=>p[2]))
        // Brush pickup on the counter. Hold the cup up for toothpaste.
        const key=tube?'relativeToCupBase':'counterGap'
        result[key]=min(result[key]??Infinity,fmt(bottom))
      }
    }
  }
  result.selfGap=fmt(result.selfGap)
  if(Number.isFinite(result.otherHandGap))result.otherHandGap=fmt(result.otherHandGap)
  else delete result.otherHandGap
  if(bad.length)result.examples=bad.slice(0,4)
  return result
}

const take=[-40,-32,-25,-21,-16,-13,-10,-7,-4,-1,0,1,6,20,45,75,105,125]
const cases=[
  ['open',[-20,-15,-12,-9,-7,-5,-3,-1,...Array.from({length:13},(_,i)=>i),13,14,16,19,24,30,36,39,45,60,78,94,100]],
  ['brush',take],['tube',take]
]
for(const [task,frames] of cases){
  const r=check(task,frames)
  console.log(JSON.stringify(r))
  if(r.skinCrossings||r.selfCrossings||r.outsideLandmarks||r.selfGap<0||r.otherHandGap<0||
    r.negativeBounds.length||r.counterGap<0||r.padDistances?.some(p=>p.gap>.5))process.exitCode=1
}

console.log(JSON.stringify(checkUse(build)))
