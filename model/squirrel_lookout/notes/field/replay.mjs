// Follow material on the actual interactive mesh. Compare the guide,
// manual poses and the STEP transform (millimetres, X rearward, Z up).
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {loadModel} from '../../../../docs/objects/use-model.mjs'
import {guides} from '../../../../docs/objects/use-guides.mjs'
import {sequence} from '../../../../docs/objects/use-sequence.mjs'

const read=id=>JSON.parse(readFileSync(new URL('../../../../docs/objects/'+id+'.json',import.meta.url)))
const source=await loadModel('lookout',read)
const {arc,release,draw,pivot,incline}=source.data
const guide=sequence(guides(source)[0])
const radians=a=>a*Math.PI/180
const rest=source.pose({page:'lift',at:0})
const raised=source.pose({page:'lift',at:arc}).parts[1].mesh.points
const near=(x,z)=>raised.reduce((best,[u,,w],i)=>{
  const d=Math.hypot(u-x,w-z)
  return d<best.d?{d,i}:best
},{d:Infinity}).i
const selected=[near(12.4,-1.6),near(15.6,20.1),near(9.4,33.3),near(-33.4,57.3)]
const diff=(a,b)=>a.map((v,i)=>v-b[i])
const world=(part,i)=>part.mesh.points[i].map((v,j)=>v+part.shift[j])
const fixed=rest.parts[0].mesh
const move=({page,at})=>{
  const progress=page==='remove'?at:page==='refit'?2-at:0
  return {angle:page==='lift'?at:Math.min(progress,1)*release,mm:draw*Math.max(progress-1,0)}
}
function check(frame) {
  const {angle,mm}=move(frame.state)
  const {parts}=source.pose(frame.state)
  assert.equal(parts[0].mesh,fixed)
  const brush=parts[1]
  assert.equal(brush.mesh.points.length,raised.length)
  const a=radians(angle-arc),s=Math.sin(a),c=Math.cos(a),line=radians(incline)
  for(const [i,[x,y,z]] of raised.entries()){
    const expected=[pivot[0]+c*x+s*z+mm*Math.cos(line),pivot[1]+y,pivot[2]-s*x+c*z+mm*Math.sin(line)]
    const gap=Math.hypot(...diff(expected,world(brush,i)))
    assert.ok(gap<1e-8)
  }
  return brush
}
assert.equal(source.pose({page:'off'}).parts.length,1)
assert.ok(source.tailSlice&&source.bodySlice)
const expected=[[0,0],[8,0],[28,0],[0,0],[release,0],[release,25],[release,0],[0,0]]
const anchors=[0]
for(const step of guide.steps)for(const [,duration] of step.cues)anchors.push(anchors.at(-1)+duration)
for(const [i,t] of anchors.entries()){
  const frame=guide.sample(t),{angle,mm}=move(frame.state)
  assert.deepEqual([angle,mm],expected[i])
  const part=check(frame)
  const deltas=selected.map(id=>diff(world(part,id),world(rest.parts[1],id)))
  const round=d=>d.map(x=>+x.toFixed(2))
  console.log(+t.toFixed(2),'s',angle,'deg',mm,'mm out',deltas.map(round))
}
for(const id of selected)console.log('vertex',id,'relative to axis when raised',raised[id])
const rate=15
for(let n=0;n<=Math.round(guide.duration*rate);n++)check(guide.sample(n/rate))
console.log('Frames checked',Math.round(guide.duration*rate)+1)
