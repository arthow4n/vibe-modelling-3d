// Inverse contact for a single step. Drive is the work delivered at the
// measured normal per radian (hoops), or per mm of rise (arch), per N.
import {subtract,unit} from '../../docs/objects/solids.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {add,mul} from '../../docs/objects/myohand.mjs'
import {cam,centre,hinge,ridge,turn,rad} from '../../docs/objects/three-model.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {approach} from './sweep.mjs'
import {designs} from './objects.mjs'

export const surface=state=>forearm(reaching(state),144)
export const target=type=>type==='span'?'roller':'ring'
export const numbers=a=>a.map(v=>+v.toFixed(3))
export function work(type,state,hit){
  const {angle=0,fold=0,usb=0,camera=0}=state
  if(!hit.point)return {drive:-Infinity}
  const [fx,fy,fz]=turn(hit.force,-angle)
  const local=turn(subtract(hit.point,centre(type)),-angle)
  const twist=local[0]*fy-local[1]*fx
  if(type==='span'){
    const {gain}=ridge(usb,camera)
    const near=fz+fy/gain,far=fz-fy/gain
    return {drive:state.second?far:near,twist,near,far}
  }
  const {s,rate}=type==='glide'?cam(fold):{s:0,rate:0}
  const [,y,z]=subtract(local,add(hinge(type),[0,s,0]))
  const direct=z*fy-y*fz
  return {drive:direct+rate*fy,direct,twist}
}

// Slide the complete hand to the first surface hit in the requested
// direction. Hold 0.0005 mm short to avoid a numerical skin crossing.
export function meet(type,state,direction=[0,1,0]){
  const dir=unit(direction),body=designs[type].item(target(type),state).mesh
  const hit=approach(surface(state),dir)(body)
  if(!hit.point)return null
  const {x=0,y=0,z=0}=state
  const [u,v,w]=add([x,y,z],mul(dir,hit.travel-.0005))
  const pose={...state,x:u,y:v,z:w}
  return {state:pose,hit,...work(type,pose,hit)}
}

const backgrounds=new Map()
export function deck(type,angle=0){
  const k=type+angle
  if(!backgrounds.has(k)){
    const o=designs[type]
    backgrounds.set(k, ['shell','shield','hub',...(type==='glide'?['rest']:[])]
      .map(n=>o.item(n,{angle})))
  }
  return backgrounds.get(k)
}
export function above(type,state){
  const down=approach(surface({...state,z:0}),[0,0,-1])
  let best={z:-Infinity}
  for(const {key,mesh} of deck(type,state.angle)){
    const {point,travel}=down(mesh)
    if(-travel>best.z)best={key,point,z:-travel}
  }
  return best
}
