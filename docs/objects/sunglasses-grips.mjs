// Hand postures derived from sunglasses-hands.mjs. Joint axes and their
// limits come from MyoArm, rendered with the shared WebXR hand surface.
// These are prescribed placements, not a muscle simulation.
import {hand,rotate,euler,add,apply,product} from './myohand.mjs'
import {open,take} from './sunglasses-hands.mjs'
import {subtract} from './solids.mjs'
import {angles,roll} from './sunglasses-motion.mjs'

const left={"q":[-0.27531468,0.29158199,0.21880528,-0.5859173,0.63109472,-0.09146897,-0.4355644,0.03877553,-0.10564738,0.3001179,0.80249843,0.03635302,-0.20585147,0.38174715,0.33904256,0.09034839,-0.19619605,0.00803003,0.01266758,0.008,-0.14268016,0.008,0.008],"side":"l","wrist":[-60.78159029,-93.23993352,-49.66051724],"R":[[-0.68520946,0.37267033,0.62578335],[-0.46690767,-0.88417367,0.01530199],[0.55900376,-0.28169798,0.77984681]]}
const xyz=deg=>euler(deg.map(d=>d*Math.PI/180))
const unit=xyz([0,0,0])
const zero=[0,0,0]

export function place(h,R=unit,t=zero){
  const vector=v=>apply(R,v),move=v=>add(t,vector(v))
  const shapes=h.shapes.map(s=>s.a?{...s,a:move(s.a),b:move(s.b)}:
    {...s,c:move(s.c),R:product(R,s.R)})
  return {side:h.side,shapes,P:h.P.map(move),M:h.M.map(r=>product(R,r)),
          J:h.J.map(j=>({axis:vector(j.axis),pos:move(j.pos)}))}
}

export function support(kind,dx){
  const sliding=kind==='slide', q=left.q.slice()
  const delta=sliding?[0,.124,0,0]:[-.04261655,-.02262842,-.24132395,-.57787649]
  delta.forEach((v,i)=>q[3+i]+=v)
  return hand('l',q,left.R,add(left.wrist,[dx??(sliding?22:-12),0,-.55]))
}

export function pickup(kind,gap,z) {
  if(kind==='wrap')return place(take(-4*gap).upper,unit,[0,0,z])
  const h=take(-1.7*gap).upper
  const p=[25.5,-21.95,57.6],R=xyz([0,4,6.6])
  return place(h,R,subtract(add(p,[12,3.844,.75+z]),apply(R,p)))
}

export function push(t,up=0) {
  return place(open(56).local,xyz([4,3,15]),
               [-43.6163296,-21.8801839+t-up*.64,55.5822105+up])
}

export function close(t,up=0) {
  return place(take(-1.7).upper,xyz([7.8993279,8.8724569,-1.6976926]),
               [-31.6407538,96.0762421+t+up*.62,33.608903+up])
}

export function peel(t,away=0) {
  const d=angles(t),move=roll(...d).flap
  const rotateFlap=rotate([1,0,0],(d[0]+d[1]-180)*Math.PI/180)
  const R=xyz([88.8371062,-38.7660331,29.9345156])
  return place(open(24).local,product(rotateFlap,R),
               move([-24.35494448,2.26930387-away*.58,17.23036506-away]))
}

// Bear against the flat outside of the bar to fold the wrap back down.
export function press(t,away=0) {
  const d=angles(t),move=roll(...d).flap
  const rotateFlap=rotate([1,0,0],(d[0]+d[1]-180)*Math.PI/180)
  const R=xyz([121.0141492,.87039661,21.5598624])
  return place(open(16).local,product(rotateFlap,R),
               move([-46.0288501+away*.2,-64.5450793-away,53.48390545]))
}
