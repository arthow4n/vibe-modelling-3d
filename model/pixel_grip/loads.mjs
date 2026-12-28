// Initial separations in mm between the illustrated skins and the product.
// Restore a small local approach before treating any point as a contact.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {drive,support,readScreen,take,raise,locate} from '../../docs/objects/pixel-use.mjs'
import {meshIndex} from '../../examples/fit/hand-clearance.mjs'
import {contacts,join} from '../../examples/fit/contact.mjs'

const file=new URL('../../docs/objects/pixel-grip.json',import.meta.url)
const scene=unpack(JSON.parse(fs.readFileSync(file)))
const body=['case','phone','guard','rim','veil']
function reach(state,names,resolution=4,spacing=4,distance=1.55){
  const obj=join(names.map(name=>({points:scene[name].points.map(locate(state,name)),faces:scene[name].faces})))
  const region=([x,y,z])=>Math.abs(x)<60&&Math.abs(y)<98&&Math.abs(z)<60
  return contacts(forearm(state.right||state.left,184),meshIndex(obj),{distance,resolution,spacing,region})
}
console.log(JSON.stringify({
  palm:reach({right:support()},body),
  offset:reach({right:support(true)},body),
  dial:reach(readScreen(),['dial'],7,1.4,4),
  fixed:reach(readScreen(),['hub'],7,1.4,4),
  case:reach(readScreen(),body),
  hoop:reach(readScreen(),['hoop'],5,1.4),
  rotor:reach(readScreen(),['carrier'],4,2),
  mirror:reach(readScreen(true),['dial'],7,1.4,4),
  turn:reach(drive(0),['dial'],7,1.2),
  reverse:reach(drive(0,true),['dial'],7,1.2),
  pickup:reach(raise(0),['hoop'],9,.75),
  take:reach(take(),['hoop'],8,1),
}))
