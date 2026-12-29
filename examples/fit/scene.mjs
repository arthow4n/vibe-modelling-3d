// Take the parts from the public scene. Hands are keyed by their rendered
// names. Every other closed solid in the list is an obstacle, including
// the payload, supports and incidental furniture.
import {flesh,landmarks} from '../../docs/objects/palm.mjs'
import {between,crossings,inspectSurface,selfClear} from './hand-clearance.mjs'
import {attached,checkNeighbours,moved,reaction,trace,world} from './trace.mjs'
import {refine} from './refine.mjs'

// A small prop can fit completely inside a palm without crossing its
// boundary. Probe one vertex of every connected component after the
// crossing test. Reuse connectivity only for immutable index arrays.
const components=new WeakMap()
function representatives(mesh){
  if(!components.has(mesh.faces)){
    const parent=Int32Array.from(mesh.points,(_,i)=>i)
    function root(i){
      while(parent[i]!==i)i=parent[i]=parent[parent[i]]
      return i
    }
    for(const [a,b,c] of mesh.faces){
      parent[root(b)]=root(a)
      parent[root(c)]=root(a)
    }
    components.set(mesh.faces,[...new Set(mesh.faces.map(([i])=>root(i)))])
  }
  return components.get(mesh.faces).map(i=>mesh.points[i])
}

function person(label,h,skin){
  if(!h?.arm)throw Error(label+' needs a shoulder and elbow')
  attached(label,h,skin)
  if(crossings(skin).length)throw Error(label+' skin self-intersection')
  const body=inspectSurface(flesh(h))
  for(const site of landmarks(h))if(!body.inside(site.point))
    throw Error(label+' '+site.name+' outside hand')
  const self=Math.min(...selfClear(h))
  if(!(self>=0))throw Error(label+' finger pair '+self+' mm')
  const shapes=[...h.shapes,h.arm.upper,h.arm.ulna]
  return {h,skin,self,shapes,index:inspectSurface(skin)}
}

export function inspectPose(label,parts,hands,neighbourGap){
  const names=Object.keys(hands)
  if(!names.length||names.length>2)throw Error(label+' expected one or two hands')
  const actors=names.map(name=>person(label+' '+name,hands[name],world(parts,name)))
  const self=Math.min(...actors.map(a=>a.self))
  let other=null,clearance=1
  if(actors.length===2){
    const [a,b]=actors
    if(a.h.side===b.h.side||a.h.arm.yaw!==b.h.arm.yaw||
      a.h.arm.centre.some((x,i)=>x!==b.h.arm.centre[i]))throw Error(label+' needs one torso')
    other=between(a,b)
    if(!(other>=0)||a.index.against(b.skin).length||
      a.index.inside(b.skin.points[0])||b.index.inside(a.skin.points[0]))
      throw Error(label+' hands or arms collide')
  }
  const surfaces=new Map(),bodies=[]
  for(const part of parts){
    if(names.includes(part.name))continue
    const mesh=world([part],part.name),target=inspectSurface(mesh)
    bodies.push({name:part.name,mesh})
    const points=representatives(mesh)
    for(const [i,{h,skin,shapes,index}] of actors.entries()){
      const where=label+' '+names[i]+' against '+part.name
      if(target.against(skin).length)throw Error(where+' skin crosses surface')
      if(target.inside(skin.points[0])||points.some(p=>index.inside(p)))
        throw Error(where+' contained surface')
      for(const s of shapes){
        const d=target.bound(s,1)
        if(!(d>=0)||target.inside(s.a??s.c))throw Error(where+' '+s.name+' bound '+d)
        clearance=Math.min(clearance,d)
      }
      checkNeighbours(where,h,skin,target,neighbourGap)
    }
    // Multiple visible pieces can share a label. Rebuild their combined
    // surface only when it is actually used for a contact.
    surfaces.set(part.name,surfaces.has(part.name)?null:{mesh,target})
  }
  function object(name){
    if(!surfaces.get(name)){
      const mesh=world(parts,name)
      surfaces.set(name,{mesh,target:inspectSurface(mesh)})
    }
    return surfaces.get(name)
  }
  function actor(name){
    const a=actors[names.indexOf(name)]
    if(!a)throw Error(label+' unknown hand '+name)
    return a
  }
  return {actor,object,self,other,clearance,bodies}
}

// A moving-hand review must go through the rendered scene and declare
// its reaction at each frame. Retain the limbs for independent native
// replay in check.py. An incomplete action cannot produce a summary.
export function study(step){
  const actions=new Map(),limbs=[]
  function action({actor,object,neighbourGap,support,followers=[],...spec}){
    const {label}=spec
    if(!label||actions.has(label)||!actor||!object)throw Error('Missing or duplicate action')
    const check=trace(spec)
    const rest=reaction(label,support)
    if(object===support.object||new Set(followers).size!==followers.length||
       followers.includes(object)||followers.includes(support.object))
      throw Error(label+' ambiguous motion ownership')
    const sweep=spec.frame&&refine(spec,step)
    let previous,last,side
    const changes=Object.fromEntries(followers.map(name=>[name,0]))
    let self=Infinity,other=null,clearance=Infinity
    actions.set(label,()=>{
      const result=check.finish()
      if(Object.values(changes).includes(0))throw Error(label+' missing follower motion')
      const digits=[...new Set([spec,...(spec.regrips??[])].flatMap(h=>h.pads.map(p=>p.digit)))]
      return {...result,actor,side,object,digits,followers:changes,
        ...(sweep&&{refinement:sweep.report()}),
        support:rest.finish(),self,other,clearance}
    })
    function sample({at,parts,hands}){
      const where=label+' at '+at
      const pose=inspectPose(where,parts,hands,neighbourGap)
      const {h,skin}=pose.actor(actor)
      side??=h.side
      if(side!==h.side)throw Error(where+' changed driving hand')
      const base=rest.sample(where,pose,hands,at)
      const {mesh,target}=pose.object(object)
      const hits=check.sample({at,h,skin,object:mesh,target,support:base})
      // Check even the pieces that the adapter expects to stay parked.
      // Co-motion is necessary but does not establish a mechanical linkage.
      const {bodies}=pose
      if(previous){
        if(previous.length!==bodies.length)throw Error(where+' changed part inventory')
        const driving=bodies.some(({name,mesh},i)=>name===object&&moved(where,previous[i].mesh,mesh))
        const changing=new Set()
        for(const [i,{name,mesh}] of bodies.entries()){
          if(previous[i].name!==name)throw Error(where+' unexpected part '+name)
          if(name===object||name===support.object||!moved(where,previous[i].mesh,mesh))continue
          if(!driving||!followers.includes(name))throw Error(where+' unowned motion of '+name)
          changing.add(name)
        }
        for(const name of changing)changes[name]++
      }
      previous=bodies
      self=Math.min(self,pose.self)
      clearance=Math.min(clearance,pose.clearance)
      if(pose.other!==null)other=Math.min(other??Infinity,pose.other)
      for(const hand of Object.values(hands))limbs.push({label,at,hand})
      spec.inspect?.(pose,at)
      return {pose,hits}
    }
    return frame=>{
      if(last&&sweep)sweep.between(last,frame,sample)
      last=frame
      return sample(frame)
    }
  }
  function finish(){
    if(!actions.size)throw Error('No hand actions checked')
    const results=Object.fromEntries([...actions].map(([label,report])=>[label,report()]))
    return {results,limbs}
  }
  return {action,finish}
}
