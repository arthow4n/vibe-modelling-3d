// Render and check a tabletop handling study on the same product as the
// viewer. Neither the person nor the table is a printed component.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {jointPath,reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {stock} from '../../docs/objects/solids.mjs'
import {loadFlex} from '../../docs/objects/lookout-flex.mjs'
import {raster} from '../../docs/objects/orbit.mjs'
import {study} from '../../examples/fit/scene.mjs'

const read=path=>JSON.parse(readFileSync(path))
const {posture,step}=read(0)
const bramble=process.argv[2]==='bramble'
const crouch=process.argv[2]==='flick-flex'
const model=await loadFlex(process.argv[2]||'lookout-flex',id=>read('docs/objects/'+id+'.json'))
const centre=posture.centre
const approach=jointPath(posture.approach),tilt=jointPath(posture.tilt),draw=jointPath(posture.draw)
const brace=reach('l',posture.left,centre)
const desk=stock()
desk.block(-450,450,-80,225,-25,0)
const table={name:'Table',mesh:desk.finish(),color:'#c7c3b4'}
const left={name:'Brace',mesh:forearm(brace,220),color:'#e4b79b'}
const begin=7,acquire=11,raised=20,out=28,end=2*out,release=end-acquire
const ease=t=>t*t*(3-2*t)

function frame(at,miss=0){
  const t=Math.min(at,end-at)
  const open=ease(Math.min(1,Math.max(0,(acquire-t)/(acquire-begin))))
  const fingers=posture.fingers.slice()
  fingers[0]+=.09*open+miss
  fingers[1]+=.08*open
  fingers[4]-=.1*open
  fingers[6]-=.08*open
  const p=t<acquire?0:t<=raised?ease((t-acquire)/(raised-acquire)):1+ease((t-raised)/(out-raised))
  const wrist=t<begin?approach(ease(1-t/begin)):p<=1?tilt(p):draw(p-1)
  const h=reach('r',[...wrist,...fingers],centre)
  const {parts}=model.pose({page:'remove',at:1+p})
  parts.push(left,{name:'Pinch',mesh:forearm(h,220),color:'#dbab90'},table)
  return {at,parts,hands:{Brace:brace,Pinch:h}}
}

function pads(isStem){
  return ['thumb','index'].map((digit,i)=>{
    const sign=i?1:-1
    return {digit,palmar:4,alignment:.7,gap:.26,region:([x,y,z],n)=>
      sign*n[1]<-.8&&sign*y>(isStem?9:crouch?15:14)&&(isStem?
        x>42&&x<57&&z>29&&z<41:crouch?x> -23&&x< -18&&z>15&&z<19:
        x> -22&&x< -16&&(bramble?z>19&&z<26:z>16&&z<21))}
  })
}
const spec={label:'Key',actor:'Pinch',object:'Stem',followers:['Lower','Middle','Tip'],
  reference:model.pose().parts[1].mesh,frame,start:0,acquire,release,end,
  neighbourGap:.65,travelError:.025,opposition:-.85,pads:pads(true),
  support:{actor:'Brace',object:'Body',opposition:-.78,travelError:.001,pads:pads(false)}}

function check(miss,slip=0){
  const tick=study(step).action({...spec,start:acquire,frame:null})
  tick(frame(acquire,miss))
  const next=frame(acquire+1,miss)
  next.parts[1].shift=[-slip,0,0]
  tick(next)
}
if(centre[2]===260){
  check(0)
  assert.throws(()=>check(.03),/thumb missing contact/)
  assert.throws(()=>check(-.025),/Pinch against Stem/)
  assert.throws(()=>check(0,.06),/relative travel/)
}
const review=study(step)
const tick=review.action(spec)
for(let i=0;i<=end;i++){
  const pose=frame(i)
  tick(pose)
  if(i%5===0)console.error('Checked',i)
}
const result=review.finish()
if(centre[2]===260){
  const dir=bramble?'model/squirrel_bramble/notes/':'model/squirrel_lookout_flex/notes/'
  const sharp=createRequire(import.meta.url)('sharp')
  for(const [name,at,reverse] of [['approach',0],['pinch',acquire],['lift',raised,true],
    ['out',out],['far',out,true],['release',end,true]]){
    const target=[12,0,50],span=355,w=650,h=394
    const pixels=Buffer.from(raster(frame(at).parts,2*w,2*h,reverse?[-.25,1,.48]:[.25,-1,.72],{target,span}))
    await sharp(pixels,{raw:{width:2*w,height:2*h,channels:4}}).flatten({background:'#f7f4ec'})
      .resize(w,h).webp({quality:90}).toFile(dir+(crouch?'flick/':'')+name+'.webp')
  }
}
process.stdout.write(JSON.stringify(result))
