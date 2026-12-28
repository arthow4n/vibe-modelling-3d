// Rear coordinates in mm, camera at +Y. The case back is Z=0.
// The same prescribed poses drive the review and the finger checks.
import {add,apply,hand,flexor,product,rotate} from './myohand.mjs'
import {subtract} from './solids.mjs'

const rad=Math.PI/180
const yaw=a=>rotate([0,0,1],a*rad), tilt=a=>rotate([1,0,0],a*rad)
export const hinge=[0,-12,8.8], axis=[0,-19,0]
export const map=(m,fn)=>({points:m.points.map(fn),faces:m.faces})

export function locate({angle=180,fold=5.85,lift=0,pinUp=0},name){
  const turn=yaw(angle), roll=tilt(fold), origin=add(axis,[0,0,-3.04+lift])
  if(name==='sheet')return p=>add(p,[0,-19,-3.4])
  if(!['disk','band','shoe'].includes(name))return p=>p
  if(name==='band'){
    const axle=add(hinge,[0,0,pinUp])
    return p=>add(origin,apply(turn,add(axle,apply(roll,subtract(p,hinge)))))
  }
  return p=>add(origin,apply(turn,p))
}

// The wrist enters from the USB edge. No hand supports the screen.
// Each row gives the imposed loop angle and longitudinal distance of
// the distal middle-finger capsule tip from the phone's transverse axis.
const reach=[0,0,0,.2,-.25,-.2,0, .20,.13,.15,.07, .32,.02,.20,.09, .11,-.13,.09,.08, .02,-.16,.045,.045]
const curl=[0,0,0,.4,-.47,.15,0, .13,.13,.15,.07, .27,.02,.26,.23, .03,-.13,.09,.08, 0,-.16,.005,.01]
const path=[
  [5.85,65,65],[5.85,56,56],[5.85,50.39,49.83],[8,50.16,49.61],[11,49.72,49.22],
  [14,47.42,47.57],[17,43.72,43.38],[20,39.74,40.22],[23,36.46,36.46],[26,33.71,33.66],
  [30,31.11,31.24],[35,28.36,28.46],[40,25.66,26.08],[45,22.64,23.39],[50,19.80,20.77],
  [55,16.92,18.27],[60,14.08,15.78],[65,11.36,13.41],[70,8.88,11.19],[73,7.50,9.96]
]
export const last=path.length-1
// The third column follows the opening when it starts 24° across
// the approach. Let the finger move sideways by 8 mm as it curls.
export function pickup(step,diagonal=0,offset=false){
  const [fold,y,across]=path[step]
  const t=Math.max(0,(fold-26)/47)
  const joints=reach.map((v,k)=>v+(curl[k]-v)*t)
  const R=product(yaw(180+diagonal),tilt(2-10*t))
  const tip=offset?[3-8*t,19-across,7.04+10.5*t]:[0,19-y,7.04+10.5*t]
  const target=add(axis,apply(yaw(diagonal),tip))
  const wrist=subtract(target,flexor(hand('r',joints,R),2).b)
  return {angle:180+diagonal+(offset?24:0),fold,grip:hand('r',joints,R,wrist)}
}

// Hinge closest to the wrist. The pad has to ride over the axle, then
// drop into the well before sliding beneath the inside of the far arc.
// The final pose is threaded by 55°. A straight pass at Z=7.04 blocks.
const over=[
  [5.85,60,7.04,2],[5.85,45,11.8,2],[5.85,38,15.2,2],[5.85,31,15.2,2],
  [5.85,24,13.4,2],[5.85,18,8.5,2],[5.85,14,7.04,2],[5.85,11.1,7.04,2],
  [11,11.1,7.04,2],[14,10.1,7.04,2],[17,7.6,7.04,2],[20,5,7.04,2],
  [23,2.25,7.04,2],[26,1.3,7.5,0],[30,.8,8.35,-4],[35,0,9.3,-7],
  [40,0,9.7,-7],[45,0,10.05,-7],[50,0,10.4,-7],[55,0,10.7,-7]
]
export function hingeFirst(step){
  const [fold,y,z,pitch]=over[step]
  const t=Math.max(0,(fold-23)/50)
  const joints=reach.map((v,k)=>v+(curl[k]-v)*t)
  const R=product(yaw(180),tilt(pitch))
  const wrist=subtract([0,-y,z],flexor(hand('r',joints,R),2).b)
  return {angle:0,fold,grip:hand('r',joints,R,wrist)}
}

// Curl the middle finger around the hinge and bring the other three
// pads to the back. The phone and keys stay put when mirroring the grip.
const wrist=[-97.896414957,-93.605575952,-21.082210355]
const R=[[-.375297517,.805594499,-.458442228],[-.542590727,-.591936557,-.595991959],[-.751496558,.0250722,.659260425]]
const hold=[.203506535,.038575471,.14164875,-.205237573,-.003393944,-.293553711,-.042038497,
  .514,.173520719,.259203877,.018753022,.64,-.041,.29,.30,
  .8485,-.147563922,.106331096,.011191826,.747,-.253799,.138539141,.056495637]
export function reading(mirror=false){
  if(!mirror)return {angle:119,fold:67,grip:hand('r',hold,R,wrist)}
  const reflect=([i,j,k])=>[-i,j,k]
  const [a,b,c]=R.map(reflect)
  return {angle:-119,fold:67,grip:hand('l',hold,[a,b,c.map(t=>-t)],reflect(wrist))}
}
