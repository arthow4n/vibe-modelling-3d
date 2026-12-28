// Rear coordinates in mm, camera at +Y. The case back is Z=0.
// The same prescribed poses drive the review and the finger checks.
import {add,apply,hand,flexor,product,rotate} from './myohand.mjs'
import {subtract} from './solids.mjs'

const rad=Math.PI/180
const yaw=a=>rotate([0,0,1],a*rad), tilt=a=>rotate([1,0,0],a*rad)
export const hinge=[0,-6.7,2.30], pivot=[0,25.3,2.30], axis=[0,-25,0]
export const map=(m,fn)=>({points:m.points.map(fn),faces:m.faces})

export function locate({angle=0,fold=0,lift=0,press=0},name){
  const turn=yaw(angle), roll=tilt(fold), origin=add(axis,[0,0,-3.04+lift])
  if(name==='sheet')return p=>add(p,[0,axis[1],-3.4])
  if(!['disk','band','pin','rocker','axle'].includes(name))return p=>p
  if(name==='rocker'){
    const swing=tilt(-press)
    return p=>add(origin,apply(turn,add(pivot,apply(swing,subtract(p,pivot)))))
  }
  if(name==='band'){
    return p=>add(origin,apply(turn,add(hinge,apply(roll,subtract(p,hinge)))))
  }
  return p=>add(origin,apply(turn,p))
}

// The wrist enters from the USB edge. No hand supports the screen.
const reach=[0,0,0,.2,-.25,-.2,0, .20,.13,.15,.07, .32,.02,.20,.09, .11,-.13,.09,.08, 0,-.16,.045,.045]
const curl=[0,0,0,.4,-.47,.15,0, .13,.13,.15,.07, .27,.02,.26,.23, .03,-.13,.09,.08, 0,-.16,.005,.01]
// Contact between the toe of the rocker and the underside of the
// straight ring leg. Rotate the toe into the ring frame and solve for
// its height of -0.30 relative to the hinge. Both pin centres nominal.
export function drive(fold){
  const k=fold*rad
  return (Math.asin((32*Math.sin(k)-.30)/Math.hypot(26.5,.30))
    +Math.atan2(.30,26.5)-k)/rad
}
// Rows give distance towards USB from the bearing, pad centre height,
// ring angle and optional rocker angle after the finger takes over.
// Fixed height through the press, then follow the paddle and turn up
// under the raised curve. The other start skips the press altogether.
const path=[
  [64,7.46,0],[54,7.46,0],[45,7.46,0],[39,7.46,0],[36,7.46,0],[34,7.46,0],
  [33.321,7.46,0],[33.29,7.46,1],[33.245,7.46,2.5],[33.163,7.46,5],
  [32.979,7.46,10],[32.763,7.46,15],[32.491,7.46,20],[32.137,7.46,25],
  [31.94,7.46,27],[30,7.71,27],[28,7.94,27],[27,8.05,27],
  [26.5,8.10,27.6,6.1],[26,8.15,28.8,6],[25.5,8.19,30.1,5],[25,8.22,31.3,4],
  [24.5,8.23,32.4,3],[24,8.23,33.6,2],[23.5,8.21,34.7,1],[23,8.15,35.7,0],
  [22,8.35,37.3,0],[21,8.50,38.7,0],[20,8.65,39.6,0],[18,8.95,41.1,0],
  [15,9.40,43.9,0],[12,9.85,46.8,0],[9,10.30,50,0],[6,10.75,54,0],
  [3,11.20,59.3,0],[0,11.65,65,0],[-3,12.10,71.3,0],[-5,12.40,75.5,0]
]
export const last=path.length-1
export function pickup(step,diagonal=0,raised=false){
  const [y,z,a,motion]=path[step]
  const fold=raised?Math.max(28,a):a
  const press=motion??drive(a)
  const t=Math.max(0,Math.min(1,(24-y)/28))
  const joints=reach.map((v,k)=>v+(curl[k]-v)*t)
  joints[13]-=.13*(1-t)
  joints[14]-=.08*(1-t)
  const R=product(yaw(180+diagonal),tilt(4-12*t-9*(1-t)))
  const target=add(axis,apply(yaw(diagonal),[0,-y,z]))
  const wrist=subtract(target,flexor(hand('r',joints,R),2).b)
  return {angle:diagonal+180,fold,press,grip:hand('r',joints,R,wrist)}
}

// Curl the middle finger around the hinge and bring the other three
// pads to the back. The phone and keys stay put when mirroring the grip.
const wrist=[-106.896414957,-79.605575952,-21.082210355]
const R=[[-.375297517,.805594499,-.458442228],[-.542590727,-.591936557,-.595991959],[-.751496558,.0250722,.659260425]]
const hold=[.203506535,.038575471,.14164875,-.205237573,-.003393944,-.293553711,-.042038497,
  .498,.173520719,.259203877,.018753022,.70,-.04,.24,.14,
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
