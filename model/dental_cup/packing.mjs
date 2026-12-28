// Sweep the full projection of the closed hood opening over the loaded kit.
// The contents and illustrated seat shapes are approximate, in millimetres.
import fs from 'node:fs'
import {contents, jaws, scenes, unpack} from '../../docs/objects/dental-cup.mjs'
import {crossings} from '../../examples/fit/hand-clearance.mjs'
const file=new URL('../../docs/objects/dental-cup.json',import.meta.url)
const show=scenes(unpack(JSON.parse(fs.readFileSync(file))))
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
function check(a,b,d,plane){
  const hits=crossings(world(a),world(b))
  if(hits.some(h=>plane===undefined||abs(h.point[2]-plane)>.01))
    throw Error([a.name,b.name,d,hits.length].join(' '))
}

for(const id of [1,2]){
  const travel=id===1?[0,2,15,40,65,84,86,86.6,87,87.6,88,92,102,125]:
    [1,6,9,10,11,11.4,11.7,11.95,12,12.25,12.7,13,16,19,25,40,56,70,88,115,125]
  for(const d of travel){
    const [base,boot,...p]=show('reach',id,d).parts.filter(p=>!['fibres','joint'].includes(p.name)&&!p.name.includes('hand'))
    for(const a of p){
      if(d!==0&&brush(a)!==(id===1))continue
      check(a,boot,d,a.name==='cap'&&d===0?37.6:undefined)
      check(a,base,d)
      for(const b of p)if(brush(b)!==brush(a))check(a,b,d)
    }
    if([0,10,87.6,12.25].includes(d))check(boot,base,d,1.6)
  }
  console.log(id===1?'brush':'tube',travel.length,'sampled positions clear apart from seating planes')
}
