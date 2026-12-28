// Rear coordinates in mm, camera at +Y. The case back is Z=0.
// The review and the contact search use the same articulated surface.
import {add,apply,hand,flexor,product,rotate} from './myohand.mjs'
import {subtract} from './solids.mjs'

const rad=Math.PI/180
const yaw=a=>rotate([0,0,1],a*rad), tilt=a=>rotate([1,0,0],a*rad)
export const hinge=[0,-6.7,2.30], pivot=[0,19.8,1], axis=[0,-25,0]
export const map=(m,fn)=>({points:m.points.map(fn),faces:m.faces})

export function locate({angle=0,fold=0,lift=0,press=0},name){
  const turn=yaw(angle), roll=tilt(fold), origin=add(axis,[0,0,-3.04+lift])
  if(name==='sheet')return p=>add(p,[0,axis[1],-3.4])
  if(!['disk','band','pin','rocker','foot'].includes(name))return p=>p
  if(name==='rocker'){
    const swing=tilt(-press)
    return p=>add(origin,apply(turn,add(pivot,apply(swing,subtract(p,pivot)))))
  }
  if(name==='band'){
    return p=>add(origin,apply(turn,add(hinge,apply(roll,subtract(p,hinge)))))
  }
  return p=>add(origin,apply(turn,p))
}

// Move the entire hand along the case from the USB end. The wrist
// follows a point fixed in the distal bone. Only the original WebXR
// surface of the hand drives the mechanism (model/pixel_pocket/motion.mjs).
export function reach(y,z,x=1.55,tiltOffset=0){
  const t=Math.max(0,Math.min(1,(20-y)/25))
  const joints=[0,0,0, .2,-.25,-.2,0, .245,.09,.16,.06,
    .32,.02,.07+.10*t,.01+.09*t, .095,-.046,.10,.060, 0,-.055,.03,.015]
  const basis=product(yaw(180),tilt(2-2*t+tiltOffset))
  const origin=subtract(add(axis,[-x,-y,z]),flexor(hand('r',joints,basis),2).b)
  return hand('r',joints,basis,origin)
}

// The hand stays in the same lane. The swivel starts skew to it in
// the two oblique examples. Neither joint is steered to face the hand.
export const turns=[0,22,0,-22]
export function pickup(row,variant){
  const [y,z,press,fold,plateX,bandX]=row
  return {angle:180+turns[variant],grip:reach(y,z),fold,press,plateX,bandX}
}
export function align(p,degrees){
  return add(axis,apply(yaw(-degrees),subtract(p,axis)))
}

// Curl the middle finger around the hinge and bring the other three
// pads to the back. The phone and keys stay put when mirroring the grip.
const wrist=[-106.896414957,-79.605575952,-21.082210355]
const R=[[-.375297517,.805594499,-.458442228],[-.542590727,-.591936557,-.595991959],[-.751496558,.0250722,.659260425]]
const hold=[.203506535,.038575471,.14164875,-.205237573,-.003393944,-.293553711,-.042038497,
  .498,.173520719,.259203877,.018753022,.70,-.03,.24,.08,
  .824,-.147563922,.106331096,.011191826,.747,-.253799,.138539141,.056495637]
export function reading(mirror=false,photo=0){
  // Track the small hinge offset as the carrier turns.
  const roll=yaw(-32*photo), basis=product(roll,R)
  const origin=add(axis,add(apply(roll,wrist),apply(yaw(100-32*photo),[0,hinge[1],0])))
  const angle=100-32*photo,fold=95
  const joints=hold.slice()
  joints[4]+=.034*Math.sin(photo*Math.PI) // Thumb clears the screen rim while turning.
  if(!mirror)return {angle,fold,grip:hand('r',joints,basis,origin)}
  const reflect=([i,j,k])=>[-i,j,k]
  const [a,b,c]=basis.map(reflect)
  return {angle:-angle,fold,grip:hand('l',joints,[a,b,c.map(t=>-t)],reflect(origin))}
}
