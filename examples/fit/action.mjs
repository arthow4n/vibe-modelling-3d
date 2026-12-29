// Use the visible triangles, including the contact made between vertices.
// Units are mm. A gap has no mechanical effect unless the caller explicitly
// models closure. Reject intersections and containment independently.
import {vertices} from '../../docs/objects/webxr-hand.mjs'
import {skinPoint} from '../../docs/objects/palm.mjs'
import {flexor,mul} from '../../docs/objects/myohand.mjs'
import {dot,subtract,unit,cross} from '../../docs/objects/solids.mjs'

const names=['thumb','index','middle','ring','little']

// Keep faces chiefly bound to the named distal phalanx (WebXR joint ids,
// not MyoArm body ids). In particular don't credit one digit's contact to
// a neighbouring digit. Score the anatomical side separately in each pose.
const distal=names.map((_,digit)=>{
  const weights=vertices.map(row=>{
    let weight=0,total=0
    for(let i=3;i<row.length;i+=2){
      total+=row[i+1]
      if(row[i]===3+5*digit||row[i]===4+5*digit)weight+=row[i+1]
    }
    return weight/total
  })
  return weights
})

export function finger(skin,name){
  const w=distal[names.indexOf(name)]
  if(!w)throw Error('Unknown digit '+name)
  // forearm() removes the wrist cap. Use vertex ids, never the offset of
  // a triangle in the unmodified skin.
  return {points:skin.points,faces:skin.faces.filter(([a,b,c])=>w[a]+w[b]+w[c]>=1.5)}
}

export function witness(h,skin,name,target,limit){
  const patch=finger(skin,name)
  const hit=target.closest(patch,limit)
  if(!hit)return null
  const digit=names.indexOf(name)
  const {n,axis,c}=flexor(h,digit)
  const into=hit.gap>1e-8?unit(subtract(hit.v,hit.u)):mul(hit.to,-1)
  // Compare to the palmar direction defined by native distal flexion,
  // both at the actual location on the skin and along the contact normal.
  return {...hit,owner:h.side+' '+name,face:patch.faces[hit.i],into,
    palmar:dot(subtract(hit.u,c),n),alignment:dot(n,into),tip:dot(axis,into)}
}

// Each object supplies the gap it can justify, anatomical side and
// particular region of the target. Nearness alone does not imply a load.
export function pad(label,hit,{gap,palmar,alignment,region}){
  if(![gap,palmar,alignment].every(Number.isFinite)||gap<0||Math.abs(alignment)>1)
    throw Error(label+' needs explicit pad criteria')
  if(!hit||!(hit.gap<=gap))throw Error(label+' missing contact, gap '+hit?.gap)
  if(!(hit.palmar>=palmar&&hit.alignment>=alignment))
    throw Error(label+' wrong side of '+hit.owner+' '+hit.palmar+' mm, cosine '+hit.alignment)
  if(!region(hit.v,hit.into))throw Error(label+' wrong contact at '+hit.v)
  return hit
}

function coordinates(p,ids,a){
  const [o,x,y]=ids.map(i=>a.points[i]),u=subtract(x,o),v=subtract(y,o)
  const n=cross(u,v),area2=dot(n,n)
  if(!(area2>0))throw Error('Degenerate contact face')
  const d=subtract(p,o)
  const s=dot(n,cross(d,v))/area2,t=dot(n,cross(u,d))/area2
  if(Math.min(1-s-t,s,t)<-1e-6||Math.abs(dot(d,unit(n)))>1e-6)
    throw Error('Contact does not belong to this triangle')
  return [1-s-t,s,t]
}

// Hand the solver a point on the visible pad and its anatomical flexion
// direction in the distal bone frame. With no contact yet, start near the
// native pad centre. A solved point still needs a fresh surface search.
export function markPad(h,skin,name,hit){
  const patch=finger(skin,name)
  const digit=names.indexOf(name),body=[9,15,19,23,27][digit]
  const {n,point,c}=flexor(h,digit)
  let terms
  if(hit){
    if(hit.owner!==h.side+' '+name||!patch.faces.some(f=>f.every((id,i)=>id===hit.face[i]))||
       !(dot(n,subtract(hit.u,c))>0))throw Error('Expected the named palmar contact')
    // Roundoff at an edge can leave a weight just below zero. Keep the
    // membership check in coordinates(), then bind a convex combination.
    const weights=coordinates(hit.u,hit.face,skin).map(x=>Math.max(0,x))
    const sum=weights.reduce((a,b)=>a+b)
    terms=skinPoint(hit.face,weights.map(x=>x/sum),Boolean(h.arm))
  }else{
    const ids=[...new Set(patch.faces.flat())]
    const distance=i=>Math.hypot(...subtract(skin.points[i],point))
    const id=ids.filter(i=>dot(n,subtract(skin.points[i],c))>0)
      .sort((i,j)=>distance(i)-distance(j))[0]
    terms=skinPoint([id],[1],Boolean(h.arm))
  }
  return {body,terms,axis:h.M[body].map(v=>dot(v,n))}
}

// Refine a tentative placement against a flat face. Choose the most
// protruding skin point on the *whole* distal patch toward the face. If
// the nail leads, markPad rejects it. Change the approach instead.
export function leadingPad(h,skin,name,into){
  if(!(Math.abs(Math.hypot(...into)-1)<1e-6))throw Error('Use a unit direction')
  const patch=finger(skin,name)
  const ids=[...new Set(patch.faces.flat())]
  const depth=i=>dot(skin.points[i],into)
  const id=ids.reduce((a,b)=>depth(a)>=depth(b)?a:b)
  return markPad(h,skin,name,{u:skin.points[id],owner:h.side+' '+name,
    face:patch.faces.find(f=>f.includes(id))})
}

// Move the same material point along with its triangle. Merely looking up
// the next closest pair would let a stationary finger "carry" a long part
// sliding underneath it. Preserve vertex identity across the two states.
function displacement(p,ids,a,b){
  const w=coordinates(p,ids,a)
  const [i,j,k]=ids.map(index=>subtract(b.points[index],a.points[index]))
  return i.map((z,l)=>w[0]*z+w[1]*j[l]+w[2]*k[l])
}

// Locate the hit on the corresponding triangle in an independently
// chosen reference pose. A box in world coordinates will silently move
// off the feature when the part shifts, bends or changes orientation.
export function materialPoint(hit,object,reference){
  const delta=displacement(hit.v,hit.target,object,reference)
  return hit.v.map((v,i)=>v+delta[i])
}

// Both frames contain {skin,object,hit}. Check this displacement in both
// directions for a hand-off, lost seat, excessive rolling/slip or a push
// on a receding surface. For a frictional hold leave drive unset and test
// opposition/load capacity separately. This is a sampled kinematic check.
export function follow(label,a,b,{travelError,drive}){
  if(!Number.isFinite(travelError)||travelError<0||
    (drive!==undefined&&(!Number.isFinite(drive)||Math.abs(drive)>1)))
    throw Error(label+' needs explicit motion criteria')
  if(!a?.hit||!b?.hit||!a.hit.owner||a.hit.owner!==b.hit.owner)
    throw Error(label+' no common owner')
  let error=0,advance=Infinity
  for(const [prev,next,sign] of [[a,b,1],[b,a,-1]]){
    const {hit}=prev
    const finger=displacement(hit.u,hit.face,prev.skin,next.skin)
    const part=displacement(hit.v,hit.target,prev.object,next.object)
    const slip=Math.hypot(...subtract(finger,part))
    if(!(slip<=travelError))throw Error(label+' relative travel '+slip+' mm')
    error=Math.max(error,slip)
    if(drive!==undefined){
      for(const path of [finger,part]){
        const cos=sign*dot(path,hit.into)/Math.hypot(...path)
        if(!(cos>=drive))throw Error(label+' missing push, cosine '+cos)
        advance=Math.min(advance,cos)
      }
    }
  }
  return drive===undefined?{error}:{error,advance}
}

// A separate claim from follow(). Start at the last accepted hand contact.
// Compare an independent mechanism replay in the same frame and time units.
// The first three points on each rigid part must track a material triangle.
// The caller supplies and qualifies the physics, including reaction forces.
export function released(label,states,replay,{positionError}){
  if(!Number.isFinite(positionError)||positionError<0||
    !Array.isArray(states)||states.length<2||!Array.isArray(replay)||
    replay.length!==states.length)throw Error(label+' needs a complete release replay')
  if(!states[0].hit?.owner)throw Error(label+' no initial owner')
  let worst=0
  for(let i=0;i<states.length;i++){
    const state=states[i],prediction=replay[i]
    if(!Number.isFinite(state.at)||state.at!==prediction.at||
      (i&&state.at<=states[i-1].at))throw Error(label+' release time mismatch')
    if(i&&state.hit!==null)throw Error(label+' expected explicit separation')
    for(const part of ['object','support']){
      const points=state[part]?.points,target=prediction[part]
      if(!Array.isArray(points)||points.length<3||points.length!==target?.length)
        throw Error(label+' missing '+part+' markers')
      const [a,b,c]=points
      if(!(Math.hypot(...cross(subtract(b,a),subtract(c,a)))>0))
        throw Error(label+' degenerate '+part+' markers')
      for(let j=0;j<points.length;j++){
        const d=Math.hypot(...subtract(points[j],target[j]))
        if(!(d<=positionError))throw Error(label+' '+part+' diverged at '+state.at)
        worst=Math.max(worst,d)
      }
    }
  }
  return worst
}
