import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {bridge,gauges} from '../docs/objects/pixel-bridge.mjs'

const read=file=>JSON.parse(readFileSync(file))
const data=read('docs/objects/pixel-bridge.json')
const old=read('docs/objects/pixel-arc.json')
const review=bridge(data,old)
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
  assert.equal(data.model,createHash('sha256').update(readFileSync('model/pixel_bridge/bridge.py')).digest('hex'))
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
  const flat=review.pose({page:'close',at:0}),up=review.pose({page:'lift',at:105})
  assert.deepEqual(mesh(up,'ring'),mesh(review.pose({page:'turn'}),'ring'))
  assert.deepEqual(mesh(flat,'ring'),mesh(review.pose({page:'seat',at:24}),'ring'))
  assert(maximum(mesh(up,'ring'))>29)
  for(const [key,required] of [['hinge',['rotor','ring','shield']],['flange',['rotor','plate','shield']]]){
    const cuts=review.section(flat,key)
    for(const part of required)assert(cuts.find(p=>p.key===part).d.length>30,part)
  }
})
