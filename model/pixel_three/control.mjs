// Independent first-touch and leverage check of the previous broad plate.
// Reuses the original visible hand at its straight, pre-curl posture.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {unpack,subtract,dot} from '../../docs/objects/solids.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {paths} from '../../docs/objects/pocket-motion.mjs'
import {map,reach,locate,pivot,hinge} from '../../docs/objects/pocket-use.mjs'
import {approach} from './sweep.mjs'

const file=new URL('../../docs/objects/pixel-pocket.json',import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file)))
const states=new Map()
function station(angle){
  if(!states.has(angle)){
    const state={angle:180+angle}
    states.set(angle,['rocker','disk','band','pin','foot'].map(key=>{
      const place=locate(state,key)
      return [key,map(meshes[key],place),place]
    }))
  }
  return states.get(angle)
}

const round=x=>+x.toFixed(3)
const names={rocker:'P',disk:'D',band:'R',pin:'X',foot:'F'}
function leading(gap,offset){
  // The baseline leaves half a micron over the back to disambiguate sliding.
  const [start,height]=paths[0][0]
  const hand=forearm(reach(start,height+gap,1.55+offset),144)
  const first=approach(hand,[0,1,0])
  return angle=>{
    const candidates=station(angle).map(([name,mesh,place])=>({name,place,...first(mesh)}))
    const {name,place,travel,point,force}=candidates.sort((a,b)=>a.travel-b.travel)[0]
    if(!point||travel>start-20)return {name:'-',angle}
    const result={angle,name:names[name],y:round(start-travel),at:point.map(round),normal:force.map(round)}
    if(name!=='rocker')return result
    const origin=place(pivot),direction=subtract(place([0,1,0]),place([0,0,0]))
    const arm=force[2]*-dot(subtract(point,origin),direction)+(point[2]-origin[2])*dot(force,direction)
    const gain=arm/(pivot[1]+2)*(-2-hinge[1])/28.30
    return {...result,arm:round(arm),gain:round(gain),input:round(.2/gain)}
  }
}

const nominal=leading(0,0)
for(const angle of [0,22,-22,28,-28,90,180]){
  const hit=nominal(angle)
  if(angle===0||angle===22)assert(Math.abs(hit.y-paths[angle===0?0:1][6][0])<.01)
  console.log(hit)
}
const angles=Array.from({length:36},(_,i)=>10*i)
console.log('10° steps starting at USB · P lifting plate, D carrier, R ring, X pin, F foot, - miss')
for(const [gap,offset] of [[0,0],[.6,0],[1.2,0],[1.5,0],[0,-5],[0,5]]){
  const first=gap||offset?leading(gap,offset):nominal
  const hits=angles.map(first)
  console.log({gap,offset,first:hits.map(a=>a.name).join(''),positive:hits.filter(a=>a.arm>0).length})
}
