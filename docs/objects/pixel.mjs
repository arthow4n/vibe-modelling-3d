// The case back is Z = 0, with the camera at +Y. Use the same motions
// as model/pixel_grip/hands.mjs. Only the screen and optics are trim
// for the illustration, kept out of the grip checks.
import {oval} from './solids.mjs'
import {forearm} from './palm.mjs'
import {apply,rotate} from './myohand.mjs'
import {drive,readScreen,take,raise,locate} from './pixel-use.mjs'
import {transverse} from './sections.mjs'
import {frame,lenses} from './pixel-lens.mjs'

const clay='#cf8d67',cream='#c7cdbc', shell='#5a7072',gray='#818986'
const color={dial:'#e59a52',hub:'#5e9694',rim:'#38736d',carrier:cream,hoop:cream,veil:'#efcc8d'}
const names={dial:'release dial',hub:'fixed cover',carrier:'swivel',hoop:'loop',
  rim:'socket',veil:'back disc',phone:'phone',case:'soft case',guard:'camera trim'}
const part=(name,mesh,color,kind='print')=>({name,mesh,color,kind})
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const icon=s=>'../images/pixel/'+s+'.webp'
const rad=Math.PI/180
const foot={fold:87.59,rise:.327}
const moving=['dial','hub','carrier','hoop']

export function details(){
  function glass(z,y,w,h,r){
    // Round the four corners without changing the straight length.
    const corners=oval(2,[[z,0,y,r,r],[z+.12,0,y,r,r]],48)
    return map(corners,([a,b,c])=>[
      a+(Math.abs(a)<1e-8?0:Math.sign(a)*(w/2-r)),
      b+(Math.abs(b-y)<1e-8?0:Math.sign(b-y)*(h/2-r)),c])
  }
  const parts=[part('screen',glass(-12.55,0,72.7,158.6,11.4),'#192938','gloss'),
    part('camera bar',glass(-.035,55.45,68.4,23.5,11.7),'#192427','gloss')]
  for(const [x,r] of [[-23,3.8],[-7.4,5.9],[7.4,4.6],[16.4,.78],[23,3.1]]){
    function circle(radius,z,c){
      parts.push(part(x>21?'flash':'camera window',oval(2,[[.076,x,55.45,radius,radius],
        [z,x,55.45,radius,radius]]),c,'gloss'))
    }
    circle(r,.15,x<21?'#495261':'#ffe6c0')
    if(x<15){
      circle(r-.56,.18,'#111a22')
      circle(r*.55,.2,'#303e4d')
      circle(r*.34,.22,'#1b2436')
    }
  }
  return parts
}

// Only the first few degrees of play are available under pull. Use the
// measured clear tipped pose rather than extrapolating past the ramp.
export const limits=[4.6,5.75,40]
function tip(mesh) {
  const turn=rotate([Math.cos(-20*rad),Math.sin(-20*rad),0],.0204)
  return map(mesh,([x,y,z])=>{
    const [u,v,w]=apply(turn,[x,y,z+1.05])
    return [u,v,w-1.05-.46]
  })
}

function slice(mesh,angle){
  const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
  const cut=transverse(map(mesh,([x,y,z])=>[x*c+y*s,y*c-x*s,z]),20.8)
  return cut.map(path=>'M'+path.map(([x,z])=>x.toFixed(3)+' '+(-z).toFixed(3)).join('L')+'Z').join(' ')
}

export function scenes(meshes){
  const face=details()
  const phone=[part(names.case,meshes.case,shell),part(names.guard,meshes.guard,shell),
    part(names.phone,meshes.phone,gray,'gloss'),...face]
  const socket=part(names.rim,meshes.rim,color.rim)
  const movingPart=(n,state,colored,tilt)=>{
    const mesh=map(meshes[n],locate(state,n))
    return part(names[n],tilt?tip(mesh):mesh,colored?color[n]:cream)
  }
  function assemble(state,{show=true,shade=true,tilt=false}={}){
    const fixed=[...phone,part(names.rim,meshes.rim,shade?color.rim:cream),
      part(names.veil,meshes.veil,shade?color.veil:cream)]
    if(state.bare)return fixed
    const pieces=fixed.concat(moving.map(n=>movingPart(n,state,shade,tilt)))
    if(show)for(const hand of ['left','right']){
      if(state[hand])pieces.push(part(hand+' hand',forearm(state[hand],184),clay,'hand'))
    }
    return pieces
  }
  function scene(parts,eye,span,target,w,h,still){
    return {parts,eye,focus:{span,target,aspect:w/h},size:[w,h],still:still?icon(still):null}
  }
  const handView=(state,eye,span,target,w,h,still)=>scene(assemble(state),eye,span,target,w,h,still)
  return function pose({key,at=0,detail=false,variant=0,angle=0,plain=false}){
    if(key==='case'){
      const state=[foot,{angle},{bare:true},{turn:40,angle:-11,lift:29,press:1}][at]
      if(detail)return scene(assemble(state,{shade:false}),[-.09,-1,.16],126,[0,-6,9],840,610,
        at===0?'side':null)
      const names=['folded','up','off','separate']
      return scene(assemble(state,{shade:false}),[-.56,-1,1.06],166,[0,0,2],880,884,
        at===1&&angle?null:names[at])
    }
    if(key==='hold'){
      const state=readScreen(at===1),s=at===1?-1:1
      if(detail)return handView(state,[-.17*s,1,-2.65],213,[-18*s,-8,-2],765,727,at?'leftscreen':'screen')
      return handView(state,[-.13*s,-.28,1],222,[-19*s,-6,3],765,727,at?'left':'right')
    }
    if(key==='scoop'){
      const lift=Math.min(87.59,Math.max(0,at))
      const state=raise(lift,Math.max(-at,0))
      if(detail)return handView(state,[.18,-1,1.5],232,[0,-12,4],810,735)
      const v=lift/87.59
      return handView(state,[-1,-.38,.38+.32*v],116+48*v,[0,-22+12*v,7+13*v],820,649,
        at===0?'start':at===88?'scooped':null)
    }
    if(key==='remove'||key==='refit'||key==='lift'){
      const back=key==='refit',hook=key==='lift'
      const t=Math.max(0,at)
      const state=hook?take(Math.max(0,-at),t):
        drive(back?40-t:t,back,Math.max(0,Math.min(1,1+at/5)),Math.max(0,-at-5))
      if(detail){
        const parts=assemble(state,{show:false})
        if(plain)for(const p of parts){
          if(p.kind==='print')p.color=shell
        }
        const end=state.turn===0?'down':state.turn===40?'open':null
        return scene(parts,[-.13,-1,1.3],96,[0,-6,9+(state.lift||0)*.43],757,677,
          hook||at<0||!end?null:plain?'plain-'+end:end)
      }
      if(hook)return handView(state,[-1,-.28,.26],203,[0,-6,9],810,698,
        at===18?'lift':at===0?'hook':null)
      if(back)return handView(state,[-.17,-1,1.84],220,[0,-17,4],815,748,at===0?'refit':null)
      return handView(state,[0,-.1,1],220,[0,-17,4],698,677,at===0?'press':at===40?'swept':null)
    }
    if(key==='camera'){
      const state={fold:-at,angle},pieces=assemble(state,{shade:false})
      const loop=pieces.find(p=>p.name===names.hoop)
      const shot=scene(pieces,[-.23,-1,1.36],124,[0,0,4],551,800)
      return {...shot,photo:frame(loop.mesh,variant?lenses.wide:lenses.ultra)}
    }
    if(key==='lock'){
      const tilted=variant===1,turn=Math.min(limits[variant],at)
      const state={turn,press:variant===2?1:0}
      const parts=moving.map(k=>movingPart(k,state,true,tilted))
      const dial=parts[0].mesh
      const shot=scene([socket,...parts],[0,.013,-1],81,[0,0,0],752,698)
      const cuts=[266.6,86.6].map(a=>[slice(meshes.rim,a),slice(dial,a)])
      return {...shot,cuts,turn}
    }
    throw Error('Unknown view')
  }
}
