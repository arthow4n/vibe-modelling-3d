// Local negative controls at the instant of purchase. The production
// check exercises every pose and repeats the entire path in MyoSim.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {study} from '../../examples/fit/scene.mjs'
import {rules,review} from './action.mjs'

const read=file=>JSON.parse(readFileSync('docs/objects/lookout-'+file+'.json'))
const data=read('grip')
function tryIt({loose=0,skip=false,brace=false,slip=false}={}){
  const posture=read('hands')
  posture.fingers[0]+=loose
  const spec=rules(data,posture)
  const {acquire}=spec
  const tick=study(review.step).action({...spec,start:acquire,frame:null,acquire:acquire+Number(skip)})
  const sample=spec.frame(skip?acquire-3:acquire)
  sample.at=acquire
  if(brace)sample.parts[0].shift=[0,0,-1.7]
  tick(sample)
  const next=spec.frame(acquire+1)
  if(slip)next.parts[1].shift[0]-=.05
  tick(next)
}
tryIt()
assert.throws(()=>tryIt({loose:.03}),/thumb missing contact/)
assert.throws(()=>tryIt({loose:-.0125}),/Tail hand against Tail/)
assert.throws(()=>tryIt({skip:true}),/moved without an owner/)
assert.throws(()=>tryIt({brace:true}),/Shoulder hand/)
assert.throws(()=>tryIt({slip:true}),/relative travel/)
console.log('Broken grips rejected')
