// A returned ring can turn freely in the pocket. Try to move it back
// with the same hand, while the camera end still points down.
import {flesh,forearm} from '../../docs/objects/palm.mjs'
import {dot,subtract} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../pixel_three/sweep.mjs'
import {press,grasp,py,bearing,review,digit} from './pickup.mjs'

function encounter(parts,p){
  const h=grasp(p),pad=digit(flesh(h),'middle')
  const probe=approach(pad,[0,0,-1])
  const cam=parts.find(o=>o.key==='ring')
  const turn=parts.find(o=>o.key==='rotor')
  const sites=[cam,turn].map(({key,mesh})=>({key,...probe(mesh)}))
  const skin=sites.sort((a,b)=>a.travel-b.travel)[0]
  const rigid=[cam,turn].map(({key,mesh})=>({key,gap:inspectSurface(mesh).bound(h.shapes[15],5)}))
    .sort((a,b)=>a.gap-b.gap)[0]
  return {skin,rigid}
}

function trial(yaw,start){
  const parts=review.pose({page:'mount',at:yaw}).parts
  const original=encounter(parts,start.p)
  const u=Math.cos(yaw*Math.PI/180), v=Math.sin(yaw*Math.PI/180)
  // Follow the left pivot arch, from its position at 180 degrees
  // around the USB side. Align the old pad witness with its crown.
  const x=-19.7*u-(py-bearing)*v,y=bearing-19.7*v+(py-bearing)*u
  const [dx,dy]=start.contact.skin.point
  const pose={...start.p,x:start.p.x+x-dx,y:start.p.y+y-dy,z:0}
  const rotor=parts.find(o=>o.key==='rotor').mesh
  const face={...rotor,faces:rotor.faces.filter(f=>f.every(i=>{
    const [x,,z]=review.base.rotor.points[i]
    return x < -16 && z>2.4
  }))}
  const skin=approach(digit(flesh(grasp(pose)),'middle'),[0,0,-1])(face)
  const hand=grasp({...pose,z:.0002-skin.travel})
  const mesh=forearm(hand,144)
  const torque=dot(subtract(skin.point,[0,bearing,0]),[skin.force[1],-skin.force[0],0])
  const problems=[]
  let tip
  for(const {key,mesh:body} of parts){
    const solid=inspectSurface(body)
    const d=Math.min(...hand.shapes.map(s=>solid.bound(s,5)))
    const crosses=solid.against(mesh).length
    if(key==='rotor')tip=solid.bound(hand.shapes[15],5)
    if(d<0||crosses)problems.push({key,gap:d,crosses})
  }
  return {yaw,original,tip,torque,problems}
}

if(import.meta.main){
  const start=press(0)
  const rows=Array.from({length:91},(_,i)=>trial(180-2*i,start))
  const missed=rows.filter(r=>r.problems.length||Math.abs(r.tip)>.001)
  const worst=missed.slice().sort((a,b)=>a.tip-b.tip)[0]
  const flags=rows.filter(r=>Math.abs(r.original.skin.travel)>.001||
    Math.abs(r.original.rigid.gap)>.001||r.original.skin.key!=='ring'||r.original.rigid.key!=='ring')
  const failed=rows.filter(r=>r.problems.length)
  const mismatch=rows.filter(r=>Math.abs(r.tip)>.001)
  console.log(JSON.stringify({start:rows.at(-1),reversed:rows[0],worst,
    degrees:rows.map(r=>r.yaw),missed:missed.length,crossings:failed.length,
    disagreement:mismatch.length,straight_misses:flags.length,first_miss:flags.at(-1),
    contact_gaps:rows.map(r=>r.tip)},null,2))
}
