// Sample only level top lands. Everything is measured from the real
// accessory centre, even when it is far from the spin axis.
import {joint,level} from './three-model.mjs'

export const gauges=[
  {name:'56 mm',y:0,r:28}, {name:'40 mm',y:0,r:20},
  {name:'65 × 100 mm',y:-15}, {name:'56 mm · up 5',y:5,r:28},
  {name:'56 mm · down 5',y:-5,r:28}, {name:'56 mm · right 5',x:5,y:0,r:28},
  {name:'56 mm · left 5',x:-5,y:0,r:28}, {name:'65 × 100 mm · centred',y:0}
]
export function inside({r,x=0,y},[u,v]){
  return r?(x-u)**2+(y-v)**2<=r*r:Math.abs(u-x)<=32.5&&Math.abs(v-y)<=50
}
const cross=([x,y],[a,b],[u,v])=>(a-x)*(v-y)-(b-y)*(u-x)

export function support(points,{x=0,y}){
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
  if(hull.length<3)return {hull,margin:-Infinity}
  const margin=Math.min(...hull.map(([u,v],i)=>{
    const a=hull.at(i-1)
    return cross(a,[u,v],[x,y])/Math.hypot(u-a[0],v-a[1])
  }))
  return {hull,margin}
}

// Sample CAD boundary vertices and a 0.5 mm grid on each support land.
// Ignore rounded edges and tangencies without a planar shoulder.
export function land(mesh,top){
  const samples=[]
  for(const f of mesh.faces){
    const tri=f.map(i=>mesh.points[i])
    if(tri.some(p=>Math.abs(p[2]-top)>.0001))continue
    const [a,b,c]=tri
    if(cross(a,b,c)<=0)continue
    samples.push(...tri)
    const [x,y]=[0,1].map(k=>tri.map(p=>p[k]))
    const right=Math.max(...x),high=Math.max(...y)
    for(let i=Math.ceil(2*Math.min(...x))/2;i<right;i+=.5){
      for(let j=Math.ceil(2*Math.min(...y))/2;j<high;j+=.5){
        const p=[i,j,top]
        if(cross(a,b,p)>=0&&cross(b,c,p)>=0&&cross(c,a,p)>=0)samples.push(p)
      }
    }
  }
  return samples
}

export function seats({type,fixed,local},z=level(type)){
  const rest=fixed.rest?land(fixed.rest,z):[]
  const carrier=land(local.hub,z)
  const moving=Object.entries(local).flatMap(([k,m])=>k==='hub'?[]:land(m,z))
  return angle=>{
    const transform=joint(type,{angle},'hub')
    const rigid=rest.concat(carrier.map(transform)),full=rigid.concat(moving.map(transform))
    return gauge=>{
      const under=p=>inside(gauge,p)
      return {fixed:support(rigid.filter(under),gauge),all:support(full.filter(under),gauge)}
    }
  }
}

// For a small disc on Bow the highest land can miss altogether. Find
// the first support on the slopes, even between triangle vertices.
export function crown({points,faces},gauge){
  const {x=0,y,r}=gauge
  let z=-Infinity
  function take(a,b,t){
    if(t>=0&&t<=1)z=Math.max(z,a[2]+t*(b[2]-a[2]))
  }
  for(const p of points)if(p[2]>z&&inside(gauge,p))z=p[2]
  for(const f of faces){
    const tri=f.map(i=>points[i])
    if(tri.every(p=>p[2]<=z))continue
    for(let i=0;i<3;i++){
      const a=tri[i],b=tri[(i+1)%3]
      const du=b[0]-a[0],dv=b[1]-a[1],u=a[0]-x,v=a[1]-y
      if(r){
        const len=du*du+dv*dv,h=du*u+dv*v
        const d=h*h-len*(u*u+v*v-r*r)
        if(len===0||d<0)continue
        for(const s of [-1,1])take(a,b,(-h+s*Math.sqrt(d))/len)
      }else{
        for(const s of [-1,1]){
          const t=(s*32.5-u)/du,w=(s*50-v)/dv
          if(Math.abs(v+dv*t)<=50)take(a,b,t)
          if(Math.abs(u+du*w)<=32.5)take(a,b,w)
        }
      }
    }
    const [a,b,c]=tri,area=cross(a,b,c)
    if(area<=1e-10)continue
    const peak=p=>{
      const w=cross(a,b,p)/area,v=cross(c,a,p)/area
      if(w>=0&&v>=0&&v+w<=1)z=Math.max(z,(1-v-w)*a[2]+v*b[2]+w*c[2])
    }
    if(!r){
      for(const s of [-1,1])for(const t of [-1,1])peak([x+s*32.5,y+t*50])
    }else{
      const dx=(b[2]-a[2])*(c[1]-a[1])-(c[2]-a[2])*(b[1]-a[1])
      const dy=(c[2]-a[2])*(b[0]-a[0])-(b[2]-a[2])*(c[0]-a[0])
      const n=Math.hypot(dx,dy)
      peak(n>0?[x+r*dx/n,y+r*dy/n]:[x,y])
    }
  }
  return z
}
export function standoff(kit,angle,gauge,fit){
  if(fit.all.hull.length)return level(kit.type)
  return Math.max(3.4,...Object.keys(kit.local).map(k=>crown(kit.item(k,{angle}).mesh,gauge)),
    crown(kit.fixed.guard,gauge))
}
