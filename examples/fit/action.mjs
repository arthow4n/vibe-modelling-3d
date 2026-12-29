// Use the visible triangles, including the contact made between vertices.
// Units are mm. A gap has no mechanical effect unless the caller explicitly
// models closure. Reject intersections and containment independently.
import {vertices} from '../../docs/objects/webxr-hand.mjs'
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

// Move the same material point along with its triangle. Merely looking up
// the next closest pair would let a stationary finger "carry" a long part
// sliding underneath it. Preserve vertex identity across the two states.
function displacement(p,ids,a,b){
  const [o,x,y]=ids.map(i=>a.points[i]),u=subtract(x,o),v=subtract(y,o)
  const n=cross(u,v),area2=dot(n,n)
  if(!(area2>0))throw Error('Degenerate contact face')
  const d=subtract(p,o)
  const s=dot(n,cross(d,v))/area2,t=dot(n,cross(u,d))/area2
  if(Math.min(1-s-t,s,t)<-1e-6||Math.abs(dot(d,unit(n)))>1e-6)
    throw Error('Contact does not belong to this triangle')
  const [i,j,k]=ids.map(index=>subtract(b.points[index],a.points[index]))
  return i.map((z,l)=>(1-s-t)*z+s*j[l]+t*k[l])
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
