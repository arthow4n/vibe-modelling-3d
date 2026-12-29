// Grip fit after retrieval. The transition from the pickup poses to a
// reading grip is not modelled. Start from the MyoSim posture in pocket-use,
// reposition the wrist for each axis and open the fingers around the arch.
import {hand,rotate,product,add} from './myohand.mjs'
import {centre,turn,rad,spanLimit} from './three-model.mjs'

const basis=[[-.375297517,.805594499,-.458442228],[-.542590727,-.591936557,-.595991959],
  [-.751496558,.0250722,.659260425]]
const relaxed=[.203506535,.038575471,.14164875,-.205237573,-.003393944,-.293553711,-.042038497,
  .498,.173520719,.259203877,.018753022,.70,-.03,.24,.08,
  .824,-.147563922,.106331096,.011191826,.747,-.253799,.138539141,.056495637]
const layout={
  bow:{wrist:[-107.298,-80.042,-17.682],tune:{}},
  glide:{wrist:[-105.748,-79.242,-17.682],tune:{7:-.03}},
  span:{wrist:[-110.848,-83.942,-25.582],yaw:11,tilt:-4,
    tune:{4:-.01,7:-.122,8:.087,11:.148,12:.046,13:-.223,14:-.057,15:.008,16:-.04,17:-.024}}
}
export function grip(type,progress=0,mirror=false,close={}){
  const {wrist,yaw=0,tilt=0,tune}=layout[type]
  const q=relaxed.slice()
  for(const [k,v] of Object.entries(tune))q[k]+=v
  for(const [k,v] of Object.entries(close))q[k]+=v
  q[4]+=.034*Math.sin(progress*Math.PI)
  const lean=yaw-32*progress
  const origin=add(centre(type),turn(wrist,lean))
  const rot=product(rotate([0,0,1],lean*rad),product(rotate([0,1,0],tilt*rad),basis))
  const reflect=([x,y,z])=>[-x,y,z]
  const [a,b,c]=rot.map(reflect)
  const handPose=mirror?hand('l',q,[a,b,c.map(x=>-x)],reflect(origin)):hand('r',q,rot,origin)
  const angle=(mirror?-1:1)*(-80+lean)
  const state=type==='span'?{angle,usb:spanLimit,camera:spanLimit}:{angle,fold:95}
  return {state,handPose}
}

// Separate, thumb-free bearing pose. Changes from the loose posture,
// radians, stopped just before each actual WebXR digit would cross a
// printed triangle. Span's little finger closes at its PIP joint.
export const closed={
  bow:{7:.03930008,11:-.06371526,15:.05154586,19:.08782382},
  glide:{7:.06490477,11:-.04255882,15:.05154586,19:.08782382},
  span:{7:-.12531788,9:.35,10:.1575,11:-.04635713,15:.0092870,17:.024,21:.10330957}
}

// In the second pose the index moves off the carrier onto the back.
// A little more curl puts the small finger closer to the centre line.
export function braced(type){
  if(type==='span')return closed[type]
  return {...closed[type],7:type==='bow'?-.01237888:.01762112,8:.05,9:.10,
    19:-.27948322,21:.65,22:.325}
}
