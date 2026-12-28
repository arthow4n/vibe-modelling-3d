// E and the trial use their original print layouts, folded into place in
// model/sunglasses_shell/review.py. Only placement changes in this view.
import {open,take,swing} from './sunglasses-hands.mjs'
import {rested,excursion} from './shades.mjs'
import {forearm} from './palm.mjs'
import {transverse,bands} from './sections.mjs'

const ink='#365f62',gold='#e1b273',tan='#9f755d'
const skin='#dda680'
const part=(name,mesh,color=ink,shift)=>({name,mesh,color,shift})
const map=(mesh,move)=>({points:mesh.points.map(move),faces:mesh.faces})
const turnOver=([x,y,z])=>[-x,y,69-z]
const image=id=>'../images/sunglasses/'+id+'.webp'
const arm=h=>forearm(h,215)

export function scenes(meshes) {
  const {base,lid,liner}=meshes,top=map(liner,turnOver)
  const frame=rested()
  const box=(deg,fill=1,lift=0)=>{
    const rotate=swing(deg)
    const pieces=[part('lower shell',base),part('lid',map(lid,rotate))]
    if(fill)pieces.push(part('lower liner',liner,gold),part('upper liner',map(top,rotate),gold))
    if(fill===1)pieces.push(...frame.map(p=>({...p,shift:[0,0,lift]})))
    return pieces
  }
  function scene(parts,eye,span,target,photo,aspect=910/692){
    return {parts,eye,focus:{span,target,aspect},still:photo?image(photo):null}
  }
  return function build(key,at,back=false){
    if(key==='box'){
      if(at===0)return scene(box(0),[.435,-1,.49],219,[0,0,33],'flat',1120/850)
      return scene(box(87,at===3?0:at),[.39,-1,.68],255,[0,14,59],
        at===1?'inside':at===3?'wall':null,1184/996)
    }
    if(key==='open'||key==='take'||key==='end'){
      const failed=key==='end',reach=key==='take'
      const {deg=87,lower,upper,lift=0}=reach?take(at):open(at,failed)
      const pieces=box(deg,1,lift)
      pieces.push(part('supporting hand',arm(lower),'#c78d69'))
      pieces.push(part(reach?'picking hand':failed?'hand around end':'hand on lid',arm(upper),skin))
      if(failed)return scene(pieces,[.13,1,.28],340,[1,-12,32])
      if(reach)return scene(pieces,[-.46,-1,1.22-.16*lift/47],344+18*lift/47,
        [5,-1+2*lift/47,52+19*lift/47],at===0?'four':at===47?'five':null)
      if(back)return scene(pieces,[-.49,1,.47],337,[5,10,75],at===72?'flip':null)
      if(at===0)return scene(pieces,[.1,-1,.46],340,[0,-17,27],'one')
      if(at===39)return scene(pieces,[-.42,-1,.51],350,[0,-8,56],'two')
      if(at===87)return scene(pieces,[-.36,-1,.62],361,[0,3,67],'three')
      const u=Math.min(1,Math.max(0,deg/39)),v=Math.max(0,(deg-39)/48)
      return scene(pieces,[.1-.52*u+.06*v,-1,.46+.05*u+.11*v],340+10*u+11*v,
        [0,-17+9*u+11*v,27+29*u+11*v])
    }
    if(key==='compare'){
      const parts=[],both=at===0
      if(at!==2)for(const [id,title] of [['oldBase','E base'],['oldLid','E lid'],['keeper','E keeper']]){
        parts.push(part(title,meshes[id],tan,[0,both?56:0,0]))
      }
      if(at!==1)parts.push(...box(0,0).map(p=>({...p,shift:[0,both?-56:0,0]})))
      if(both)return scene(parts,[0,-.015,1],202,[0,3.8,34],null,.82)
      return scene(parts,back?[-.4,1,.51]:[0,-.015,1],205,[0,3.8,34],null,1.6)
    }
    if(key==='trial') {
      const all=at===3,angle=[180,118,0,180][at]
      const a=all?base:meshes.trialBase,b=all?lid:meshes.trialLid
      const parts=[part('base',a),part('lid',map(b,swing(angle,0)))]
      if(!at)return scene(parts,[.28,-1,1.22],266,[0,45,19],'fold-flat',810/624)
      if(at===2)return scene(parts,[.48,-1,.57],175,[0,2,34],'fold-close',810/624)
      if(at===1)return scene(parts,[1,.38,.32],215,[0,37,55])
      return scene(parts,[.33,-1,1.08],281,[0,46,16])
    }
    throw Error('Unknown view')
  }
}

const path=loops=>loops.map(line=>'M'+line.map(p=>p.join(' ')).join('L')+'Z').join(' ')

// The little finger and back wall touch behind the visible skin.
// Cut both meshes along the same plane. Measure along the Y axis on
// horizontal scan lines through that finger, with +Y towards the back.
export function endSection({base,lid},angle){
  const cut=m=>transverse(m,78.08)
  const hand=cut(arm(open(angle,true).upper)),shell=cut(base)
  const horizontal=loops=>loops.map(loop=>loop.map(([y,z])=>[z,y]))
  const skin=horizontal(hand),wall=horizontal(shell)
  let gap=Infinity
  for(let i=3*40;i<=12*40;i++){
    const edge=Math.max(...bands(wall,i/40).map(([,y])=>y))
    for(const [y] of bands(skin,i/40))if(y>20)gap=Math.min(gap,y-edge)
  }
  return {gap,base:path(shell),cover:path(cut(map(lid,swing(angle)))),hand:path(hand)}
}

// A real side cut, 17.67 mm from the centre of the frame. Show the
// illustrative frame tipping, without moving or scaling the liner.
export function section({base,lid,liner}){
  const cut=m=>transverse(m,-17.67)
  const lower=path(cut(base)),foot=path(cut(liner))
  const cover=cut(lid),upper=cut(map(liner,turnOver))
  const options=[rested(),rested(12*Math.PI/180)]
  const variants=[0,1,2].map(n=>{
    const model=options[+Boolean(n)],reverse=n===2
    const orientation=([x,y,z])=>[-x,-y,z]
    const profile=name=>path(model.filter(p=>p.name===name)
      .flatMap(p=>cut(reverse?map(p.mesh,orientation):p.mesh)))
    const {front,wall,roof,swing:least}=excursion(model,reverse)
    return {rim:profile('rim'),lens:profile('lens'),arms:profile('arm'),
      shut:Math.min(wall,roof),sweep:Math.min(front,least,roof)}
  })
  return (variant,angle)=>{
    const turn=swing(angle)
    const rotate=loops=>path(loops.map(loop=>loop.map(([y,z])=>turn([0,y,z]).slice(1))))
    return {...variants[variant],lower,foot,cover:rotate(cover),upper:rotate(upper)}
  }
}
