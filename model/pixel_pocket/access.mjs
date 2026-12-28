// Geometric screens on the same triangle surfaces as the interactive review.
// Run with node model/pixel_pocket/access.mjs. No magnetic or fabric model.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {unpack,unit,subtract} from '../../docs/objects/solids.mjs'
import {frame,lenses} from '../../docs/objects/pixel-lens.mjs'
import {map,locate,hinge,axis} from '../../docs/objects/pocket-use.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/pixel-pocket.json',import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file)))
const ring=inspectSurface(meshes.band)
// The pad cannot contact triangles fully below the back plane.
const fixed=['disk','shoe'].map(k=>{
  const {points,faces}=meshes[k]
  return inspectSurface({points,faces:faces.filter(f=>f.some(i=>points[i][2]>3.04))})
})
const rad=Math.PI/180
const round=n=>Number(n.toFixed(2))

// Follow a spherical pad towards the camera from the USB edge. Transform
// the pad into the ring's frame. Report the moment about the shaft per N
// of frictionless normal force at the first contact. The applied force
// points from the centre of the pad to the point on the moving ring.
function advance(angle,fold,x,r,rise=0){
  const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
  const u=Math.cos(fold*rad),v=Math.sin(fold*rad)
  const z=r+.04+3.04-hinge[2]-rise
  for(let y=-40;y<=32;){
    const q=-s*x+c*y-hinge[1]
    const a=[c*x+s*y,hinge[1]+u*q+v*z,hinge[2]-v*q+u*z]
    const g=ring.near({a,b:a,r},3)
    const pos=[c*x+s*y,-s*x+c*y,r+.04+3.04]
    const obstacles=fixed.map(part=>part.near({a:pos,b:pos,r},3))
    const gap=Math.min(g.gap,...obstacles.map(t=>t.gap))
    if(gap<.001){
      if(gap!==g.gap)return [y,'fixed']
      const [,dy,dz]=subtract(g.v,hinge)
      if(Math.hypot(dy,dz)<1.6)return [y,'axle']
      const [,ny,nz]=unit(subtract(g.v,g.u))
      return [y,round(dy*nz-dz*ny)]
    }
    y+=gap
  }
  return null
}

const entry=(...args)=>advance(...args)?.[1]

// Precompute the actual first encounter. Do not prescribe a lift.
// Positive lever opens the hoop in the frictionless normal model.
const table=[7,9].map(r=>[-12,0,12].map(x=>
  Array.from({length:37},(_,i)=>{
    const hit=advance(180+5*i,4.4,x,r,.296)
    assert(hit)
    return [Math.floor(hit[0]*1000)/1000,hit[1]]
  })))
const dest=new URL('../../docs/objects/pocket-entry.json',import.meta.url)
fs.writeFileSync(dest,JSON.stringify(table)+'\n')

for(const radius of [7,9]){
  console.log('Pad radius',radius,'· lever in mm, straight passes at 0–180° in 15° steps')
  for(const [fold,rise] of [[3,.50],[4.4,.296],[5.85,0],[12,0],[20,0],[32,0],[48,0]]){
    const row=Array.from({length:13},(_,i)=>entry(180+15*i,fold,0,radius,rise))
    console.log(fold,row.map(x=>x??'–').join(' '))
  }
  // Change the ring alone, holding the original exclusion surfaces.
  // Compare only first contact on the arc and the exposed side.
  console.log('Higher axis, head on and broadside',
    [180,270].map(a=>entry(a,3.6,0,radius,1.35)))
}
for(const angle of [180,225,270,300,360]){
  console.log('Minimum fold · azimuth',angle,'offsets −12 to +12 by 4',
    [-12,-8,-4,0,4,8,12].map(x=>entry(angle,5.85,x,7)??'–').join(' '))
}

// Centred gauges translated normally to the back. A point above zero
// inside a footprint proves interference. For each, even the smallest
// sampled first-contact height is a lower bound at that orientation.
const gauges=[
  ['56 mm centre',(x,y)=>x*x+y*y<=28**2],
  ['56 mm up 5',(x,y)=>x*x+(y-5)**2<=28**2],
  ['56 mm down 5',(x,y)=>x*x+(y+5)**2<=28**2],
  ['65 × 100',(x,y)=>Math.abs(x)<=32.5 && y>=-65 && y<=35],
  ['40 mm centre',(x,y)=>x*x+y*y<=20**2]
]
const stats=gauges.map(()=>[Infinity,-Infinity])
const image={wide:1,ultra:1}
let swept=0
for(const fold of [5.85,10,20,30,40,50,60,65,68,70,73,76,80,83]){
  const local=map(meshes.band,locate({angle:0,fold},'band'))
  for(let angle=0;angle<360;angle+=5){
    const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
    const pts=local.points.map(([x,y,z])=>{
      const dx=x*c-(y-axis[1])*s, dy=x*s+(y-axis[1])*c
      swept=Math.max(swept,Math.hypot(dx,dy))
      return [dx,dy+axis[1],z]
    })
    if(fold===5.85){
      const samples=[...pts]
      for(const name of ['disk','shoe'])
        samples.push(...map(meshes[name],locate({angle,fold},name)).points)
      for(let j=0;j<gauges.length;j++){
        const test=gauges[j][1]
        let top=0
        for(const [x,y,z] of samples)if(z>top&&test(x,y))top=z
        stats[j][0]=Math.min(stats[j][0],top)
        stats[j][1]=Math.max(stats[j][1],top)
      }
    }
    if(angle%15===0){
      const hoop={points:pts,faces:local.faces}
      for(const [name,lens] of Object.entries(lenses)){
        const top=frame(hoop,{...lens,z:-.90}).top
        if(top<image[name])console.log('First obstruction',name,angle,fold,top)
        image[name]=Math.min(image[name],top)
      }
    }
  }
}
console.log('Greatest radius from bearing axis',round(swept))
assert(swept<24.5)
for(let j=0;j<gauges.length;j++)console.log(gauges[j][0],'standoff mm',stats[j].map(round))
console.log('First obstruction by ring (1 means clear)',image)
for(const [name,lens] of Object.entries(lenses))
  console.log('Guard at',name,'(1 means clear)',frame(meshes.guard,{...lens,z:-.9}).top)
