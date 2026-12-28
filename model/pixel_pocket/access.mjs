// Rigid accessory faces on the folded product, viewed from the back.
// A support polygon describes seating. It says nothing about attraction.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {unpack} from '../../docs/objects/solids.mjs'
import {frame,lenses} from '../../docs/objects/pixel-lens.mjs'
import {map,locate,axis} from '../../docs/objects/pocket-use.mjs'
const file=new URL('../../docs/objects/pixel-pocket.json',import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file)))
const round=x=>Number(x.toFixed(2))
const cross=([x,y],[a,b],[u,v])=>(a-x)*(v-y)-(b-y)*(u-x)

// Use only sampled points on the planar faces, inside each footprint.
// Positive signed distance means the load line lies inside their hull.
function support(points,centre){
  function half(list){
    const row=[]
    for(const p of list){
      while(row.length>1&&cross(row.at(-2),row.at(-1),p)<=0)row.pop()
      row.push(p)
    }
    return row.slice(0,-1)
  }
  points.sort((a,b)=>a[0]-b[0]||a[1]-b[1])
  const hull=[...half(points),...half(points.reverse())]
  if(hull.length<3)return -Infinity
  return Math.min(...hull.map(([x,y],i)=>{
    const a=hull.at(i-1)
    return cross(a,[x,y],centre)/Math.hypot(x-a[0],y-a[1])
  }))
}

const gauges=[
  ...[[0,0],[0,5],[0,-5],[5,0],[-5,0]].map(([u,v])=>[
    '56 at '+[u,v],[u,v],([x,y])=>(x-u)**2+(y-v)**2<=28**2]),
  ['40 at centre',[0,0],([x,y])=>x*x+y*y<=20**2],
  ['65 × 100',[0,-15],([x,y])=>Math.abs(x)<=32.5&&y>=-65&&y<=35]
]
const stats=gauges.map(()=>[Infinity,Infinity])
const onTop=([,,z])=>Math.abs(z-1.16)<.0001
const rear=['shell','guard'].flatMap(n=>meshes[n].points.filter(p=>p[2]>1.16))
for(let angle=0;angle<360;angle+=5){
  const [disk,band]=['disk','band'].map(n=>meshes[n].points.map(locate({angle},n)).filter(onTop))
  for(let i=0;i<gauges.length;i++){
    const [,centre,inside]=gauges[i]
    assert(!rear.some(inside))
    const fixed=disk.filter(inside)
    const all=fixed.concat(band.filter(inside))
    stats[i][0]=Math.min(stats[i][0],support(all,centre))
    stats[i][1]=Math.min(stats[i][1],support(fixed,centre))
  }
}
for(const [i,[name]] of gauges.entries()){
  console.log(name,'least hull margin · all, carrier only',stats[i].map(round))
  assert(stats[i][0]>0)
}

// How much of the central well stays open for a curled finger? A
// cylindrical gauge is free to drop from the exterior at every yaw.
const centre=[0,14.24]
for(const name of ['disk','band']){
  let r=Infinity
  const mesh=meshes[name]
  for(const f of mesh.faces)for(let k=0;k<3;k++){
    const [x,y]=mesh.points[f[k]],[a,b]=mesh.points[f[(k+1)%3]]
    const dx=a-x,dy=b-y
    const t=Math.max(0,Math.min(1,(-x*dx+(14.24-y)*dy)/(dx*dx+dy*dy||1)))
    r=Math.min(r,Math.hypot(x+t*dx,y+t*dy-14.24))
  }
  console.log(name,'open radius at',centre,round(r))
}

let swept=0
const worst={wide:1,ultra:1}
for(const fold of [0,5,10,20,30,40,50,60,70,75,80,85,90,95,100,105]){
  const local=map(meshes.band,locate({fold},'band'))
  for(const [x,y] of local.points)swept=Math.max(swept,Math.hypot(x,y-axis[1]))
  let hidden=0
  for(let angle=0;angle<360;angle+=10){
    const hoop=map(meshes.band,locate({angle,fold},'band'))
    for(const [name,lens] of Object.entries(lenses)){
      const top=frame(hoop,{...lens,z:-.90}).top
      if(name==='ultra'&&top<1)hidden++
      worst[name]=Math.min(worst[name],top)
    }
  }
  console.log(fold+'° · ring visible on ultrawide',hidden,'of 36')
}
console.log('Greatest radius from bearing axis',round(swept))
assert(swept<31.0)
console.log('First obstruction by ring (1 clear)',worst)
for(const [name,lens] of Object.entries(lenses))
  console.log('Guard at',name,'(1 clear)',frame(meshes.guard,{...lens,z:-.9}).top)
