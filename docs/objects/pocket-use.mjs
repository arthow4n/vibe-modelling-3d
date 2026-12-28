// Rear coordinates in mm, camera at +Y. The case back is Z=0.
// The same prescribed poses drive the review and the finger checks.
import {add,apply,hand,flexor,product,rotate} from './myohand.mjs'
import {subtract} from './solids.mjs'

const rad=Math.PI/180
const yaw=a=>rotate([0,0,1],a*rad), tilt=a=>rotate([1,0,0],a*rad)
export const hinge=[0,0,2.30], axis=[0,-21,0]
export const map=(m,fn)=>({points:m.points.map(fn),faces:m.faces})

export function locate({angle=0,fold=0,lift=0},name){
  const turn=yaw(angle), roll=tilt(fold), origin=add(axis,[0,0,-3.04+lift])
  if(name==='sheet')return p=>add(p,[0,axis[1],-3.4])
  if(!['disk','band','pin'].includes(name))return p=>p
  if(name==='band'){
    return p=>add(origin,apply(turn,add(hinge,apply(roll,subtract(p,hinge)))))
  }
  return p=>add(origin,apply(turn,p))
}

// The wrist enters from the USB edge. No hand supports the screen.
// Each row gives the imposed loop angle and longitudinal distance of
// the distal middle-finger capsule tip from the phone's transverse axis.
const reach=[0,0,0,.2,-.25,-.2,0, .20,.13,.15,.07, .32,.02,.20,.09, .11,-.13,.09,.08, 0,-.16,.045,.045]
const curl=[0,0,0,.4,-.47,.15,0, .13,.13,.15,.07, .27,.02,.26,.23, .03,-.13,.09,.08, 0,-.16,.005,.01]
// Two examples, not a contact solver. Over the hinge into the open
// middle when level, and directly under a curve already partly raised.
// Each row gives the angle and distances from the centre and the back.
const flat=[
  [0,60,8.45],[0,38,8.45],[0,19,8.4],[0,9,8.35],[0,2.1,5.6],
  [0,0,4.14],[0,-6.84,4.14],[5,-2.10,4.14],[10,-2.5,4.14],[15,-1.7,4.14],
  [20,-2.45,4.14],[25,-4.2,4.69],[30,-6,5.24],[35,-7.6,5.79],[40,-8,6.34],
  [45,-8,6.89],[50,-7.5,7.44],[55,-6,7.99],[60,-4,8.54],[65,-2,9.09]
]
const part=[
  [20,60,8.45],[20,45,8.45],[20,36,8.45],[20,32,8.45],[20,29,8.45],
  [20,27,8.45],[20,25,8.45],[23,24.5,8.62],[26,23.5,8.89],[29,22,9.16],
  [32,20,9.43],[35,17,9.7],[40,13,10.15],[45,9,10.60],[50,4,11.05],
  [55,1,11.5],[60,-2.5,11.95],[65,-6,12.4],[70,-9,12.85],[75,-12,13.3]
]
export const last=flat.length-1
export function pickup(step,diagonal=0,raised=false){
  const [fold,y,z]=(raised?part:flat)[step]
  const t=Math.max(0,Math.min(1,(fold-20)/45))
  const joints=reach.map((v,k)=>v+(curl[k]-v)*t)
  const extend=raised?0:Math.min(1,Math.max(0,(step-3)/2),Math.max(0,(10-step)/3))
  joints[3]+=.20*extend
  joints[4]-=.22*extend
  joints[5]+=.35*extend
  joints[13]-=.08*extend
  joints[14]-=.07*extend
  const R=product(yaw(180+diagonal),tilt(4-12*t-4*extend))
  const retract=raised?Math.min(3.1,Math.max(0,(step-8)*.55)):Math.min(1.35,Math.max(0,(step-8)*.51))
  const target=add(axis,apply(yaw(diagonal),[0,(raised?-13:13)-y-retract,z]))
  const wrist=subtract(target,flexor(hand('r',joints,R),2).b)
  return {angle:diagonal+(raised?180:0),fold,grip:hand('r',joints,R,wrist)}
}

// Curl the middle finger around the hinge and bring the other three
// pads to the back. The phone and keys stay put when mirroring the grip.
const wrist=[-106.896414957,-79.605575952,-21.082210355]
const R=[[-.375297517,.805594499,-.458442228],[-.542590727,-.591936557,-.595991959],[-.751496558,.0250722,.659260425]]
const hold=[.203506535,.038575471,.14164875,-.205237573,-.003393944,-.293553711,-.042038497,
  .498,.173520719,.259203877,.018753022,.70,-.04,.24,.30,
  .824,-.147563922,.106331096,.011191826,.747,-.253799,.138539141,.056495637]
export function reading(mirror=false,photo=0){
  // Turn the hand around the common pivot. The phone stays put.
  const roll=yaw(-40*photo), basis=product(roll,R)
  const origin=add(axis,apply(roll,wrist))
  const angle=100-40*photo,fold=95
  const joints=hold.slice()
  joints[4]+=.034*Math.sin(photo*Math.PI) // Thumb clears the screen rim while turning.
  if(!mirror)return {angle,fold,grip:hand('r',joints,basis,origin)}
  const reflect=([i,j,k])=>[-i,j,k]
  const [a,b,c]=basis.map(reflect)
  return {angle:-angle,fold,grip:hand('l',joints,[a,b,c.map(t=>-t)],reflect(origin))}
}
