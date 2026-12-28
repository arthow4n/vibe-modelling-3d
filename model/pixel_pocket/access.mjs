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
const stats=gauges.map(()=>[Infinity,Infinity,Infinity])
// A broad uninterrupted face can cover a small gauge without any
// boundary vertices inside it. Add interior points on that same plane.
function surface(mesh){
  const onTop=([,,z])=>Math.abs(z-4.40)<.0001
  const samples=mesh.points.filter(onTop)
  for(const face of mesh.faces){
    const tri=face.map(i=>mesh.points[i])
    if(!tri.every(onTop))continue
    const [a,b,c]=tri
    if(cross(a,b,c)<=0)continue
    const [x,y]=[0,1].map(k=>tri.map(p=>p[k]))
    const right=Math.max(...x),top=Math.max(...y)
    for(let i=Math.ceil(Math.min(...x));i<right;i++){
      for(let j=Math.ceil(Math.min(...y));j<top;j++){
        const p=[i,j,4.4]
        if(cross(a,b,p)>=0&&cross(b,c,p)>=0&&cross(c,a,p)>=0)samples.push(p)
      }
    }
  }
  return samples
}
const faces=['disk','band','rocker'].map(n=>surface(meshes[n]))
const rear=['shell','guard'].flatMap(n=>meshes[n].points.filter(p=>p[2]>1.36))
for(let angle=0;angle<360;angle+=5){
  const [disk,band,rocker]=faces.map(points=>points.map(locate({angle},'disk')))
  for(let i=0;i<gauges.length;i++){
    const [,centre,inside]=gauges[i]
    assert(!rear.some(inside))
    const fixed=disk.filter(inside)
    const all=fixed.concat(band.filter(inside),rocker.filter(inside))
    stats[i][0]=Math.min(stats[i][0],support(all,centre))
    // The closed band can bear against the seated support. Check if a
    // centred accessory could rest without pressing the moving nose.
    stats[i][1]=Math.min(stats[i][1],support(fixed.concat(band.filter(inside)),centre))
    stats[i][2]=Math.min(stats[i][2],support(fixed,centre))
  }
}
for(const [i,[name]] of gauges.entries()){
  console.log(name,'least hull margin · all, without nose, carrier only',stats[i].map(round))
  assert(stats[i][0]>0)
  if(i===0)assert(stats[i][1]>0)
}

// Pickup forces and transfer to the arch are checked against the
// rendered skin in motion.mjs and hands.mjs.

// The buried flange can reach the three drag pads. Above the flange
// only the circular neck clearance is available, at every rotation.
const shoulder=meshes.disk.points.filter(p=>p[2]>1.401)
const outer=Math.max(...shoulder.map(([x,y])=>Math.hypot(x,y)))
console.log("Radius above flange",round(outer))
assert(outer<31.01)
for(const press of [0,3,6,7.09165]){
  const edge=map(meshes.rocker,locate({press},'rocker')).points
  const r=Math.max(...edge.map(([x,y])=>Math.hypot(x,y-axis[1])))
  console.log('Press, radius',press,round(r))
  assert(r<31.24)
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
