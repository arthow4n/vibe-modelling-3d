// Exercise the actual review triangles, including the independent controls.
// A seam on a quantised mesh can cross its mate at a hard stop. Check that
// every crossing lies on the corresponding CAD contact plane to 0.02 mm.
import assert from 'node:assert/strict'
import {readFileSync as file} from 'node:fs'
import {chain,flickReview} from '../../docs/objects/flick.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'

const source=flickReview(JSON.parse(file('docs/objects/flick.json')))
const {data}=source
const metrics={frames:0,tests:0,seamWitnesses:0,maxPlaneOffset:0,blocked:{}}
const forward=[60,66,71],back=[55,51,20]
const axes=chain(data,[0,0,0])
const resting=source.pose().parts.map(p=>p.mesh)
const indices=resting.map(inspectSurface)
const box=mesh=>{
  const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity]
  for(const p of mesh.points)for(let k=0;k<3;k++){
    lo[k]=Math.min(lo[k],p[k])
    hi[k]=Math.max(hi[k],p[k])
  }
  return {lo,hi}
}
const bounds=resting.map(box)
for(const [i,index] of indices.entries())assert.equal(index.against(resting[i]).length,0,'self '+i)

function positioned({mesh,shift}){
  if(!shift||shift.every(v=>v===0))return mesh
  return {points:mesh.points.map(p=>p.map((x,j)=>x+shift[j])),faces:mesh.faces}
}

function check(a,b,mesh,angle=0){
  metrics.tests++
  const {lo,hi}=box(mesh)
  if(lo.some((x,k)=>x>bounds[a].hi[k]||hi[k]<bounds[a].lo[k]))return
  const hits=indices[a].against(mesh)
  if(!hits.length)return
  assert.equal(b,a+1,'Non-neighbour crossing '+a+' / '+b)
  let delta
  if(a===0){
    assert.equal(angle,0,'Root crossing during release')
    delta=([,,z])=>Math.min(Math.abs(z-6.4),Math.abs(z-10))
  }else{
    const j=a-1,{x,z,a:u}=axes[j]
    assert.ok(Math.min(angle,data.travel[j]-angle)<.15,'Crossing away from a stop '+a+' '+angle)
    const ray=u+Math.PI/180*(angle<.15?forward[j]:-data.travel[j]-back[j])
    delta=([px,py,pz])=>Math.abs((px-x)*Math.sin(ray)-(pz-z)*Math.cos(ray))
  }
  for(const {point} of hits){
    metrics.seamWitnesses++
    const d=delta(point)
    metrics.maxPlaneOffset=Math.max(metrics.maxPlaneOffset,d)
    assert.ok(d<.02,'Off seam '+a+' '+b+' '+angle+' '+point+' by '+d)
  }
}

// Check every distinct adjacent bend in its upstream frame. Changing
// upstream angles is a rigid rotation of the entire pair.
const seen=[new Set(),new Set(),new Set()]
function adjacent(j,angle){
  if(seen[j].has(angle))return
  seen[j].add(angle)
  const bends=[0,0,0]
  bends[j]=angle
  check(j+1,j+2,source.pose({page:'bend',bends}).parts[j+2].mesh,angle)
}

function still(scene){
  metrics.frames++
  const {angles,parts}=scene
  angles.forEach((angle,j)=>adjacent(j,angle))
  for(let i=2;i<=4;i++)check(0,i,parts[i].mesh)
  check(1,3,parts[3].mesh)
  check(1,4,parts[4].mesh)
  // Rotate both parts back by the first turn around the first bearing.
  const [x,z]=data.first,u=angles[0]*Math.PI/180
  const c=Math.cos(u),s=Math.sin(u),{points,faces}=parts[4].mesh
  check(2,4,{points:points.map(([a,b,d])=>[x+(a-x)*c-(d-z)*s,b,z+(a-x)*s+(d-z)*c]),faces})
}

for(let i=0;i<=500;i++){
  still(source.pose({page:'flick',at:i/25}))
  if(i%100===0)console.error('Frame',i,metrics)
}
for(let j=0;j<3;j++)for(let i=0;i<=data.travel[j];i++)adjacent(j,i)
for(const a of [0,8,17,26,34])for(let b=0;b<=88;b+=11)for(let c=0;c<=132;c+=11){
  still(source.pose({page:'bend',bends:[a,b,c]}))
}
for(let i=0;i<=200;i++){
  const t=i/100
  const take=source.pose({page:'remove',at:t}),fit=source.pose({page:'refit',at:2-t})
  for(let j=1;j<=4;j++){
    const p=take.parts[j],q=fit.parts[j]
    assert.equal(p.mesh,q.mesh)
    assert.ok(p.shift.every((v,k)=>Math.abs(v-q.shift[k])<1e-8))
    check(0,j,positioned(p),t)
  }
}
function blocked(key,index,mesh){
  const n=indices[index].against(mesh).length
  assert.ok(n>0,'Missing negative control '+key)
  metrics.blocked[key]=n
}
blocked('pull before lifting',0,positioned({mesh:resting[1],shift:[2,0,0]}))
for(let j=0;j<3;j++){
  const {x,z}=axes[j],{points,faces}=resting[j+2]
  for(const a of [-1,data.travel[j]+1]){
    const c=Math.cos(a*Math.PI/180),s=Math.sin(a*Math.PI/180)
    blocked('bearing '+(j+1)+' at '+a,j+1,
      {points:points.map(([u,v,w])=>[x+(u-x)*c+(w-z)*s,v,z-(u-x)*s+(w-z)*c]),faces})
  }
}
metrics.bearingSamples=seen.map(set=>set.size)
console.log(JSON.stringify(metrics,null,2))
