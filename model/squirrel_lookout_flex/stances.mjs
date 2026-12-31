// The movie worker loads the family by ID. Verify that every cue paints
// the same five meshes as the manual inspection of the selected body.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {loadFlex} from '../../docs/objects/lookout-flex.mjs'
import {loadModel} from '../../docs/objects/use-model.mjs'
import {sequence} from '../../docs/objects/use-sequence.mjs'

const read=id=>JSON.parse(readFileSync('docs/objects/'+id+'.json'))
const worker=await loadModel('lookout-flex',read)
for(const id of ['lookout-flex','flick-flex','bramble']){
  const manual=await loadFlex(id,read)
  const plan=sequence(manual.guide)
  const body=manual.pose().parts[0].mesh
  const expected=read(id==='lookout-flex'?'lookout':id).parts.body
  assert.deepEqual(body.faces.flat(),expected[1])
  const coords=expected[0].slice()
  if(id==='lookout-flex'){
    const [index,xyz]=manual.data.elbow
    coords.splice(index*3,3,...xyz)
  }
  assert.deepEqual(body.points.flat(),coords.map(x=>x/100))
  let t=0,count=0
  for(const step of plan.steps)for(const [,seconds] of step.cues){
    const {state}=plan.sample(t+seconds/2)
    t+=seconds
    count++
    assert.equal(state.stance,id)
    const painted=worker.pose(state).parts
    assert.equal(painted.length,5)
    assert.deepEqual(painted,manual.pose(state).parts)
  }
  console.log(id,count,'matching cues')
}
