// Alternate entries. A diagonal reach meets the bow and straightens as
// the pad pushes. Carry the subsequent full-arm stroke on from that point.
import assert from 'node:assert/strict'
import {forearm} from '../../docs/objects/palm.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {compare} from '../pixel_arc/touch.mjs'
import {approach} from '../pixel_three/sweep.mjs'
import * as grip from './engage.mjs'

const surface=p=>forearm(reaching(p),144)
const {review,data,load,above,entries}=grip
const fixed=entries(0).filter(p=>p.key!=='ring')

function trace(heading){
  let count=0,minDrive=Infinity,largestStep=0,last
  function check(p,ring){
    const skin=surface(p)
    for(const {key,index} of [...fixed,ring])
      assert(!index.against(skin).length,heading+'° at '+p.a+'° crosses '+key)
    if(last)largestStep=Math.max(largestStep,Math.hypot(p.x-last.x,p.y-last.y,p.z-last.z))
    last=p
    count++
  }
  for(let a=0;a<=15;a++){
    const head=heading*(15-a)/15
    const t=head*Math.PI/180,u=-Math.sin(t),v=Math.cos(t)
    const start=load(a).p
    const p={...start,head,x:start.x-u*40,y:start.y-v*40}
    const ring=entries(a).find(p=>p.key==='ring')
    const hit=approach(surface(p),[u,v,0])(ring.mesh)
    assert(hit.point)
    const [,y,z]=hit.point,[,fy,fz]=hit.force
    const drive=(z-data.pivot[2])*fy-(y-data.pivot[1])*fz
    minDrive=Math.min(minDrive,drive)
    p.x+=u*(hit.travel-.0005)
    p.y+=v*(hit.travel-.0005)
    if(!a)for(let d=40;d>0;d--){
      const q={...p,x:p.x-u*d,y:p.y-v*d}
      q.z=Math.max(Math.min(5.6,p.z+d*.4),above(q)+.12)
      check(q,ring)
    }
    check(p,ring)
    if(a===15)assert(Math.hypot(p.x-start.x,p.y-start.y,p.z-start.z)<1e-5)
  }
  assert(minDrive>0)
  return {heading,count,minDrive,largestStep}
}

const straight=compare(grip),inclined=compare(grip,8)
const diagonals=[-15,15].map(trace)
console.log(JSON.stringify({straight,inclined:inclined.rigid,diagonals}))
