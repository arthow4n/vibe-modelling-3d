// Sweep the full projection of the closed hood opening over the loaded kit.
// The contents and illustrated seat shapes are approximate, in millimetres.
import fs from 'node:fs'
import {contents, jaws, scenes, seat, unpack} from '../../docs/objects/dental-cup.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
const file=new URL('../../docs/objects/dental-cup.json',import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file)))
const show=scenes(meshes)
const {abs,cos,sin,hypot,min,max}=Math
const round=x=>+x.toFixed(3)

function above({points,faces},floor) {
  const clipped=points.filter(p=>p[2]>=floor)
  for(const f of faces)for(let i=0;i<3;i++){
    const [x,y,z]=points[f[i]],[u,v,w]=points[f[(i+1)%3]]
    if(z<floor&&w>floor){
      const t=(floor-z)/(w-z)
      clipped.push([x+t*(u-x),y+t*(v-y),floor])
    }
  }
  return clipped
}

function mouth(points) {
  // Wall distance to inner rounded rectangle. A separating axis for each
  // bounding box gives a lower bound for clearance from that catch.
  let wall=Infinity,catchGap=Infinity
  for(const [x,y] of points){
    const u=abs(x)-24,v=abs(y)-11
    wall=min(wall,17.72-hypot(max(u,0),max(v,0))-min(0,max(u,v)))
  }
  for(const [a,b] of jaws){
    let best=-Infinity
    for(let i=0;i<360;i+=2){
      const c=cos(i*Math.PI/180),s=sin(i*Math.PI/180)
      let support=Infinity
      for(const [x,y] of points)support=min(support,(x-a)*c+(y-b)*s)
      best=max(best,support-abs(c)*3.225-abs(s)*2.08)
    }
    catchGap=min(catchGap,best)
  }
  return {wall:round(wall),catchGap:round(catchGap)}
}

const brush=part=>!['cap','paste','seal'].includes(part.name)
for(const name of ['brush','tube']){
  const items=contents().filter(p=>brush(p)===(name==='brush'))
  const upper=items.flatMap(p=>above(p.mesh,89.2))
  const head=upper.filter(p=>p[2]>=255.35)
  const {wall,catchGap}=mouth(upper)
  const top=round(261.4-max(...upper.map(p=>p[2])))
  console.log(name,{wall,catchGap,top})
  // Slightly conservative 5 mm crown inset over the whole curved roof.
  if(min(wall,catchGap,top)<0||head.length&&mouth(head).wall<5)
    throw Error('Check hood path or end pad clearance')
}

function world({mesh:m,shift}){
  if(!shift||shift.every(x=>x===0))return m
  return {points:m.points.map(p=>p.map((v,i)=>v+shift[i])),faces:m.faces}
}
const surfaces=new WeakMap()
function check(a,b,d,plane){
  // Reuse the fixed shell on every frame. Build a fresh tree on the
  // smaller part when both the contents and the lining have moved.
  let fixed=world(b), moving=world(a)
  if(surfaces.has(moving)||!surfaces.has(fixed)&&fixed!==meshes.base&&
     fixed.faces.length>moving.faces.length)[fixed,moving]=[moving,fixed]
  if(!surfaces.has(fixed))surfaces.set(fixed,inspectSurface(fixed))
  const hits=surfaces.get(fixed).against(moving)
  if(hits.some(h=>plane===undefined||abs(h.point[2]-plane)>.01))
    throw Error([a.name,b.name,d,hits.length].join(' '))
}

for(const id of [1,2]){
  const travel=id===1?[0,2,15,40,65,84,86,86.6,87,87.6,88,92,102,125]:
    [...Array.from({length:41},(_,i)=>i/4),11,15,20,24,27.8,29,30.4,31,33.9,37,43.8,46,56,70,88,115,125]
  for(const d of travel){
    const [base,boot,...p]=show('reach',id,d).parts.filter(p=>!['fibres','joint'].includes(p.name)&&!p.name.includes('hand'))
    for(const a of p){
      if(d!==0&&brush(a)!==(id===1))continue
      check(a,boot,d,a.name==='cap'&&d===0?seat.z:undefined)
      check(a,base,d)
      for(const b of p)if(brush(b)!==brush(a))check(a,b,d)
    }
    if([0,1,6,10,87.6,27.8].includes(d))check(boot,base,d,1.6)
  }
  console.log(id===1?'brush':'tube',travel.length,'sampled positions clear apart from seating planes')
}

// Check the free-slip limit shown in both inverted views against the
// hidden rigid shells too. Work in the same inverted coordinates.
const invert=m=>({mesh:{faces:m.faces,points:m.points.map(([x,y,z])=>[x,-y,265-z])}})
for(const id of [2,3]){
  const [pad,boot,...items]=show('inside',id).parts
  for(const a of items){
    check(a,pad,id,265-seat.roof)
    check(a,boot,id)
    for(const b of items)if(!brush(a)&&brush(b))check(a,b,id)
  }
  for(const name of ['base','lid']){
    const shell={name,...invert(meshes[name])}
    for(const a of items)check(a,shell,id)
  }
  const cap=items.find(a=>a.name==='cap')
  const lowest=max(...cap.mesh.points.map(p=>p[2]))
  const highest=min(...boot.mesh.points.filter(p=>p[0]<2).map(p=>p[2]))
  const overlap=round(lowest-highest)
  if(id===2?overlap<6:overlap>=0)throw Error('Check inverted guidance')
  console.log(id===2?'Full':'Short','tube at roof, cap overlap mm',overlap)
}
