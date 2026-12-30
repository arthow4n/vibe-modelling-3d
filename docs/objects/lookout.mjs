// World +X points from nose to rump. The tail mesh has its pivot at the
// origin, in its printed attitude. Every point on the brush turns together.
import {unpack} from './solids.mjs'
import {transverse} from './sections.mjs'

const degrees=Math.PI/180
const clamp=(n,limit)=>Math.max(0,Math.min(limit,Number(n)||0))
export function placement(data,page,at){
  const {arc,release,draw,incline,pivot:[x,y,z]}=data
  const t=page==='remove'?clamp(at,2):page==='refit'?2-clamp(at,2):0
  const angle=page==='lift'?clamp(at,arc):Math.min(1,t)*release
  const distance=draw*Math.max(0,t-1)
  const c=Math.cos((angle-arc)*degrees),s=Math.sin((angle-arc)*degrees)
  const dx=distance*Math.cos(incline*degrees),dz=distance*Math.sin(incline*degrees)
  return {angle,distance,shift:[x+dx,y,z+dz],
    turn:([u,v,w])=>[u*c+w*s,v,w*c-u*s]}
}

// A fixed section through one stud. All motion preserves Y, so these two
// outlines can follow the same rigid transform as the orbit and MP4.
function profile({points,faces},offset){
  const mesh={points:points.map(([x,y,z])=>[y,x-offset[0],z-offset[2]]),faces}
  return transverse(mesh,-1.573).map(loop=>
    'M'+loop.map(([x,z])=>x.toFixed(3)+','+z.toFixed(3)).join('L')+'Z').join('')
}

export function lookoutReview(data) {
  const {body,tail}=unpack(data.parts)
  const bodySlice=profile(body,data.pivot),tailSlice=profile(tail,[0,0,0])
  let last,brush
  function pose({page='lift',at=0,look,plain=0}={}){
    const {angle,distance,turn,shift}=placement(data,page,at)
    if(last!==angle){
      brush={points:tail.points.map(turn),faces:tail.faces}
      last=angle
    }
    const off=page==='off'
    const parts=[{name:'Body',mesh:body,color:+plain?'#b9744a':'#a05a38'}]
    if(!off)parts.push({name:'Tail',mesh:brush,shift,color:+plain?'#b9744a':'#e0a045'})
    const near=look==='root'
    const eye=near?[.94,-1,.37]:look==='side'?[0,-1,.001]:
      off?[.87,-1,.36]:page==='lift'?[-.66,-1,.24]:[.42,-1,.28]
    const focus=near?{target:[23+distance*.21,0,21+distance*.46],span:44+distance,aspect:1.04}:
      off?{target:[-10,0,20],span:93,aspect:1.23}:
        {target:[-1+distance*.16,0,36+distance*.5],span:115+distance*.47,aspect:1.21}
    const alt=off?'The rounded hips with the tail removed.':
      near?'Close view of the tail rising from the hips.':'A crouching squirrel with a rigid brush curled over its back.'
    const value=off?'Tail off':Number(angle.toFixed(1))+'°'+
      (distance>0?' · '+Number(distance.toFixed(1))+' mm out':'')
    return {parts,eye,focus,alt,value}
  }
  return {id:'lookout',pose,bodySlice,tailSlice,data}
}
