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
if(process.argv.includes('--r2')){
  if(process.argv.includes('--write'))throw Error('Keep the original hand paths. Use --verify for R2.')
  Object.assign(meshes,withSteel(meshes,read('glide-r2.json')))
}
export const selected=process.argv.slice(2).filter(s=>s!=='--r2')
export const designs=Object.fromEntries(types.map(type=>[type,product(type,meshes,original)]))
