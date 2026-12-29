// Display poses in mm. Each shield moves as a rigid solid. The two bands
// turn through arcs of constant length. Spring spread is an imposed motion.
import {stock,unpack} from './solids.mjs'

const {PI,min,max,cos,sin,abs,sign}=Math
export const clamp=t=>max(0,min(1,t))
export const map=(m,move)=>({points:m.points.map(move),faces:m.faces})

// Add stations before bending a long, otherwise flat facet. Share cuts
// along an edge so neighbouring triangles stay together when the part moves.
function stations(mesh,levels){
  const points=mesh.points.slice()
  let faces=mesh.faces
  for (const z of levels) {
    const cuts=new Map(),next=[]
    function cut(i,j){
      const p=points[i],q=points[j]
      if(p[2]===z)return i
      if(q[2]===z)return j
      const k=min(i,j)*1000000+max(i,j)
      if(!cuts.has(k)){
        const t=(z-p[2])/(q[2]-p[2])
        cuts.set(k,points.push([p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1]),z])-1)
      }
      return cuts.get(k)
    }
    for (const face of faces){
      if(face.every(i=>points[i][2]<=z)||face.every(i=>points[i][2]>=z)){
        next.push(face)
        continue
      }
      for(const side of [-1,1]){
        const row=[]
        for(let i=0;i<3;i++){
          const a=face[i],b=face[(i+1)%3]
          if((points[a][2]-z)*side>=0)row.push(a)
          if((points[a][2]-z)*(points[b][2]-z)<0)row.push(cut(a,b))
        }
        next.push(row.slice(0,3))
        if(row.length===4)next.push([row[0],row[2],row[3]])
      }
    }
    faces=next
  }
  return {points,faces}
}

export function prepare(data) {
  const m=unpack(data)
  if(m.cap)m.cap=stations(m.cap,[33.05,35.8,39,42,45,48,51,54,56])
  if(m.face)m.face=stations(m.face,[13,15,17,19,21,24,27,30.5,31.5,33.2])
  return m
}

export const travel=89.4
// Max rise under a 4 mm tooth, before corner rounds.
export function spread(t){
  const lo=t-49,hi=t-45
  function rise(a,b,c,d,peak){
    return max(0, (peak-81)*min(1,(hi-a)/(b-a),(d-lo)/(d-c))-1.45)
  }
  return max(rise(-46.23,-43.49,-43.03,-38.63,83.75),
             rise(35.6,38.8,39.05,41.48,83.15))
}

export function slideAt(m,t,plain=false){
  const d=spread(t),shift=[0,t,0]
  const spring=([x,y,z])=>{
    const f=clamp((56-z)/(56-33.05))
    return [x+sign(x)*d*f*f*(3-f)/2,y,z]
  }
  const clay='#426c78',soft=plain?clay:'#dca669'
  return [{name:'well',mesh:m.well,color:clay},{name:'cup',mesh:m.cup,color:soft},
          {name:'roof',mesh:d?map(m.cap,spring):m.cap,color:clay,shift},
          {name:'pad',mesh:m.pad,color:soft,shift}]
}

const arc=4*PI
function quarter([y,z],angle,sweep,s=arc,t=0){
  const a=angle+sweep*s/arc
  if(!sweep)return [y-s*sin(angle)+t*cos(angle),z+s*cos(angle)+t*sin(angle)]
  return [y+(cos(a)-cos(angle))*arc/sweep+t*cos(a),
          z+(sin(a)-sin(angle))*arc/sweep+t*sin(a)]
}
function band(thickness){
  const block=stock()
  block.block(-77.5,77.5,-.8,thickness-.8,0,arc)
  block.band(2,0,arc,24)
  return block.finish()
}
const heel=band(1.6),curl=band(1.2)
function turn(start,[y,z],angle) {
  const c=cos(angle),s=sin(angle)
  return ([x,p,q])=>[x,y+(p-start[0])*c-(q-start[1])*s,
                      z+(p-start[0])*s+(q-start[1])*c]
}

// The rods of the loop have to pass the lateral ears as the flap peels.
export function widen(front) {
  return 1.02*min(clamp((90-front)/3.35),clamp((front-79.2)/2.3))
}
export function roll(rear,front) {
  const a=rear*PI/180, b=front*PI/180
  const p=[43,57.8],q=quarter(p,0,a)
  const r=[q[0]-70*sin(a),q[1]+70*cos(a)],s=quarter(r,a,b)
  const top=turn([35,65.8],q,a-PI/2)
  const flap=turn([-43,57.8],s,a+b-PI)
  const d=widen(front)
  function loop([x,y,z]){
    const f=min(clamp((z-13)/6),clamp((33.2-z)/2.7),clamp((17-abs(x))/6))
    return flap([x+sign(x)*d*f,y,z])
  }
  return {top,flap,loop,heel:([x,t,u])=>[x,...quarter(p,0,a,u,t)],
          curl:([x,t,u])=>[x,...quarter(r,a,b,u,t)]}
}
export function angles(t){
  const f=clamp(t/.4),r=clamp((t-.4)/.6)
  return [90*(1-r),90-64*f-26*r]
}
export function wrapAt(m,t,plain=false) {
  const pose=roll(...angles(t))
  const clay='#654e6b',soft=plain?clay:'#e8b26e'
  const part=(name,mesh,color,move)=>({name,mesh:move?map(mesh,move):mesh,color})
  return [part('cradle',m.cradle,clay),part('cup',m.cup,soft),
          part('anchor',m.anchor,soft),part('rear bend',heel,soft,pose.heel),
          part('pad',m.pad,soft,pose.top),part('roof',m.roof,clay,pose.top),
          part('front bend',curl,soft,pose.curl),part('loop',m.face,soft,pose.loop),
          part('visor',m.visor,clay,pose.flap)]
}
