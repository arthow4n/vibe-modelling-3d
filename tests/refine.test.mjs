import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {reach} from '../docs/objects/myoarm.mjs'
import {forearm} from '../docs/objects/palm.mjs'
import {position,product} from '../docs/objects/sunglasses-use.mjs'
import {support} from '../docs/objects/sunglasses-grips.mjs'
import {refine} from '../examples/fit/refine.mjs'
import {inspectPose} from '../examples/fit/scene.mjs'
import {partsFor,review,rules} from '../model/sunglasses_slide/action.mjs'

// Independent inputs from the previously passing 0208aaf. Only store
// right arm angles, every eighth of a tick in two short trouble spots.
// The geometry and left hand are unchanged.
const rows=JSON.parse(readFileSync(new URL('old-closure.json',import.meta.url)))
const old=new Map(rows.map(([at,...q])=>[at,q]))

function pose(kind,m,step,at,q){
  const left=support(kind)
  const {parts}=product(m,kind,step,at)
  const right=q?reach('r',q,left.arm.centre):position(kind,step,at).right
  if(q)parts.at(-1).mesh=forearm(right,'elbow')
  return {at,parts,hands:{Support:left,'Right hand':right}}
}

function check({at,parts,hands}){
  return inspectPose('test at '+at,parts,hands,.26)
}

test('a nail and visible skin can cross between valid public poses',()=>{
  const m=partsFor('wrap'),spec=rules('wrap','close',m)
  function frame(at){
    assert(old.has(at))
    return pose('wrap',m,'close',at,old.get(at))
  }
  for(const [start,miss,why] of [[25,25.5,/visor.*5distph_coll_2_r/],[29,29.25,/loop skin crosses/]]){
    const a=frame(start),b=frame(start+1)
    check(a)
    check(b)
    const sweep=refine({...spec,frame},review.step),seen=[]
    sweep.between(a,b,sample=>seen.push(sample))
    const failure=seen.find(s=>s.at===miss)
    assert(failure)
    assert.throws(()=>check(failure),why)
    for(const sample of seen)check(pose('wrap',m,'close',sample.at))
    assert(sweep.report().maxSurfaceStep<=review.step.surface)
    assert.throws(()=>sweep.between(a,a,check),/adjacent public/)
  }
})

test('the same direct transfer works in open space but can cross a cover or another finger',()=>{
  for(const kind of ['wrap','slide']){
    const m=partsFor(kind)
    for(const [step,from,to] of [['take','open','take'],['return','return','close']]){
      const a=position(kind,from,100).right.arm.q,b=position(kind,to,0).right.arm.q
      const {start,end}=rules(kind,step,m)
      const at=step==='take'?start/2:(end+100)/2
      const simple=pose(kind,m,step,at,a.map((x,i)=>(x+b[i])/2))
      if(kind==='wrap')assert.throws(()=>check(simple),/against/)
      else if(step==='return')assert.throws(()=>check(simple),/finger pair|self-intersection/)
      else check(simple)
      check(pose(kind,m,step,at))
    }
  }
})

test('slow acquisition gets extra samples on both sides even without much travel',()=>{
  const frame=at=>({at,hands:{hand:{arm:{q:[0]}}},parts:[
    {name:'lever',mesh:{points:[[at,0,0]]}}]})
  const begin=f=>refine({label:'check',acquire:2,release:5,frame:f},review.step)
  const seen=[],sweep=begin(frame)
  for(let i=0;i<4;i++)sweep.between(frame(i),frame(i+1),s=>seen.push(s.at))
  assert.deepEqual(seen,[.5,1.25,1.5,1.75,2.25,2.5,2.75,3.5])
  assert.throws(()=>begin(()=>frame(1)).between(frame(0),frame(1),()=>{}),/wrong intermediate/)
})
