// A second opening stroke. Keep the two original fingertip representations
// together, with actual skin contact and no intrusion by the nail ellipsoid.
import assert from 'node:assert/strict'
import {replay} from '../pixel_arc/arms.mjs'
import {approach} from '../pixel_three/sweep.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import * as grip from './engage.mjs'

const middle=h=>h.shapes.filter(p=>p.name.includes('ph3_'))
const low=s=>s.a?Math.min(s.a[2],s.b[2])-s.r:
  s.c[2]-Math.hypot(...s.size.map((r,i)=>r*s.R[i][2]))

function path(heading){
  assert([-15,0,15].includes(heading))
  const rows=[]
  const {data,load,review}=grip
  let first,nail=5
  for(let a=0;a<=95;a++){
    const init=load(a).p
    // Let the middle and index fingers unbend, then roll the wrist.
    // The hand slides diagonally while the fingertips face the bow.
    const curl=Math.max(0,1-a/30),roll=Math.max(0,Math.min(1,(a-30)/20))
    const angle=heading*Math.max(0,1-a/15)*Math.PI/180
    const u=-Math.sin(angle),v=Math.cos(angle)
    const p={...init,tilt:8*(1-curl),bend:8+44*curl,bank:10*roll-20*curl,
      index:.35*curl,x:init.x-u*40,y:-57.5-v*40,z:0}
    const underside=Math.min(...middle(reaching(p)).map(low))
    p.z=Math.max(Math.max(1.40,init.z-1.6)-underside,init.z)+2*roll
    const bow=review.raised(a)
    const hit=approach(forearm(reaching(p),144),[u,v,0])(bow)
    assert(hit.point)
    const [x,y,z]=hit.point,[fx,fy,fz]=hit.force
    const drive=(z-data.pivot[2])*fy-(y-data.pivot[1])*fz
    p.x+=u*(hit.travel-.0002)
    p.y+=v*(hit.travel-.0002)
    const rigid=middle(reaching(p)).find(s=>s.size)
    const gap=inspectSurface(bow).bound(rigid,5)
    nail=Math.min(nail,gap)
    if(!a){
      first={point:hit.point,drive,twist:x*fy-(y-data.bearing)*fx,nailGap:gap}
      for(let d=40;d>0;d--)
        rows.push({phase:'reach',p:{...p,x:p.x-u*d,y:p.y-v*d,z:p.z+Math.min(5.5,.4*d)}})
    }
    rows.push({p,phase:'hook',hit,drive})
  }
  return {rows,first,nail,heading}
}

replay({...grip,path},'model/pixel_bridge/notes/bent-')
