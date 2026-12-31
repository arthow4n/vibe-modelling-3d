import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {reach} from '../docs/objects/myoarm.mjs'
import {add,mul} from '../docs/objects/myohand.mjs'
import {forearm} from '../docs/objects/palm.mjs'
import {pad,witness} from '../examples/fit/action.mjs'
import {fixture,leverage,probe,shortfall,support} from '../model/pixel_harbour/contact.mjs'

const read=name=>JSON.parse(readFileSync(new URL('../model/pixel_harbour/notes/'+name+'.json',import.meta.url)))
const starts=read('starts')
const {precisionLift:lift,supportedOpening:clip}=read('observations')

test('a measured change of support needs more than initial touch',()=>{
  const {samples:s,intervals,massG,samplingHz}=lift
  const loads=key=>intervals[key].slice(2,4)
  const weight=massG*.00981
  assert.equal((s.lift_off-s.first_digit_touch)/samplingHz,.4)
  assert.ok(s.both_digit_touch<s.both_start_load_phase&&s.both_start_load_phase<s.lift_off)
  assert.ok(s.lift_off<intervals.hold[0]&&intervals.hold[1]<s.replace&&s.replace<s.both_released)
  assert.ok(intervals.hold[4]>intervals.bothTouching[4]&&intervals.hold[4]>intervals.released[4])
  for(const key of ['before','bothTouching','loading','replaced','released'])
    assert.ok(shortfall(weight,loads(key),0)>0)
  const hold=loads('hold')
  assert.ok(shortfall(weight,hold,0)<0)
  for(const missing of [[],[hold[0]],[hold[1]],hold.map(n=>-n)])
    assert.ok(shortfall(weight,missing,0)>0)
  assert.ok(shortfall(weight,hold,1)>0) // imposed downward drag, not measured
  for(const bad of [0,-1,NaN])assert.throws(()=>shortfall(bad,hold,0),/Invalid load/)
  assert.throws(()=>shortfall(weight,[null],0),/Invalid load/)
})

test('the supported rim moves out and back in projection even with uncertain picks',()=>{
  const projected=new Map(clip.manualPixels.map(([frame,,hinge,rim])=>[frame,rim-hinge]))
  // Stress each x pick by 8 px independently. No 3D angle or force inferred.
  assert.ok(projected.get(116)-16>0&&projected.get(144)+16<0&&projected.get(176)-16>0)
  assert.ok(projected.get(132)-16>projected.get(136)+16)
})

test('a free one-point hold needs both direction and moment balance',()=>{
  const up=[0,0,1],p=[0,0,20],o=[0,0,0]
  assert.equal(support(p,up,o,0).possible,true)
  assert.equal(support(p,[0,0,-1],o,1).possible,false)
  assert.equal(support(p,[1,0,0],o,1).sidePerN,1)
  const shifted=support([5,0,20],up,o,1)
  assert.equal(shifted.offset,5)
  assert.equal(shifted.possible,false)
  assert.throws(()=>support(null,up,o,1),/Missing contact/)
  assert.throws(()=>support(p,up,o,-1),/friction/)
})

test('an upward push under a real mesh point opens, a push from above closes',()=>{
  const {input}=starts['rest0-0']
  const {radius:r,tube}=input.control
  const f=fixture(input,0)
  const out=f.swivel,top=add(f.base,mul([0,0,1],2*r))
  for(const sign of [1,-1]){
    const p=add(top,mul(out,-sign*tube)),n=mul(out,sign)
    assert.ok(f.target.near({a:p,b:p,r:0},1).gap<1e-8)
    const result=leverage(f,p,n,n)
    assert.ok(Math.abs(result.arm-sign*2*r)<1e-8)
  }
})

test('the original gap, the limiting contact and a reversed curl differ',()=>{
  const {input}=starts['rest24-0']
  const i=input.fold.indexOf(10),f=fixture(input,10)
  const {path,data,before}=probe(input,i,.75,f)
  assert.equal(data.first,'skin')
  const rule={gap:2e-6,palmar:0,alignment:0,region:()=>true}
  assert.throws(()=>pad('initial',before,rule),/missing contact/)
  const [outside,inside]=path.slice(-2).map(q=>{
    const hand=reach('r',q,[0,0,0]),skin=forearm(hand,'elbow')
    return {hit:witness(hand,skin,'middle',f.target,4),crossings:f.target.against(skin).length}
  })
  assert.equal(outside.crossings,0)
  assert.ok(inside.crossings>0)
  const hit=pad('bracket',outside.hit,rule)
  const c=data.contact
  assert.ok(c.arm<0&&c.slide.every(x=>x<0)&&c.upper.every(x=>x<0))
  assert.ok(c.smooth.upper<0&&!c.hold.possible&&c.hold.sidePerN>0)
  assert.throws(()=>leverage(f,hit.v,c.normal,mul(c.velocity,-1)),/No compressive/)
  assert.throws(()=>leverage(f,hit.v,c.normal,[0,0,0]),/No compressive/)
  assert.throws(()=>leverage(f,null,c.normal,c.velocity),/Missing contact/)
})

test('rigid stops at the loop or plate never earn pad work',()=>{
  for(const [id,kind] of [['rest0-0','rigid'],['rest0-90','base']]){
    const {input}=starts[id]
    const {data}=probe(input,0,.75,fixture(input,0))
    assert.equal(data.first,kind)
    assert.ok(data.skinGap>0)
    assert.equal(data.contact,undefined)
  }
})

test('every clear start has a bracket, never a successful turn or hold',()=>{
  const results=read('contact')
  const original=Object.entries(starts).flatMap(([id,record])=>
    record.observations.filter(row=>!row.problem).map(row=>[id,row.sample,row.measurements.loop]))
  assert.deepEqual(results.starts.map(s=>[s.id,s.i,s.original]),original)
  assert.equal(original.length,13)
  assert.equal(results.starts.filter(s=>s.angle>0).length,10)
  assert.deepEqual(results.ratios,[.56,.75,.97])
  assert.deepEqual(results.coefficients,[0,.4,.9])
  for(const s of results.starts){
    assert.equal(s.angle,starts[s.id].input.fold[s.i])
    assert.deepEqual(s.trials.map(t=>t.ratio),results.ratios)
    for(const trial of s.trials){
      const [a,b]=trial.pip
      assert.ok(0<a&&a<b&&b-a<1.01e-6)
      assert.equal(trial.first,s.trials[1].first)
      if(trial.first!=='skin'){
        assert.ok(trial.skinGap>0)
        assert.equal(trial.contact,undefined)
        continue
      }
      assert.ok(s.angle>0&&trial.skinGap<2e-6&&trial.rigidGap>0)
      const c=trial.contact
      assert.ok(c.palmar>0&&c.alignment>0&&c.advance>0)
      assert.ok(c.slide.every(x=>x<0)&&c.upper.every(x=>x<0)&&c.smooth.upper<0)
      assert.ok(c.hold.sidePerN>0&&c.hold.offset>0&&!c.hold.possible)
      if(trial.ratio===.75)assert.ok(c.intrusion>0)
    }
  }
  assert.deepEqual(['skin','rigid','base'].map(name=>
    results.starts.filter(s=>s.trials[1].first===name).length),[7,4,2])
  assert.equal(results.controls['newctl/dense'].clear,77)
  assert.equal(results.controls['newctl/shift'].samples,20)
  assert.equal(results.controls['newctl/shift'].clear,0)
  const paths=Object.values(results.controls).filter(s=>s.between).flatMap(s=>[s,s.between])
  assert.equal(paths.reduce((n,a)=>n+a.samples,0),63)
  assert.equal(paths.reduce((n,a)=>n+a.clear,0),24)
  for(const row of paths)assert.equal(row.clear,row.clearWithGap)
})
