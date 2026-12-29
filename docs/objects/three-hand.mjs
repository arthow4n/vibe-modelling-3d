// The same whole hand supplies both contact and the visible surface.
import {hand,rotate,product,apply,add} from './myohand.mjs'
import {flesh} from './palm.mjs'
import {vertices} from './webxr-hand.mjs'
import {rad} from './three-model.mjs'

const middle=vertices.map((v,i)=>{
  for(let k=3;k<v.length;k+=2)if(v[k]>=12&&v[k]<=14)return i
  return -1
}).filter(i=>i>=0)

// ext straightens the middle finger as it advances. curl flexes it to
// take hold. Neither the skin nor the bones change scale. All joints are
// in radians in q. head and tilt set forearm orientation. wrist flexes
// the hand relative to that forearm. The pose controls use degrees.
export function reaching({x=0,y=0,z=0,head=0,tilt=2,wrist=0,ext=0,curl=0,bend=8,fan=0,spread=0,bank=0,thumb,open=0,index=0,ring=0,little}={}){
  const q=[0,0,rad*wrist,...(thumb||[.2,-.25+.15*spread,-.2,0]),
    .205-.11*ext-.045*fan-open*rad+index,.143+.057*ext+.04*fan,.16+.45*index,.06+.2*index,
    .32-.065*ext+.03*curl-open*rad,.02,.07+.014*bend-.148*ext+.25*curl,
    .01+.011*bend-.098*ext+.17*curl,
    .095-.06*ext-.04*fan-open*rad*.61+ring,-.046-.006*ext-.035*fan,.10+.45*ring,.060+.2*ring,
    ...(little||[0,-.055-.09*ext-.035*fan-.112*spread,.03,.015])]
  const R=product(rotate([0,1,0],-rad*bank),
    product(rotate([0,0,1],Math.PI),rotate([1,0,0],rad*tilt)))
  const neutral=hand('r',q,R)
  const skin=flesh(neutral).points
  const forward=Math.max(...middle.map(i=>skin[i][1]))
  const low=Math.min(...middle.map(i=>skin[i][2]))
  // Place the distal joint on the chosen lane. Track the leading skin
  // and low pad, which need not belong to the same vertex.
  const A=rotate([0,0,1],head*rad)
  const grip=add([x,y,z],apply(A,[-neutral.P[19][0],-forward,-low]))
  return hand('r',q,product(A,R),grip)
}
