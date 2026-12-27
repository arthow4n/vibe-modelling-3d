// Run from the repository root with node model/sink_kit/hand-check.mjs
import {hand,flexor} from '../../docs/objects/myohand.mjs'
import {landmarks} from '../../docs/objects/palm.mjs'
import {palmSection} from '../../docs/objects/sections.mjs'
import {dot,subtract,checkSolid} from '../../docs/objects/solids.mjs'
import {skins,cutFaces,poses,collisions} from '../../docs/objects/sink-grip.mjs'
import {kit,hood,rack,squeeze,roofGrip} from '../../docs/objects/sink-kit.mjs'
import {selfClear,between,meshIndex,encloses,crossings} from '../../examples/fit/hand-clearance.mjs'

// A cross-check against the two MuJoCo distances in the first run in
// model/dental_travel_case/notes/grip_human/study.json (independent of this tray).
const reference = [
  [-0.14797770632750262,0.2811200846440701,-0.32673551518447086,0.37822566315287687,1.5460121868828203,0.00806012882091337,0.9622631740254619,0.8063660514854699,0.7600649156512614,-0.035229607692949694,0.9136174908623237,1.1451845735231079,1.0452583861945637,-0.009195084818259324,1.270095407851735,0.8681050956193138,1.4220091073483117,-0.023292288812090566,1.479990106445302,0.6945076674182199],
  [-0.1533220046914992,0.29080275802409583,0.033853302845669446,0.42352521091119677,1.3132419942422147,0.18797250023519016,0.9722818994558206,0.7912648601007031,1.2164222686071726,0.03486675673750495,1.3583258939198262,0.8024550565307911,0.7497139807085582,-0.05389062261819382,1.4750489685799455,1.133126106942699,1.1735834995069416,-0.2174562759776568,1.427976669942326,0.19786754396277184]
]
for (const [i,q] of reference.entries()) {
  const h=hand(i?'l':'r',[0,0,0,...q])
  const a=flexor(h,0), b=flexor(h,1)
  const distance=Math.hypot(...subtract(a.point,b.point))
  const angle=Math.acos(dot(a.n,b.n))*180/Math.PI
  if (Math.abs(distance-[34.32747402,29.21479022][i])>1e-6 ||
      Math.abs(angle-[106.94113349,114.21661105][i])>1e-6) throw Error('Hand reference')
}

function targets(k,stroke=0,slide=0) {
 const a=squeeze(k,stroke),g=roofGrip(k)
 return {
 left:[{p:[a.delta,a.loadY-slide,k.zone],n:[Math.cos(a.angle),Math.sin(a.angle),0]},
       {p:[k.palm,k.brace-slide,k.zone],n:[-1,0,0]}],
 right:[{p:[k.rearX,g.y,g.z],n:[0,g.ny,-g.nz]},
     {p:[k.rearX,k.D-slide,19.85],n:[0,-1,0]}]}
}

const parts=[hood(kit),rack(kit)]
const meshes=parts.map(meshIndex)
const goals = targets(kit)
const hands = poses.map(s => hand(s.side,s.q,s.R,s.wrist))
if (between(...hands)<=0 || crossings(...skins).length) throw Error('Hands overlap')

for (const [i,h] of hands.entries()) {
  if (Math.min(...selfClear(h))<.2) throw Error('Check finger pairs')
  const outer=skins[i]
  checkSolid(outer)
  if (crossings(outer).length) throw Error('Fold through skin')
  const outside=landmarks(h).filter(site=>!encloses(outer,site.point))
  if (outside.length) throw Error('Exposed muscle or tendon landmark')
  const cut=parts.flatMap(part=>crossings(outer,part).map(hit=>hit.i))
  const ids=[...new Set(cut)].sort((a,b)=>a-b)
  console.log(h.side,'Cut skin triangles',JSON.stringify(ids))
  if (ids.join()!==cutFaces[i].join()) throw Error('Update the marked skin')
  const digits=goals[i?'right':'left'].map(({p,n},j) => {
    const f=flexor(h,j)
    return {miss:Math.hypot(...subtract(p,f.point)),degrees:Math.acos(dot(n,f.n))*180/Math.PI}
  })
  console.log(h.side,'Contact errors in mm and degrees',digits)
  const blocked=[]
  for (const shape of h.shapes) {
    for (const [j,distance] of meshes.entries()) {
      const hit=distance(shape,.5)
      if (hit.gap<0 && !hit.conservative) {
        blocked.push(shape.i)
        console.log(shape.name,j?'tray':'cover',hit.gap.toFixed(3),'mm at',hit.v)
      }
    }
  }
  if ([...new Set(blocked)].join()!==collisions[i].join()) throw Error('Update the highlighted grip')
  if (!i && digits[1].miss.toFixed(1)!=='9.1') throw Error('Left target changed')
}

const depths=[195,214.3,232].map(x=>palmSection(skins[1],parts[0],x,96.25).span)
console.log('Vertical overlap with the rear rim (mm)',depths)
if (depths.map(x=>x.toFixed(1)).join()!=='0.0,8.6,0.0') throw Error('Check the palm section')
