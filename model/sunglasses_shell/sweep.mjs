// Can a folded frame stay still as the front of the lined lid sweeps over it?
// Extrude the lined rounded rectangle all the way to the seam. This ignores
// the 0.5 mm edge setback and gives no credit for the liner yielding.
import assert from 'node:assert/strict'
import {eyewear,pitch,rested} from '../../docs/objects/shades.mjs'

const {min,max,abs,hypot}=Math
const hinge=45.8, seam=34.5
function side(x,y) {
  const u=abs(x)-72, v=abs(y)-32
  return 5.2-hypot(max(u,0),max(v,0))-min(0,max(u,v))
}

function excursion(parts,reverse,shift=0) {
  let front=Infinity,wall=Infinity,swing=Infinity,roof=Infinity
  for(const {mesh} of parts)for(const [x,a,z] of mesh.points) {
    const y=(reverse?-a:a)+shift
    // In lid coordinates y reaches its minimum when local z reaches
    // the seam. No later angle matters once the point is below the rim.
    const nearest=hinge-hypot(hinge-y,max(z-seam,0))
    front=min(front,37.2+nearest)
    wall=min(wall,side(x,y))
    swing=min(swing,side(x,nearest))
    roof=min(roof,64.2-z)
  }
  return {front,wall,swing,roof}
}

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
