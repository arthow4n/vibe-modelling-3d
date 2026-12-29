// Run by test_hinge_release.py with the real CAD poses and fresh MuJoCo data.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {follow,released} from '../examples/fit/action.mjs'
import {inspectSurface} from '../examples/fit/hand-clearance.mjs'
import {unit,cross,subtract} from '../docs/objects/solids.mjs'

const {frames,fall,weightless}=JSON.parse(fs.readFileSync(0,'utf-8'))
const mesh=points=>({points,faces:[[0,1,2]]})
const [a,b,c]=frames[0].object
const normal=unit(cross(subtract(b,a),subtract(c,a)))
assert(normal[2]>0)
// A small synthetic probe just under the lid near its left end. Pull it
// sideways clear. The mechanism contains no prescribed hand force.
const centre=a.map((x,j)=>.2*x+.1*b[j]+.7*c[j])
const probe=frames[0].object.map(p=>p.map((x,j)=>.06*x+.94*centre[j]-.01*normal[j]))
const states=frames.map(({at,object,support},i)=>{
  const skin=mesh(probe.map(([x,y,z])=>[x-(i?50:0),y,z]))
  const part=mesh(object),w=inspectSurface(part).closest(skin,.02)
  const hit=w&&{...w,owner:'probe',face:skin.faces[0]}
  return {at,skin,hit,object:part,support:mesh(support)}
})
assert(states[0].hit.gap<.02)
assert(states.slice(1).every(s=>s.hit===null))
assert.throws(()=>follow('still held',states[0],states[1],{travelError:.1}),/no common owner/)
const check=trace=>released('free hinge',states,trace,{positionError:1e-6})
assert(check(fall)<1e-6)
assert.throws(()=>check(weightless),/object diverged/)
assert.throws(()=>check(null),/complete release replay/)
const detached=structuredClone(fall)
detached[1].support[2][2]+=1
assert.throws(()=>check(detached),/support diverged/)
const late=structuredClone(fall)
late[1].at+=1
assert.throws(()=>check(late),/time mismatch/)
states[1].hit=states[0].hit
assert.throws(()=>check(fall),/explicit separation/)
