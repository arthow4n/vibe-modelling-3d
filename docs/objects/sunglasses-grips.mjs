// The two hands share a shoulder reference throughout. The case is held
// off the table, in front of the torso. See model/sunglasses_wrap/notes/grip.md.
import {jointPath,reach} from './myoarm.mjs'
import {angles,travel} from './sunglasses-motion.mjs'
import * as pose from './sunglasses-reaches.mjs'

const mix=(from,to,t)=>from.map((x,j)=>x+(to[j]-x)*t)
const right=(kind,q)=>reach('r',q,pose[kind+'Centre'])
const lifts={slide:jointPath(pose.slideLift),wrap:jointPath(pose.wrapLift)}

export function support(kind){
  return reach('l',pose[kind+'Rest'],pose[kind+'Centre'])
}

export function pickup(kind,gap,z){
  const fingers=mix(pose[kind+'Pinch'],pose[kind+'Reach'],gap)
  return right(kind,[...lifts[kind](z/80),...fingers])
}

// Approach or withdraw at a stop. A single terminal pose can't serve both
// ends of the travel. In particular lift off the upright tab past the thumb.
function handle(kind,path,end,free){
  return (t,away=0)=>{
    if(away&&t!==0&&t!==end)throw Error('Release during cover travel')
    return right(kind,mix(path(t),free[t===0?0:1],away))
  }
}

function slide(rows,digits,free){
  const arm=jointPath(rows)
  return handle('slide',t=>[...arm(t/travel),...digits],travel,free)
}

function wrap(rows,free){
  const front=jointPath(rows.slice(0,33)),rear=jointPath(rows.slice(32))
  return handle('wrap',t=>{
    const [back,bend]=angles(t)
    const turn=180-back-bend
    return turn<=64?front(turn/64):rear((turn-64)/116)
  },1,free)
}

const groove=slide(pose.pushRows,pose.pushDigits,pose.pushAway)
const edge=slide(pose.edgeRows,pose.edgeDigits,pose.pushAway)
const regrip=jointPath(pose.transfer)
export const change=72
export function push(t,away=0,transfer=0){
  if(t===change)return right('slide',regrip(transfer))
  return (t<change?groove:edge)(t,away)
}
export const close=slide(pose.closeRows,pose.closeDigits,pose.closeAway)
export const peel=wrap(pose.peelRows,pose.peelAway)
export const press=wrap(pose.pressRows,pose.pressAway)

// Keep both sides of a grip change in one body frame. The loop stands
// above the glasses so the wrist comes forward before descending.
const toRim=jointPath(pose.toRim),toLoop=jointPath(pose.toLoop)
export function transfer(kind,taking,from,to,u){
  if(u===0)return from
  if(u===1)return to
  const t=u*u*(3-2*u)
  const q=mix(from.arm.q,to.arm.q,t)
  if(kind==='wrap')q.splice(0,7,...(taking?toRim:toLoop)(t))
  else if(!taking){
    // The middle finger needs room beside the ring finger as it uncurls.
    const spread=Math.sin(Math.PI*t)*Math.PI/180
    q[12]+=2*spread
    q[16]+=5*spread
    q[20]-=4*spread
    q[24]-=4*spread
  }
  return right(kind,q)
}
