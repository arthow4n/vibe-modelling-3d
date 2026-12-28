// Solve the sliding pickup against the original rendered skin and CAD.
// A light normal preload follows the case and the upper envelope of the
// moving plate. This is a geometric contact path, with no force dynamics.
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
import {vertices,triangles} from '../../docs/objects/webxr-hand.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {flesh} from '../../docs/objects/palm.mjs'
import {align,axis,hinge,pivot,reach,turns} from '../../docs/objects/pocket-use.mjs'

const file=name=>new URL('../../docs/objects/'+name,import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file('pixel-pocket.json'))))
const rad=Math.PI/180
const stop=Math.asin(pivot[2]/(27.90-pivot[1]))/rad
const round=x=>+x.toFixed(7)

// Height of the upper toe relative to the underside of a ring leg.
// The CAD booleans in fit.py also check where the plate bottoms out.
function drive(fold,riseAtPin){
  const k=fold*rad,L=pivot[1]+2,h=2-pivot[2]
  const rise=(pivot[1]-hinge[1])*Math.sin(k)+(hinge[2]+riseAtPin-pivot[2])*Math.cos(k)
  return (Math.asin((rise+2-hinge[2])/Math.hypot(L,h))-Math.atan2(h,L))/rad-fold
}

export function drivenFold(press,riseAtPin=0){
  return press>drive(0,riseAtPin)?root(a=>press-drive(a,riseAtPin),0,36):0
}

// Index the tray top and underside of the arch in their own frames.
function grid(m,sign,front){
 const list=new Map()
 const at=([x,y,z])=>[x,y,sign*z]
 const pt=m.points.map(at)
 for(const f of m.faces){
   const a=f.map(i=>pt[i])
   if(!a.some(p=>p[1]>=front))continue
   const c=orient(...a)
   if(c*sign<=1e-10)continue
   const box=bounds(a)
   const tri={a,box,c}
   cells(box,k=>{ if(!list.has(k))list.set(k,[]);list.get(k).push(tri) })
 }
 return list
}
function cells([l,t,v,b],fn){
 for(let i=Math.floor(l/3);i<=Math.floor(v/3);i++)
  for(let j=Math.floor(t/3);j<=Math.floor(b/3);j++)fn(100*i+j)
}
function bounds([a,b,c]){return [Math.min(a[0],b[0],c[0]),Math.min(a[1],b[1],c[1]),Math.max(a[0],b[0],c[0]),Math.max(a[1],b[1],c[1])]}
function orient(p,q,r){return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])}
// The last three WebXR joints of the middle finger. No smoothing or
// resizing. The whole scan is tested separately, including the rest
// of this finger and the palm.
const mid=vertices.map(v=>{for(let k=3;k<v.length;k+=2)if(v[k]>=12&&v[k]<=14)return true;return false})
const patch=triangles.filter(f=>f.every(i=>mid[i]))
const indices=[...new Set(patch.flat())]
// For every overlapping pair of triangles the signed vertical gap is
// affine. Its minimum is at a vertex of the common footprint, either
// an original vertex or the crossing of two projected edges.
function project(points,list,sign){
 let best={z:-Infinity}
 function sample(z,x,y,i){if(z>best.z)best={z,x,y,i}}
 function vertex(p,[u,v,w],c,scale,i){
   let a=orient(v,w,p)/c,b=orient(w,u,p)/c
   if(a<0||b<0||a+b>1)return
   sample((p[2]-(a*u[2]+b*v[2]+(1-a-b)*w[2]))*scale,p[0],p[1],i)
 }
 for(const ids of patch){
   const a=ids.map(i=>points[i]),c=orient(...a)
   if(c*sign>=-1e-9)continue
   const bb=bounds(a)
   const checked=new Set()
   cells(bb,k=>{
    const row=list.get(k)
    if(!row)return
    for(const obj of row){
      if(checked.has(obj))continue
      const {box:b,a:t,c:det}=obj
      if(b[0]>bb[2]||b[1]>bb[3]||b[2]<bb[0]||b[3]<bb[1])continue
      checked.add(obj)
      for(let j=0;j<3;j++){
       vertex(t[j],a,c,1,ids[0])
       vertex(a[j],t,det,-1,ids[j])
       let p=a[j],q=a[(j+1)%3]
       for(let l=0;l<3;l++){
        let u=t[l],v=t[(l+1)%3]
        let U=orient(p,q,u),V=orient(p,q,v)
        if(U*V>0||Math.abs(U-V)<1e-9)continue
        let P=orient(u,v,p),Q=orient(u,v,q)
        if(P*Q>0||P===Q)continue
        let f=P/(P-Q),g=U/(U-V)
        sample(u[2]+g*(v[2]-u[2])-p[2]-f*(q[2]-p[2]),p[0]+f*(q[0]-p[0]),p[1]+f*(q[1]-p[1]),ids[j])
       }
      }
    }
   })
 }
 return best
}
const plate=grid(meshes.rocker,1,-10),hoop=grid(meshes.band,-1,16)
function query(pts,pl,angle){
 const [,p,z]=pl?pivot:hinge
 const c=Math.cos(angle*rad),s=(pl?1:-1)*Math.sin(angle*rad)
 const pos=[]
 for(const i of indices){
   const [x,y,h]=pts[i]
   pos[i]=[x,p+(y-p)*c-(h-z)*s, (pl?1:-1)*(z+(y-p)*s+(h-z)*c)]
 }
 return project(pos,pl?plate:hoop,pl?1:-1)
}

function root(f,low,high,n=20){
  for(let i=0;i<n;++i){
    const t=(low+high)/2
    if(f(t)>0) low=t
    else high=t
  }
  return high
}

function approach(y,turn,{offset=0,gap=0,pitch=0}={}){
  const skin=flesh(reach(y,0,1.55+offset,pitch))
  const pts=skin.points.map(p=>{
    const [x,v,z]=align(p,turn)
    return [-x,axis[1]-v,z+3.04]
  })
  const base=3.04-Math.min(...indices.map(i=>pts[i][2]))+gap
  const lift=z=>pts.map(([x,v,h])=>[x,v,h+z])
  const low=lift(base)
  const contact=b=>query(low,true,b).z
  return {base,lift,contact}
}

export function solve(y,turn,raised=false,options={}){
  const {base,lift,contact}=approach(y,turn,options)
  // Seek the first plate angle that accommodates the sliding finger.
  // At the mechanical stop, follow the top of the tilted plate.
  let press=contact(0)<=0?0:contact(stop)>=0?stop:root(contact,0,stop)
  function level(b){
    let z=base
    for(let i=0;i<6;i++){
      const dz=query(lift(z),true,b).z/Math.cos(b*rad)
      if(!Number.isFinite(dz))return -Infinity
      z+=dz
      if(Math.abs(dz)<1e-6)break
    }
    return z
  }
  // Beyond the nose, load moves onto the raised centre. Find the
  // lowest height supported by the two sides together during reset.
  if(y<20){
    press=y<14?0:root(b=>level(Math.max(0,b-.0001))-level(Math.min(stop,b+.0001)),0,stop,16)
    if(press<.0002)press=0
  }
  // A small positive numerical gap keeps independent triangle checks
  // meaningful. Curl only after the finger is already under the loop.
  const z=Math.max(base,level(press))+.0005+Math.max(0,15-y)*.34
  const pts=lift(z)
  const driven=drivenFold(press)
  let fold=Math.max(raised?28:0,driven)
  // Until the stop is reached, the plate alone must supply all lift.
  // If the hand runs into the rim on that stroke, reject the path in
  // hands.mjs. On the way past the fulcrum the plate can tip back.
  if((press>=stop-.0001||y<20)&&query(pts,false,fold).z>0){
    fold=root(a=>query(pts,false,a).z,fold,90)+.001
  }
  const pad=query(pts,true,press),band=query(pts,false,fold)
  const x=pair=>Math.abs(pair.z)<.004?round(pair.x):null
  return [round(y),round(z),round(press),round(fold),x(pad),x(band)]
}

// Uniform steps through the short input stroke, then follow the hand
// through the transfer and curl. No keyframes for either joint angle.
export function travel(turn){
  const edge=b=>root(y=>approach(y,turn).contact(b),26,38)
  const first=edge(0),last=edge(stop)
  return [62,54,46,41,38,first+1.5,
    ...Array.from({length:9},(_,i)=>first+(last-first)*i/8),
    ...Array.from({length:4},(_,i)=>last+(22.5-last)*(i+1)/4),
    21.5,20.25,19.5,18.7,18.1,17.4,16.8,16.2,15.4,14.5,13,11,9,6.5,4,1.5,-1,-3.5,-6]
}

if(import.meta.url===pathToFileURL(process.argv[1]).href){
  const paths=turns.map((turn,i)=>{
    const rows=travel(turn).map(y=>solve(y,turn,i>=2))
    console.log('Turn',turn,'raised',i>=2,'touch',rows[6],'stop',rows[14],
      'handover',rows.find(row=>row[5]!==null))
    return '[\n    '+rows.map(row=>JSON.stringify(row)).join(',\n    ')+'\n  ]'
  })
  fs.writeFileSync(file('pocket-motion.mjs'),
    '// Generated by model/pixel_pocket/motion.mjs. Millimetres and degrees.\n'+
    '// Travel coordinate, hand height, plate angle, ring angle, plate and ring contact X.\n'+
    'export const paths=[\n  '+paths.join(',\n  ')+'\n]\n')
}
