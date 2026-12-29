import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {reach} from '../docs/objects/myoarm.mjs'
import {forearm} from '../docs/objects/palm.mjs'
import {position,product} from '../docs/objects/sunglasses-use.mjs'
import {support} from '../docs/objects/sunglasses-grips.mjs'
import {refine} from '../examples/fit/refine.mjs'
import {inspectPose} from '../examples/fit/scene.mjs'
import {inspectSurface} from '../examples/fit/hand-clearance.mjs'
import {witness,pad} from '../examples/fit/action.mjs'
import {reaction,world} from '../examples/fit/trace.mjs'
import {partsFor,review,rules} from '../model/sunglasses_slide/action.mjs'

// Independent inputs from the previously passing 0208aaf. Only store
// right arm angles, every eighth of a tick in two short trouble spots.
// Use identical case geometry and the current left hand in both trials.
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

test('a bracing hand can slide along the wall without losing either pad contact',()=>{
  const m=partsFor('slide'),at=69,step='open'
  const rule=rules('slide',step,m).support
  // During the free thumb reset only the left hand supports the case.
  // Refit its wrist 5 mm along +X with NativeArm.translate, preserving
  // the fingers, wrist orientation, torso and the rest of the scene.
  const first=pose('slide',m,step,at-1),held=pose('slide',m,step,at)
  const old=first.hands.Support
  const q=[1.52705972,.41219720,.30572678,1.09055390,-1.09112954,.33793676,.43167088]
  function shifted(time,fraction){
    const frame=pose('slide',m,step,time)
    const arm=old.arm.q.map((value,i)=>i<7?value+fraction*(q[i]-value):value)
    const left=reach('l',arm,old.arm.centre)
    frame.hands.Support=left
    const i=frame.parts.findIndex(p=>p.name==='Support')
    frame.parts[i]={...frame.parts[i],mesh:forearm(left,'elbow')}
    return ['later',check(frame),frame.hands,time]
  }
  const a=['first',check(first),first.hands,first.at],b=shifted(at+1,1)
  assert(Math.abs(b[2].Support.P[1][0]-old.P[1][0]-5)<.0001)
  const one=frame=>{
    const rest=reaction('brace',rule)
    rest.sample(...frame)
    return rest.finish().maxGap
  }
  // Either pose alone passes all the required support checks.
  assert(Math.abs(one(a)-one(b))<.0001)
  assert.throws(()=>reaction('brace',{...rule,travelError:undefined}),/allowed drift/)
  const trial=reaction('brace',rule)
  trial.sample(...a)
  trial.sample('held',check(held),held.hands,held.at)
  assert.equal(trial.finish().maxSlip,0)
  assert.throws(()=>trial.sample(...b),/thumb relative travel/)

  // Movement of about 0.0075 mm twice. Either step fits the 0.01 mm
  // allowance on its own. Both together leave the original purchase.
  const mid=shifted(at,.0015),end=shifted(at+1,.003)
  for(const [start,finish] of [[a,mid],[mid,end]]){
    const part=reaction('brace',rule)
    part.sample(...start)
    part.sample(...finish)
    assert(part.finish().maxSlip>.007)
  }
  const slow=reaction('brace',rule)
  slow.sample(...a)
  slow.sample(...mid)
  assert.throws(()=>slow.sample(...end),/thumb relative travel/)
})

test('more wrist travel left and the right pad contact can still fail on the slide',()=>{
  const m=partsFor('slide'),at=88,step='close'
  const active=pose('slide',m,step,at)
  const q=active.hands['Right hand'].arm.q
  // Refit after yawing the grip 2° about the rear edge, with the same
  // finger joints. The wrist has more room in this rejected alternative.
  const alternative=[1.83050588,.76335081,.55099529,1.30058331,1.03357906,-.1249369,.35378414]
  const trial=pose('slide',m,step,at,alternative.concat(q.slice(7)))
  assert(q[5]<alternative[5]&&alternative[5]<0)
  const rule=rules('slide',step,m).pads[0]
  for(const {parts,hands} of [trial,active]){
    const roof=inspectSurface(world(parts,'roof')),skin=world(parts,'Right hand')
    const hit=witness(hands['Right hand'],skin,'middle',roof,.2)
    assert.equal(roof.against(skin).length,0)
    pad('rear edge at the closed stop',hit,rule)
  }
  assert.throws(()=>check(trial),/roof distph3_coll_r bound -/)
  check(active)
})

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
