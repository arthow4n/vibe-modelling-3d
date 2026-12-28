// Mesh check of the force-driven shapes supplied by spring.py.
// The six-degree wall calculation and these displacements are separate.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/dental-cup.mjs'
import {crossings} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/dental-cup.json',import.meta.url)
const parts=unpack(JSON.parse(fs.readFileSync(file)))
const data=JSON.parse(fs.readFileSync(0,'utf8'))

function crop(m,p) {
  return {...m,faces:m.faces.filter(f=>f.some(i=>p(...m.points[i])))}
}
function move(m,offset) {
  return {...m,points:m.points.map(p=>p.map((v,i)=>v+offset[i]))}
}
const guard=crop(parts.fixed,(x,y,z)=>z>35&&x>=0&&y<-10)
const lid=crop(parts.lid,(x,y,z)=>z<125&&x>0&&y<-18)
const lifts=[.25,.5,.75,1,1.3,1.6,2,2.3,2.6,3,4,5,6,8,10,12,16,19,22,25]
const corners=[[0,0],[.22,.22],[-.22,.22],[.22,-.22],[-.22,-.22]]
for(const {h,ex,rows} of data) {
  // Exclude the root welded to the cup.
  const strokes=rows.map(points=>crop({...parts.leaf,points},(x,y,z)=>z>=37))
  if(strokes.some(m=>crossings(m,guard).some(c=>c.point[2]>37)))throw Error('Hits guard')
  if(!crossings(strokes[0],move(lid,[0,0,2])).length)throw Error('No rest engagement')
  function conflict(dx,dy,dz) {
    const jar=move(lid,[dx,dy,dz])
    if(strokes.some(m=>crossings(m,jar).length))return true
    const pressed=strokes.at(-1)
    return lifts.some(z=>crossings(pressed,move(jar,[0,0,z])).length)
  }
  for(const [x,y] of corners){
    if(conflict(x,y,0))throw Error('Inspect nominal stroke at '+[h,ex,x,y])
  }
  console.log('Clear at height and offset',h,ex,'sensitivity to simultaneous offsets',
    [[-.22,.22,.15],[.3,.5,.15]].map(p=>conflict(...p)))
}
