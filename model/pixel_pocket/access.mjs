// Rigid accessory faces on the folded product, viewed from the back.
// A support polygon describes seating. It says nothing about attraction.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {unpack,unit,subtract} from '../../docs/objects/solids.mjs'
import {frame,lenses} from '../../docs/objects/pixel-lens.mjs'
import {map,locate,axis,hinge} from '../../docs/objects/pocket-use.mjs'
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
// A broad uninterrupted face can cover a small gauge without any
// boundary vertices inside it. Add interior points on that same plane.
function surface(mesh){
  const onTop=([,,z])=>Math.abs(z-4.20)<.0001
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
        const p=[i,j,4.2]
        if(cross(a,b,p)>=0&&cross(b,c,p)>=0&&cross(c,a,p)>=0)samples.push(p)
      }
    }
  }
  return samples
}
const faces=['disk','band'].map(n=>surface(meshes[n]))
const rear=['shell','guard'].flatMap(n=>meshes[n].points.filter(p=>p[2]>1.16))
for(let angle=0;angle<360;angle+=5){
  const [disk,band]=faces.map(points=>points.map(locate({angle},'disk')))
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
    if(name==='disk'&&f.every(i=>mesh.points[i][2]<=.401))continue
    const [x,y]=mesh.points[f[k]],[a,b]=mesh.points[f[(k+1)%3]]
    const dx=a-x,dy=b-y
    const t=Math.max(0,Math.min(1,(-x*dx+(14.24-y)*dy)/(dx*dx+dy*dy||1)))
    r=Math.min(r,Math.hypot(x+t*dx,y+t*dy-14.24))
  }
  console.log(name,'open radius at',centre,round(r))
}

// Compare the largest finger recess with the smooth fixed face.
// The floor of the recess is two PETG layers over the shield.
const moving=inspectSurface(meshes.band)
const fixed=inspectSurface(meshes.disk)
function pad(r,y,z){
  const a=[0,y,z]
  const probe={a,b:a,r}
  const hit=moving.near(probe,5)
  return {hit,clearance:Math.min(hit.gap,fixed.near(probe,5).gap)}
}
function reach(r,y){
  let z=4.2+r
  for(let i=0;i<30&&z>r;i++){
    const gap=pad(r,y,z).clearance
    if(gap<.0001)break
    z-=gap
  }
  return 4.2+r-Math.max(r,z)
}
for(const r of [7,9]){
  const rear=reach(r,-17.5)
  const well=reach(r,centre[1])
  console.log(2*r+' mm pad · closed face, moving opening',round(rear),round(well))
  assert(rear<.01&&well>3.79)

  // Advance inside the well above the floor. At first contact the
  // friction cone has to reach a direction that opens the ring.
  let y=centre[1]
  for(let i=0;i<40;i++){
    const {hit,clearance}=pad(r,y,r+.58)
    if(clearance>.0001){y+=clearance;continue}
    assert(hit.gap===clearance)
    const [,u,v]=subtract(hit.v,hinge),normal=unit(subtract(hit.v,hit.u))
    const m=u*normal[2]-v*normal[1]
    const t=Math.sqrt(Math.max(0,u*u+v*v-m*m))
    console.log('Initial contact · advance, normal arm, minimum tangential ratio',
      round(y-centre[1]),round(m),round(Math.max(0,-m/t)))
    break
  }
}

// The buried flange can reach the three drag pads. Above the flange
// only the circular neck clearance is available, at every rotation.
const shoulder=meshes.disk.points.filter(p=>p[2]>1.401)
const outer=Math.max(...shoulder.map(([x,y])=>Math.hypot(x,y)))
console.log("Radius above flange",round(outer))
assert(outer<31.01)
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
