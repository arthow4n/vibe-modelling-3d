import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {roll} from '../docs/objects/pixel-roll.mjs'
import {gauges} from '../docs/objects/pixel-bridge.mjs'

const read=file=>JSON.parse(readFileSync(file))
const data=read('docs/objects/pixel-roll.json')
const old=read('docs/objects/pixel-arc.json')
const review=roll(data,old)
const spec=read('model/pixel_bridge/notes/verification_sources.json').gauges
const near=(x,y,t=.002)=>assert(Math.abs(x-y)<t,x+' versus '+y)
const mesh=(scene,id)=>scene.parts.find(p=>p.key===id).mesh
const maximum=obj=>Math.max(...obj.points.map(p=>p[2]))
const faceArea=({points,faces},z)=>faces.reduce((area,f)=>{
  const [a,b,c]=f.map(k=>points[k])
  if([a,b,c].some(p=>Math.abs(p[2]-z)>.0001))return area
  return area+Math.abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]))/2
},0)

test('180 complete contact faces on the published assembly',()=>{
  assert.equal(data.model,createHash('sha256').update(readFileSync('model/pixel_roll/roll.py')).digest('hex'))
  const targets=[...spec.rectangles_mm,...spec.disc_diameters_mm.map(d=>[d,0])]
  let count=0
  for(const [size,length] of targets){
    assert.deepEqual(gauges[size],[size,length])
    for(const base of length?spec.rectangle_centres_y_mm:[0])
    for(const x of spec.xy_offsets_mm)for(const y of spec.xy_offsets_mm)
    for(const skew of length?spec.bank_yaw_deg:[0]){
      const scene=review.pose({page:'bank',x,y,base,size,skew,at:0})
      const {support:s}=scene,tool=mesh(scene,'gauge')
      assert.equal(s.load,length?spec.bank_load_radius_mm:spec.disc_load_radius_mm)
      assert(s.points.length>=3&&s.hull.length>=3&&s.reserve>=spec.residual_margin_mm)
      assert.equal(s.y,base+y)
      assert.equal(s.x,x)
      assert.equal(s.skew,skew)
      near(maximum(tool),16.6)
      const area=length?size*length:Math.PI*size**2/4
      // The discs are triangulated. A notch, scaled tool or a relief fails.
      near(faceArea(tool,7.6)/area,1,length?.00001:.002)
      for(const [i,j] of s.points){
        const t=skew*Math.PI/180,u=i-x,v=j-s.y
        if(length){
          assert(Math.abs(u*Math.cos(t)+v*Math.sin(t))<=size/2-.4999)
          assert(Math.abs(v*Math.cos(t)-u*Math.sin(t))<=length/2-.4999)
        }else assert(Math.hypot(u,v)<=size/2-.4999)
      }
      count++
    }
  }
  assert.equal(count,180)
})

test('fixed rails support every folded turn including the old miss',()=>{
  const base=review.pose({page:'bank'})
  const start=mesh(base,'ring').points[0]
  for(const at of [...Array.from({length:72},(_,k)=>k*5),6,151,360]){
    const scene=review.pose({page:'bank',at})
    assert.equal(scene.fold,0)
    near(maximum(mesh(scene,'plate')),7.6)
    for(const p of scene.parts)if(!['gauge','plate'].includes(p.key))assert(maximum(p.mesh)<6.51)
    assert.deepEqual(scene.support.hull,base.support.hull)
    const a=at*Math.PI/180,[x,y,z]=start
    const [u,v,w]=mesh(scene,'ring').points[0]
    near(u,x*Math.cos(a)-(y-data.bearing)*Math.sin(a))
    near(v,data.bearing+x*Math.sin(a)+(y-data.bearing)*Math.cos(a))
    near(w,z)
  }
  const old=review.pose({page:'failure',at:0})
  assert.equal(old.support.margin,-25.5)
  near(faceArea(mesh(old,'gauge'),7.5),6500)
  const tip=review.pose({page:'failure',at:100})
  near(tip.tip*180/Math.PI,1.917684,.00001)
  near(100*Math.sin(tip.tip),3.34637)
})

test('both players use the same complete ring and mating sections',()=>{
  const flat=review.pose({page:'close',at:0}),up=review.pose({page:'lift',at:90})
  assert.deepEqual(mesh(up,'ring'),mesh(review.pose({page:'turn'}),'ring'))
  assert.deepEqual(mesh(flat,'ring'),mesh(review.pose({page:'seat',at:24}),'ring'))
  assert(maximum(mesh(up,'ring'))>29)
  for(const [key,required] of [['bar',['ring','shield']],['hinge',['rotor','ring','shield']],['flange',['rotor','plate','shield']]]){
    const cuts=review.section(flat,key)
    for(const part of required)assert(cuts.find(p=>p.key===part).d.length>30,part)
  }
})

test('the drive bar turns with the bow and the whole case translates past the backing',()=>{
  const folding=review.pose({page:'lift',at:120.282})
  const forward=mesh(folding,'ring').points
  const withdrawn=review.pose({page:'carry',at:180})
  const closed=review.pose({page:'close',at:0})
  assert.equal(withdrawn.fold,120.282)
  for(const [i,[x,y,z]] of mesh(withdrawn,'ring').points.entries()){
    const [a,b,c]=forward[i]
    near(x,-a)
    near(y,180-b)
    near(z,c)
  }
  assert.deepEqual(mesh(withdrawn,'leg'),mesh(review.pose({page:'carry',at:0}),'leg'))
  const bar=scene=>review.section(scene,'bar').find(p=>p.key==='ring').d
  assert.notEqual(bar(folding),bar(closed))
  assert.equal(maximum(mesh(withdrawn,'leg')),-10)
  const p=mesh(closed,'ring').points
  const t=120.282*Math.PI/180,[,a,b]=data.pivot
  for(const [i,[x,y,z]] of p.entries()){
    near(forward[i][0],x)
    near(forward[i][1],a+(y-a)*Math.cos(t)-(z-b)*Math.sin(t))
    near(forward[i][2],b+(y-a)*Math.sin(t)+(z-b)*Math.cos(t))
  }
})

test('both hand surfaces and every native target match the study',async()=>{
  const {targets}=await import('../model/pixel_roll/trial.mjs')
  const {renderHand}=await import('../model/pixel_roll/frames.mjs')
  const trace=read('model/pixel_roll/notes/targets.json')
  assert.deepEqual(trace,targets())
  assert.equal(trace.main.length,544)
  for(const branch of [-15,15]){
    assert.equal(trace[branch].length,71)
    assert.deepEqual(trace[branch][70],trace.main[70])
  }
  for(const at of [0,70,100,211,247,283,359,543]){
    const row=trace.main[at]
    const scene=renderHand(review,trace,data.bearing,{at,page:'hand'})
    const moving=mesh(scene,'ring')
    const point=review.raised(row.a).points[10]
    assert.deepEqual(moving.points[10],[-point[0],row.mm-point[1],point[2]])
    assert.equal(scene.parts.at(-1).name,'Hand surface')
    const rigid=renderHand(review,trace,data.bearing,{at,page:'hand',rigid:true})
    assert(rigid.parts.some(o=>o.name==='distph3_coll_r'))
    assert.deepEqual(mesh(rigid,'ring'),moving)
  }
})
