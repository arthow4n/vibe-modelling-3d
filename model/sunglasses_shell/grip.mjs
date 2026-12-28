// Pass only near points. Skin can't transmit tension across fresh air.
// Force calculations in grip.py assume a small gap can close locally.
import fs from 'node:fs'
import {open,take} from '../../docs/objects/sunglasses-hands.mjs'
import {hand} from '../../docs/objects/myohand.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {meshIndex} from '../../examples/fit/hand-clearance.mjs'
import {contacts,join} from '../../examples/fit/contact.mjs'
import {corner,short} from './grip-examples.mjs'

const file=new URL('../../docs/objects/sunglasses-shell.json',import.meta.url)
const {base,lid}=unpack(JSON.parse(fs.readFileSync(file)))
const body=meshIndex(base),roof=meshIndex(lid)
const make=({side,q,R,wrist})=>hand(side,q,R,wrist)
const shelf=([x,y,z])=>y< -43&&Math.abs(z-34.5)<8
function grip(h,test) {
  const under=([x,y,z])=>y< -33&&Math.abs(x)<65&&Math.abs(z-34.5)<16
  const samples=contacts(forearm(h,215),test,{
    resolution:a=>under(a)?8:3,
    spacing:p=>shelf(p)?2.4:5,
    region:([x,y,z])=>Math.abs(x)<95&&Math.abs(y)<59&&Math.abs(z-34.5)<44
  })
  return samples.map(([v,n,g])=>[v,n,g,Number(shelf(v))])
}
const guide={}
for(const deg of [0,1.3,4,9,16,21,27,34,39,43,48,52,56,59,62,64,66,72,80,87]){
  guide[deg]=grip(open(deg).local,roof)
}
const frames=join(rested().filter(a=>a.name!=='lens').map(a=>a.mesh))
const pickup=h=>contacts(forearm(h,215),frames,{
  resolution:7,spacing:.88,region:([x,y,z])=>Math.abs(x)<85&&z<75&&Math.abs(y)<45
})
console.log(JSON.stringify({
  lower:grip(open(0).lower,body),short:grip(make(short),body),
  end:grip(open(0,true).local,roof),guide,
  rim:pickup(take(0).upper),corner:pickup(make(corner))
}))
