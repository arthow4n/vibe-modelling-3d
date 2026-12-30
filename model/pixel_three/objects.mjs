// Shared inputs to the hand, clearance, section and accessory studies.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {product,types} from '../../docs/objects/three-model.mjs'

const read=file=>unpack(JSON.parse(fs.readFileSync(new URL('../../docs/objects/'+file,import.meta.url))))
export const original=read('pixel-pocket.json'), meshes=read('pixel-three.json')
// The R1 browser remains an archive. Re-run its exact hand positions on
// R2 by supplying both fixed solids as one rigid mesh at the swivel.
export function withSteel(models,revision){
  const {hub,keeper}=revision
  const fixed={points:hub.points.concat(keeper.points),
    faces:hub.faces.concat(keeper.faces.map(f=>f.map(i=>i+hub.points.length)))}
  return {...models,glide_hub:fixed,glide_ring:revision.ring,glide_axle:revision.axle}
}
const retained=process.argv.includes('--r3')
if(process.argv.includes('--r2')||retained){
  if(process.argv.includes('--write'))throw Error('Keep the original hand paths. Use --verify for revised Glide parts.')
  Object.assign(meshes,withSteel(meshes,read('glide-r2.json')))
}
export const selected=process.argv.slice(2).filter(s=>s!=='--r2'&&s!=='--r3')
export const designs=Object.fromEntries(types.map(type=>[type,product(type,meshes,original)]))

if(retained){
  // Use the entire R3 case, including the fastener heads, for the old
  // hand paths. The integral camera rim is already part of the shield.
  const {shield,rest,...caseParts}=read('glide-r3.json')
  const kit=designs.glide, {fixed}=kit
  const shell={points:[],faces:[]}
  for(const {points,faces} of Object.values(caseParts)){
    const offset=shell.points.length
    shell.faces.push(...faces.map(f=>f.map(i=>i+offset)))
    shell.points.push(...points)
  }
  Object.assign(fixed,{shell,shield,rest})
  kit.thumbAbduction=-.27
  delete fixed.guard
  kit.model=state=>['phone','shell','shield','rest',...Object.keys(kit.local)].map(k=>kit.item(k,state))
}
