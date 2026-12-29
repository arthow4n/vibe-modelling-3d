// First touch under a straight translation of the actual rendered mesh.
// Orthogonal projection preserves the site of a vertex / face or edge / edge
// contact. A gap is signed travel along the given direction in mm.
import {cross,dot,normal,unit,subtract} from '../../docs/objects/solids.mjs'

const area=(a,b,c)=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
const add=(a,b,t)=>[a[0]+b[0]*t,a[1]+b[1]*t,a[2]+b[2]*t]
const bounds=([a,b,c])=>[Math.min(a[0],b[0],c[0]),Math.min(a[1],b[1],c[1]),
  Math.max(a[0],b[0],c[0]),Math.max(a[1],b[1],c[1])]
const disjoint=([a,b,c,d],[x,y,u,v])=>a>u||c<x||b>v||d<y
const between=t=>t>=-1e-10&&t<=1+1e-10

function face(points,ids){
  const [a,b,c]=ids.map(i=>points[i])
  return {a,b,c,box:bounds([a,b,c]),det:area(a,b,c)}
}

export function approach(mesh,direction){
  const w=unit(direction),u=unit(cross(Math.abs(w[2])<.9?[0,0,1]:[0,1,0],w)),v=cross(w,u)
  const project=p=>[dot(p,u),dot(p,v),dot(p,w),p]
  const points=mesh.points.map(project)
  const rows=mesh.faces.map(ids=>face(points,ids)).filter(t=>t.det>1e-10)
  // Index incoming triangles, as many positions of the mechanism can
  // be tested with the same hand. A long surface can span many cells.
  const cells=new Map()
  function visit([a,b,c,d],fn){
    for(let i=Math.floor(a/4);i<=Math.floor(c/4);i++)
      for(let j=Math.floor(b/4);j<=Math.floor(d/4);j++)fn(2048*i+j)
  }
  for(const t of rows)visit(t.box,i=>{
    if(!cells.has(i))cells.set(i,[])
    cells.get(i).push(t)
  })
  let seq=0
  return function first(part,select=()=>true,minimum=-Infinity){
    let best={travel:Infinity}
    function take(t,p,n){
      if(t<minimum||t>=best.travel)return
      let force=unit(n)
      if(dot(force,w)<0)force=force.map(x=>-x)
      best={travel:t,point:p,force}
    }
    function vertex(p,{a,b,c,det},incoming){
      const f=area(b,c,p)/det
      if(!between(f))return
      const g=area(c,a,p)/det
      if(!between(g)||!between(f+g))return
      const t=(f*a[2]+g*b[2]+(1-f-g)*c[2]-p[2])*(incoming?1:-1)
      if(t<best.travel)take(t,incoming?add(p[3],w,t):p[3],normal(a[3],b[3],c[3]))
    }
    function edge(p,q,x,y){
      const l=area(p,q,x),r=area(p,q,y)
      if(l*r>0||Math.abs(l-r)<1e-11)return
      const a=area(x,y,p),b=area(x,y,q)
      if(a*b>0)return
      const k=l/(l-r),f=a/(a-b)
      const t=x[2]+k*(y[2]-x[2])-p[2]-f*(q[2]-p[2])
      if(t<best.travel){
        const e=subtract(y[3],x[3])
        take(t,add(x[3],e,k),cross(subtract(q[3],p[3]),e))
      }
    }
    const fixed=part.points.map(project)
    for(const ids of part.faces){
      if(!select(ids))continue
      const t=face(fixed,ids)
      if(t.det>=-1e-10)continue
      seq++
      visit(t.box,i=>{
        const set=cells.get(i)
        if(!set)return
        for(const h of set){
          if(h.stamp===seq)continue
          h.stamp=seq
          if(disjoint(h.box,t.box))continue
          vertex(h.a,t,true);vertex(h.b,t,true);vertex(h.c,t,true)
          vertex(t.a,h,false);vertex(t.b,h,false);vertex(t.c,h,false)
          for(const [p,q] of [[h.a,h.b],[h.b,h.c],[h.c,h.a]]){
            edge(p,q,t.a,t.b);edge(p,q,t.b,t.c);edge(p,q,t.c,t.a)
          }
        }
      })
    }
    return best
  }
}
