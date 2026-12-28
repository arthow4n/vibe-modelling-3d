// Initial separations in mm between the illustrated skins and the product.
// Restore a small local approach before treating any point as a contact.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {handParts} from '../../docs/objects/myohand.mjs'
import {reading,locate} from '../../docs/objects/pocket-use.mjs'
import {meshIndex} from '../../examples/fit/hand-clearance.mjs'
import {contacts,join} from '../../examples/fit/contact.mjs'

const file=new URL('../../docs/objects/pixel-pocket.json',import.meta.url)
const scene=unpack(JSON.parse(fs.readFileSync(file)))
const body=['shell','phone','guard','sheet']
const state=reading()
const parts={frame:body,carrier:['disk','shoe'],ring:['band']}
const region=([x,y,z])=>Math.abs(x)<60&&Math.abs(y)<98&&Math.abs(z)<60
const solids=Object.entries(parts).map(([key,names])=>{
  const pieces=names.map(n=>({points:scene[n].points.map(locate(state,n)),faces:scene[n].faces}))
  return [key,meshIndex(join(pieces))]
})

function sites(skin){
  const out={}
  for(const [name,index] of solids){
    const frame=name==='frame'
    out[name]=contacts(skin,index,{distance:2.61,resolution:name==='ring'?5:4,
      spacing:frame?3:name==='ring'?1.8:2,region})
  }
  return out
}
const caps=handParts(state.grip,{n:28})
console.log(JSON.stringify({angle:state.angle,skin:sites(forearm(state.grip,144)),
  primitives:sites(join(caps.map(p=>p.mesh)))}))
