// Kinematic checks for a press or a two-pad carry, sampled at the viewer's
// actual steps. Call separately for each ownership phase. A positive gap
// is a declared local closure allowance, never a measured force.
import {dot} from '../../docs/objects/solids.mjs'
import {flesh} from '../../docs/objects/palm.mjs'
import {surfaceFor} from './hand-clearance.mjs'
import {pad,witness,follow,materialPoint} from './action.mjs'
import {join} from './contact.mjs'

const digits=['thumb','index','middle','ring','little']

export function world(parts,name){
  const found=parts.filter(p=>p.name===name)
  if(!found.length)throw Error('Missing rendered part '+name)
  const meshes=found.map(({mesh,shift})=>!shift||shift.every(x=>x===0)?mesh:
    {...mesh,points:mesh.points.map(p=>p.map((x,j)=>x+shift[j]))})
  return meshes.length===1?meshes[0]:join(meshes)
}

function corresponding(label,a,b){
  if(a.points.length!==b.points.length||a.faces.length!==b.faces.length||
    (a.faces!==b.faces&&a.faces.some((f,i)=>f.some((id,j)=>id!==b.faces[i][j]))))
    throw Error(label+' changed material ids')
}

export function moved(label,a,b){
  corresponding(label,a,b)
  return a.points.some((p,i)=>p.some((x,j)=>Math.abs(x-b.points[i][j])>1e-6))
}

// Check a press with a positive normal component or two opposed pads.
// The caller's region selects the actual feature (e.g. the rib, not just
// the slider). Missing or reversed pads cannot be promoted by tolerances.
function contact(label,h,skin,target,rule,at,object,reference){
  const {digit,gap,palmar,alignment,region}=rule
  if(!(gap>0&&palmar>0&&alignment>0)||typeof region!=='function')
    throw Error(label+' needs a palmar contact on a specified feature')
  const hit=witness(h,skin,digit,target,gap)
  return pad(label+' '+digit,hit,{...rule,
    region:(p,n)=>region(materialPoint(hit,object,reference),n,at,p)})
}

export function attached(label,h,skin){
  const ref=flesh(h)
  if(!ref.points.every((p,i)=>p.every((v,j)=>Math.abs(v-skin.points[i]?.[j])<1e-6)))
    throw Error(label+' rendered skin detached from pose')
}

function oppose(label,a,b,limit){
  const cosine=dot(a.into,b.into)
  if(!(limit>=-1&&limit<0&&a.owner!==b.owner&&cosine<=limit))
    throw Error(label+' missing opposition, cosine '+cosine)
  return cosine
}

// Unoccupied fingers can still brush or bear on the part. Report a near
// nail separately instead of using it to buy support in a force estimate.
export function checkNeighbours(label,h,skin,target,distance){
  if(!(Number.isFinite(distance)&&distance>0))throw Error(label+' needs a closure distance')
  for(const name of digits){
    const hit=witness(h,skin,name,target,distance)
    if(hit&&hit.palmar<=0&&hit.alignment<=0)
      throw Error(label+' nail side of '+name+' within '+hit.gap+' mm')
  }
}

// A fixed support can be checked once and shared. The object adapters must
// establish the mating joint or seat between this part and the driven part.
const accepted=Symbol('reaction')
export function brace(label,a,b,limit){
  if(!(a.palmar>0&&a.alignment>0&&b.palmar>0&&b.alignment>0))
    throw Error(label+' needs two palmar contacts')
  return {[accepted]:true,opposition:oppose(label,a,b,limit)}
}

export function counter(label,base,level,skins){
  const floor=m=>m.points.reduce((low,p)=>Math.min(low,p[2]),Infinity)
  if(!(Number.isFinite(level)&&Math.abs(floor(base)-level)<=1e-6&&skins.length&&
       skins.every(skin=>floor(skin)>=level)))throw Error(label+' missing counter support or hand below it')
  return {[accepted]:true,level}
}

// A stationary base needs a new witness at every sample too. A positive
// result from frame zero cannot follow a hand that wanders off the case.
export function reaction(label,{object,actor,pads,opposition,level,travelError}={}){
  if(!object||!(actor?pads?.length===2&&level===undefined:Number.isFinite(level)))
    throw Error(label+' needs a braced base or a counter')
  if(actor&&!(Number.isFinite(travelError)&&travelError>=0))
    throw Error(label+' specify allowed drift of each supporting pad in mm')
  let base,side,first,maxGap=0,maxSlip=0,cosine=-1
  function sample(name,pose,hands,at){
    const {mesh,target}=pose.object(object)
    if(base&&moved(name,base,mesh))throw Error(name+' base moved')
    base??=mesh
    if(!actor)return counter(name,mesh,level,Object.keys(hands).map(k=>pose.actor(k).skin))
    const {h,skin}=pose.actor(actor)
    side??=h.side
    if(h.side!==side)throw Error(name+' changed supporting hand')
    const where=name+' support '+actor
    const hits=pads.map(rule=>contact(where,h,skin,target,rule,at,mesh,base))
    const result=brace(where,...hits,opposition)
    // The closest point on a straight wall follows a sliding finger.
    // Compare the material on both sides with the first purchase. Many
    // small steps cannot add up to an undeclared change of grip.
    const current=hits.map(hit=>({hit,object:mesh,skin}))
    if(first)for(const [i,p] of current.entries()){
      const {error}=follow(where+' '+pads[i].digit,first[i],p,{travelError})
      maxSlip=Math.max(maxSlip,error)
    }
    first??=current
    maxGap=Math.max(maxGap,...hits.map(hit=>hit.gap))
    cosine=Math.max(cosine,result.opposition)
    return result
  }
  function finish(){
    return actor?{actor,side,object,digits:pads.map(p=>p.digit),maxGap,maxOpposition:cosine,
      maxSlip,travelError}:{object,level}
  }
  return {sample,finish}
}

// Between purchases by the same hand, require a stationary part, support
// and an actual frame with the entire driving hand clear. Check both sides
// of that frame so a jump at the boundary can't fall between two tests.
export function windows(spec){
  const {start,end,regrips=[],label,reference}=spec
  const holds=[spec,...regrips]
  const cuts=regrips.map(({acquire},i)=>{
    const {release}=holds[i]
    if(!(acquire-release>=2))throw Error(label+' needs a free step between grips')
    return Math.floor((acquire+release)/2)
  })
  return holds.map((hold,i)=>({...hold,label,reference,start:cuts[i-1]??start,end:cuts[i]??end}))
}

// Public ticks must appear exactly once in order. A refined interval may
// insert samples inside a tick, never jump over the next public setting.
function sequence(label,start,end){
  let next=start,previous=-Infinity,poses=0
  function step(at){
    if(!(at>=start&&at>previous&&at<=next&&at<=end))throw Error(label+' expected step '+next)
    if(at===next)next++
    previous=at
    poses++
  }
  function count(){
    if(next!==end+1)throw Error(label+' incomplete action')
    return poses
  }
  return {step,count}
}

export function trace(spec){
  const spans=windows(spec)
  const checks=spans.map(interval)
  if(checks.length===1)return checks[0]
  const {label,start,end}=spec
  const order=sequence(label,start,end)
  function sample(frame){
    const {at,skin,object}=frame
    order.step(at)
    const target=surfaceFor(object,frame.target)
    let hits=null
    for(const [i,span] of spans.entries()){
      if(at<span.start||at>span.end)continue
      if(i+1<spans.length&&at===span.end){
        const gap=Math.max(...[...span.pads,...spans[i+1].pads].map(p=>p.gap))
        if(target.closest(skin,gap))throw Error(label+' at '+at+' hand still on part')
      }
      hits=checks[i].sample({...frame,target})
    }
    return hits
  }
  function finish(){
    const holds=checks.map((check,i)=>{
      const {acquire,release,pads}=spans[i]
      return {acquire,release,digits:pads.map(p=>p.digit),...check.finish()}
    })
    return {poses:order.count(),moves:holds.reduce((n,h)=>n+h.moves,0),
      maxGap:Math.max(...holds.map(h=>h.maxGap)),slip:Math.max(...holds.map(h=>h.slip)),holds}
  }
  return {sample,finish}
}

// Include the approach, the last loaded frame and withdrawal. Reject a
// stationary mime, skipped frames, movement before acquisition or continued
// motion after release. For a real post-release motion, end this trace at
// release and call released() with an independent supported mechanism replay.
function interval({label,start,end,acquire,release,pads,travelError,drive,opposition,reference}){
  const push=pads.length===1
  if(!reference?.faces?.length||![start,end,acquire,release].every(Number.isInteger)||
     !(start<=acquire&&acquire<release&&release<=end)||
     !(Number.isFinite(travelError)&&travelError>=0)||
     !(push?drive>0&&drive<=1&&opposition===undefined:
       pads.length===2&&opposition>=-1&&opposition<0&&drive===undefined))
    throw Error(label+' needs a complete press or carry interval')
  const order=sequence(label,start,end)
  let previous,tick,steps=0,maxGap=0,slip=0,minDrive=1,maxOpposition=-1
  function sample({at,h,skin,object,support,target:index}){
    const name=label+' at '+at
    order.step(at)
    if(!support?.[accepted])throw Error(name+' missing support')
    const target=surfaceFor(object,index)
    corresponding(name,reference,object)
    const moving=previous&&moved(name,previous.object,object)
    const active=at>=acquire&&at<=release
    if(moving&&(!active||!previous.hits))throw Error(name+' moved without an owner')
    const hits=active?pads.map(rule=>contact(name,h,skin,target,rule,at,object,reference)):null
    attached(name,h,skin)
    if(target.against(skin).length)throw Error(name+' skin crosses driven part')
    if(hits){
      maxGap=Math.max(maxGap,...hits.map(hit=>hit.gap))
      if(!push)maxOpposition=Math.max(maxOpposition,oppose(name,...hits,opposition))
      if(previous?.hits){
        // Subdivision must not multiply the allowed slip. Keep the
        // original public interval as well as each smaller one.
        const full=Number.isInteger(at)&&tick!==previous
        for(const prior of full?[previous,tick]:[previous]){
          const advancing=prior===previous?moving:moved(name,prior.object,object)
          for(const [j,hit] of hits.entries()){
            const a={...prior,hit:prior.hits[j]}
            const motion=follow(name,a,{hit,skin,object},{travelError,drive:advancing?drive:undefined})
            slip=Math.max(slip,motion.error)
            if(advancing&&push)minDrive=Math.min(minDrive,motion.advance)
          }
        }
        if(moving)steps++
      }
    }else if(at===start||at===end){
      for(const rule of pads){
        if(witness(h,skin,rule.digit,target,rule.gap))
          throw Error(name+' expected '+rule.digit+' clear of part')
      }
    }
    previous={object,skin,hits}
    if(Number.isInteger(at))tick=previous
    return hits
  }
  function finish(){
    if(!steps)throw Error(label+' incomplete action or no travel')
    return {acquire,release,poses:order.count(),moves:steps,maxGap,slip,...(push?{minDrive}:{maxOpposition})}
  }
  return {sample,finish}
}
