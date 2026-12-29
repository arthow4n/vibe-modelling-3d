// The sampled handling check and the draggable poses use these same motions.
// Distances in mm. There is no inferred spring speed or user hand size.
import {clamp,slideAt,wrapAt,travel,angles} from './sunglasses-motion.mjs'
import {support,push,close,pickup,peel,press} from './sunglasses-grips.mjs'
import {forearm} from './palm.mjs'
import {rested} from './shades.mjs'

const glasses=rested()
const ratio=(p,a,b)=>clamp((p-a)/(b-a))
const digits=v=>Number(v.toFixed(1))+' mm'
const hand=(name,h,color)=>({name,mesh:forearm(h,215),color})
const rest={}

function stroke(slide,opening,at) {
  // Slow the slider near contact. Let the bar pass the ears of the
  // button before the cover rises. Watch the loop while pressing it home.
  const p=opening?at:100-at
  if(slide){
    const t=8*ratio(p,12,30)+(travel-16)*ratio(p,30,69)+8*ratio(p,69,87)
    const away=41*(ratio(p,12,0)+ratio(p,87,100))
    const right=(opening?push:close)(t,away)
    return {t,right,value:digits(t)+' open'}
  }
  const t=.07*ratio(p,12,32)+.33*ratio(p,32,55)+.6*ratio(p,67,92)
  const [back,front]=angles(t)
  const right=opening?
    (p<67?peel(t,30*ratio(p,12,0)+46*ratio(p,55,67)):null):
    press(t,33*(ratio(p,12,0)+ratio(p,92,100)))
  const value=back===90?Math.round(front)+'° front bend':Math.round(back)+'° rear bend'
  return {t,right,value}
}

export function position(kind,step,at) {
  const slide=kind==='slide',end=slide?travel:1
  if(step==='open'||step==='close')return stroke(slide,step==='open',at)
  if(step==='take'||step==='return'){
    const p=step==='take'?at:100-at
    const lift=80*ratio(p,40,100),reach=52*ratio(p,28,0)
    const right=pickup(kind,ratio(p,40,28),lift+reach)
    return {t:end,lift,right,value:p<28?'Reach':p<40?'Grip':digits(lift)+' up'}
  }
  return {t:step==='case'?0:end}
}

export function product(m,kind,step,at,{hands=true,plain=false}={}) {
  const slide=kind==='slide'
  const {t,lift=0,right,value}=position(kind,step,at)
  const parts=(slide?slideAt:wrapAt)(m,t,plain)
  if(step!=='empty')for(const p of glasses)parts.push({...p,shift:[0,0,lift]})
  if(hands&&value){
    rest[kind]??=hand('Support',support(kind),'#c78e68')
    parts.push(rest[kind])
    if(right)parts.push(hand('Right hand',right,'#ecba8c'))
  }
  return {parts,value}
}

export function original(m) {
  const part=(name,mesh,color='#aa8660')=>({name,mesh,color})
  return [part('E · base',m.oldBase),part('E · lid',m.oldLid),part('E · keeper',m.keeper)]
}
