// Confirm that the mesh and pose equations actually embedded in the reader
// agree with the re-opened STEP checks. Run with Node from the repo root.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {crossings} from '../../../examples/fit/hand-clearance.mjs'
import {pose,steps} from './model.mjs'

const read=path=>readFileSync(new URL(path,import.meta.url),'utf8')
const page=read('../../../docs/reviews/squirrel-sprig.html')
const data=JSON.parse(page.match(/id="cad">([^<]+)<\/script>/)[1])
const evidence=JSON.parse(read('../notes/evidence.json'))
const tip=data.brush.points.reduce((best,p,i,points)=>p[2]>points[best][2]?i:best,0)
const axial=p=>p.reduce((x,k,i)=>x+data.axis[i]*(k-data.root[i]),0)
const near=(p,q)=>Math.hypot(...p.map((x,i)=>x-q[i]))<.0001
const view=(step,f)=>pose(data,step,f,'three',false).parts[1]
const absolute=part=>({...part.mesh,points:part.mesh.points.map(p=>p.map((x,i)=>x+part.shift[i]))})
let tests=0, stop=0
function check(mesh,offset) {
  // At zero offset the common planar end is a designed contact. Rounding
  // to 5 decimals alone can put a point on either side of that plane.
  const hits=crossings(mesh,data.body)
  for(const hit of hits)assert.ok(offset===0&&Math.abs(axial(hit.point))<.0001,JSON.stringify(hit))
  stop+=hits.length
  assert.equal(crossings(mesh).length,0)
  tests++
}
for(const [i,step] of steps.entries()){
  const next=steps[(i+1)%steps.length]
  const end=absolute(view(step,1))
  const start=absolute(view(next,0))
  assert.ok(end.points.every((p,i)=>near(p,start.points[i])))
  if(step.id==='tuck'||step.id==='open'){
    for(const row of evidence.states[step.id].poses){
      const blend=step.id==='tuck'?row.fraction:(1+row.fraction)/2
      const t=.5-Math.sin(Math.asin(1-2*blend)/3)
      const brush=absolute(view(step,t))
      assert.ok(near(brush.points[tip],row.swing),'tip at '+step.id+' '+row.fraction)
      check(brush,0)
    }
  }
  if(step.id==='refit'){
    for(const [i,row] of evidence.assembly.poses.entries()){
      const brush=view(step,i/18)
      assert.ok(near(brush.shift,row.offset))
      if(i<18)check(absolute(brush),36-2*i)
    }
  }
}
const wrong={...data.brush,points:data.brush.points.map(([x,y,z])=>[x,y+.55,z])}
const errors=crossings(wrong,data.body).filter(h=>axial(h.point)>1)
assert.ok(errors.length>0)
console.log(JSON.stringify({tests,stopPlaneHits:stop,wrongWayHits:errors.length}))
