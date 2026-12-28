// Can a folded frame stay still as the front of the lined lid sweeps over it?
// Extrude the lined rounded rectangle all the way to the seam. This ignores
// the 0.5 mm edge setback and gives no credit for the liner yielding.
import assert from 'node:assert/strict'
import {eyewear,pitch,rested,excursion} from '../../docs/objects/shades.mjs'

import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {swing} from '../../docs/objects/sunglasses-hands.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {join} from '../../examples/fit/contact.mjs'

const {min}=Math
const frame=rested()
const feet=frame.filter(({mesh})=>mesh.points.some(p=>p[2]<4.80001))
assert.deepEqual(feet.map(a=>a.name).sort(),['arm','rim','rim'])
console.log('Pitch in degrees',pitch(eyewear())*180/Math.PI)
for(const reverse of [false,true]) {
  const check=excursion(frame,reverse)
  console.log(reverse?'Lenses at back':'Lenses at front',check)
  assert(min(...Object.values(check))>1.7)
}
// A propped frame can be statically inside the liner but catch on closing.
// Compare with reversing that same frame, without changing its pitch.
const high=rested(12*Math.PI/180)
const catches=excursion(high,false), reversed=excursion(high,true)
console.log('Propped at +12 degrees',catches,'reversed',reversed)
assert(catches.wall>.9 && catches.swing < -1)
assert(reversed.swing>.9)

// Does the counterexample survive the actual liner setback and pivot play?
// Bring the folded frame into the moving lid's coordinate system at each
// displayed angle. Check both orientations, including the upper corners.
const file=new URL('../../docs/objects/sunglasses-shell.json',import.meta.url)
const {liner}=unpack(JSON.parse(fs.readFileSync(file)))
const roof=inspectSurface({faces:liner.faces,points:liner.points.map(([x,y,z])=>[-x,y,69-z])})
for(const [parts,k] of [[frame,1],[frame,-1],[high,1],[high,-1]]){
  const stops=[]
  const {points,faces}=join(parts.map(p=>p.mesh))
  for(let d=0;d<=35;d++){
    const inverse=swing(-d,0)
    const shifted=points.map(([x,y,z])=>inverse([k*x,k*y,z-.24*d/80]))
    if(roof.against({faces,points:shifted}).length)stops.push(d)
  }
  console.log('Reopened liner crossings',parts===frame?'rested':'propped',k,stops)
  assert.deepEqual(stops,parts===high&&k===1?Array.from({length:12},(_,i)=>i+4):[])
}
