import {hand,add,apply} from './myohand.mjs'
import {subtract,unit,dot} from './solids.mjs'
import {vertices,triangles} from './webxr-hand.mjs'

// Attach the continuous palm and finger surfaces to the same articulated
// skeleton as the MyoSim contact shapes. Keep both checks, since neither
// surface is a superset of the other.
const bodyIds=[1,7,8,9,9,12,13,14,15,15,16,17,18,19,19,20,21,22,23,23,24,25,26,27,27]
const neutralHand=hand('r',Array(23).fill(0))
const bind=vertices.map(([x,y,z,...pairs])=>{
  const weights=[]
  let total=0
  for (let k=0;k<pairs.length;k+=2) {
    const j=bodyIds[pairs[k]], p=subtract([x,y,z],neutralHand.P[j])
    weights.push({j,p,w:pairs[k+1]})
    total+=pairs[k+1]
  }
  for(const entry of weights) entry.w/=total
  return weights
})
const mirrorFaces=triangles.map(([a,b,c])=>[a,c,b])

// WebXR's mesh ends on the forearm side of the wrist. With an attached
// arm, that edge must stay on the radius as the hand flexes. Crossfade
// the binding over the carpal region in the neutral mesh, from 8 mm
// distal to 14 mm proximal. This is an illustrative skin envelope.
// Preserve the older, hand-only studies and all distal measurements.
const armBind=vertices.map(([x,y,z],i)=>{
  if(y<=-8)return bind[i]
  const t=Math.min(1,(y+8)/22),u=t*t*(3-2*t)
  const radius={j:0,p:subtract([x,y,z],neutralHand.P[0]),w:u}
  return u===1?[radius]:[radius,...bind[i].map(({j,p,w})=>({j,p,w:w*(1-u)}))]
})

// Describe an actual skin point to an inverse solver. Keep a separate term
// for each contributing bone, even when the point lies between vertices.
export function skinPoint(ids,weights,fullArm=false){
  if(!ids.length||ids.length!==weights.length||
     !ids.every(i=>Number.isInteger(i)&&bind[i])||
     !weights.every(w=>w>=-1e-6&&w<=1+1e-6)||
     Math.abs(weights.reduce((a,b)=>a+b,0)-1)>1e-6)throw Error('Skin point')
  const bindings=fullArm?armBind:bind
  return ids.flatMap((id,k)=>bindings[id].map(({j,p,w})=>({j,p:[...p],w:weights[k]*w})))
}

function flesh(h) {
  const points=(h.arm?armBind:bind).map(weights=>{
    const v=[0,0,0]
    for(const {j,w,p} of weights) {
      const t=apply(h.M[j],p)
      for(let k=0;k<3;k++) v[k]+=w*(h.P[j][k]+t[k])
    }
    return v
  })
  return {points,faces:h.side==='r'?triangles:mirrorFaces}
}

function patch(mesh,marked,color,name,accent='#dc3c13') {
  const hot=new Set(marked), rest=[], hits=[]
  mesh.faces.forEach((face,i)=>(hot.has(i)?hits:rest).push(face))
  const parts=[{name,mesh:{points:mesh.points,faces:rest},color}]
  if(hits.length) parts.push({name:name+' crossings',mesh:{points:mesh.points,faces:hits},color:accent})
  return parts
}

// MyoArm 0.2.3 muscle and tendon attachment and via sites in mm.
// See myohand.mjs and myosim-license.txt. Only sites in the hand are
// included. These are landmarks, without tendon routing around wraps.
const paths = {
  FDP5:[[5,-0.9,-10.3,-11.9],[20,-6.9,8.9,-6.2],[24,1,-13,-8.7],[25,-1,-13.7,-5.1],[25,-0.5,-29.1,-8],[26,-1,-9,-4],[26,-1,-16,-4],[27,-0.3,-13.9,-4.8]],
  FDP4:[[5,1.1,-11.8,-11.8],[16,-10.4,4.7,-8],[20,-0.6,-13.6,-6.3],[21,-1.2,-12,-8.8],[21,-3.4,-33.2,-1.9],[22,2.3,-7.1,-6],[22,-0.7,-19.7,-1.3],[23,0.2,-14,-2.2]],
  FDP3:[[5,3.4,-12.8,-11.4],[16,-1.3,6.1,-8.4],[16,1.9,-15.1,-6.8],[17,0.7,-15.8,-8.1],[17,2.4,-36.4,-0.5],[18,1.6,-11.5,-5.1],[18,2.1,-21.4,-2.1],[19,0.8,-4,-2]],
  FDP2:[[5,9,-11.7,-12.1],[12,-4.3,6.6,-2.5],[12,4.1,-16,-4.2],[13,3.3,-20.2,-5],[13,6.3,-34.3,-0.6],[14,0.6,-8.8,-5.8],[14,4.3,-19.6,-3.5],[15,0.7,-5.6,-4]],
  FPL:[[5,18.7,8.8,-15.5],[7,-6.1,-16.2,-9.4],[7,2.1,-23,-9.6],[8,-4.5,-18.4,-5.1],[8,5.9,-26,-11.1],[9,2.4,-11.3,-4.1]],
  OP:[[6,-11,-5,-4],[7,11,-30,-16]],
  RI2:[[12,-4.1,-0.2,-4.8],[12,9.1,-20,-4.9],[13,7,-6.7,-0.1]],
  LU_RB2:[[12,-4.1,-0.2,-4.8],[12,10.2,-26.5,0],[13,8.4,-8.3,0],[13,11.3,-33.9,9.4],[14,6,-8,1],[14,6,-21,2]],
  UI_UB2:[[12,-4.1,-0.2,-4.8],[12,-3.3,-29.4,-0.1],[13,-4.3,-15.9,2.4],[13,1,-39.4,11.1],[14,-4.1,-6.6,3.8],[14,1,-23,3]],
  RI3:[[16,1.3,6.4,-9.5],[16,9.6,-2.7,-4.8],[17,7.6,-11.7,0.5]],
  LU_RB3:[[16,1.3,6.4,-9.5],[16,10.2,-23.2,-0.8],[17,6.8,-22,7.3],[17,5.8,-44.7,7.6],[18,4.9,-11.6,3.5]],
  UI_UB3:[[16,1.3,6.4,-9.5],[16,-3.1,-24.8,-3.4],[17,-1.2,-18.3,-9.3],[17,-4.3,-42.8,6.9],[18,-5.4,-7.7,6]],
  RI4:[[16,-9.1,5.4,-10.8],[20,7.9,-14.4,-0.3],[21,3.1,-24.3,0.1]],
  LU_RB4:[[16,-9.1,5.4,-10.8],[20,3.2,-22.4,-0.8],[21,0.2,-14.6,0.6],[21,1.3,-40.3,4.1],[22,4.3,-4.5,4.3]],
  UI_UB4:[[16,-9.1,5.4,-10.8],[20,-4.8,-24.1,-4.4],[21,-4.2,-21.2,-5.5],[21,-8.9,-38.8,1.8],[22,-5.8,-4,3.4]],
  RI5:[[16,-9.1,5.4,-10.8],[24,6.1,-14.9,-6.6],[25,4.7,-14.3,2.3]],
  LU_RB5:[[16,-9.1,25.4,-10.8],[24,6.1,-19.9,-0.2],[25,3.5,-13.1,2],[25,-3.2,-37.2,3.1],[26,-0.7,-16.7,1.7]],
  UI_UB5:[[16,-20.1,25.4,-15.8],[24,-5.1,-19.7,-7.6],[25,-3.1,-17.7,-7.9],[25,-10.7,-35.9,-3.2],[26,-5,-16,-2]]
}

function landmarks(h) {
  return Object.entries(paths).flatMap(([name,row])=>row.map(([j,...p])=>
    ({name,point:add(h.P[j],apply(h.M[j],p))})))
}

export {flesh,patch,landmarks}

// Optional visual continuation past the WebXR wrist cut. The measured
// landmarks and the original flesh() surface stay unchanged. Use MyoArm's
// full forearm solids separately for collisions beyond the wrist. For a
// complete reach, carry the sleeve of skin to the actual elbow centre.
// The taper is illustrative. Pronation can turn the radius off this line.
export function forearm(h,length=145){
  const ring=[902,903,906,908,910,918,917,913,915,1154,1156,1158,1157,1055,1056,927,929,923,925,920]
  const {points,faces}=flesh(h)
  const rim=new Set(ring)
  const keep=faces.filter(f=>!f.every(i=>rim.has(i)))
  const addFace=(a,b,c)=>keep.push(h.side==='r'?[a,c,b]:[a,b,c])
  const root=h.P[1],M=h.M[0]
  const full=length==='elbow'
  const axis=full?subtract(h.arm.elbow,root):null
  const rows=full?[[15,1.04],[.65,1.58],[1,1.38]]:[[15,1.04],[length,1+length*.0017]]
  let prev=ring
  for(const [dy,w] of rows){
    const row=ring.map(i=>{
      const [x,y,z]=vertices[i]
      if(full&&dy<=1){
        const n=unit(axis),v=apply(M,[(x+3.93)*w,0,(z+2.78)*w])
        const p=root.map((u,j)=>u+dy*axis[j]+v[j]-n[j]*dot(v,n))
        return points.push(p)-1
      }
      return points.push(add(root,apply(M,[(x+3)*w-3,y+dy,(z+2)*w-2])))-1
    })
    for(let i=0;i<row.length;i++){
      const j=(i+1)%row.length
      addFace(prev[i],prev[j],row[i])
      addFace(row[i],prev[j],row[j])
    }
    prev=row
  }
  for(let i=2;i<ring.length;i++)addFace(prev[0],prev[i-1],prev[i])
  return {points,faces:keep}
}
