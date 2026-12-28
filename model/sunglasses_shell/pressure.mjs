// Sample the actual review object, with the upper hand in lid coordinates.
// Keep disjoint areas even where the rendering has long skinny triangles.
import fs from 'node:fs'
import {open} from '../../docs/objects/sunglasses-hands.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {patches} from '../../examples/fit/contact.mjs'

const file=new URL('../../docs/objects/sunglasses-shell.json',import.meta.url)
const {base,lid}=unpack(JSON.parse(fs.readFileSync(file)))
const step=Number(process.argv[2])
const sample=(part,hand)=>patches(part,forearm(hand,215),{step,distance:1.55})
const data={base:sample(base,open(0).lower)}
for(const deg of process.argv.slice(3))data[deg]=sample(lid,open(Number(deg)).local)
console.log(JSON.stringify(data,(_,v)=>typeof v==='number'?+v.toFixed(7):v))
