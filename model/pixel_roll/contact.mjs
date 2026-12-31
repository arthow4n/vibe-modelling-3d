// Sections through the witnesses in drift.json. These static drawings show
// why the same prescribed first touch cannot work in the reversed position.
import assert from 'node:assert/strict'
import {writeFileSync,readFileSync} from 'node:fs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {flesh} from '../../docs/objects/palm.mjs'
import {transverse} from '../../docs/objects/sections.mjs'
import {press,grasp,review} from './pickup.mjs'

// Intersect the rigid capsule with X=x. Each cross section is the convex
// hull of the discs obtained by slicing the swept ball. For a given normal
// solve the 1D support maximum along the capsule centre segment.
function slice({a,b,r},x){
  const [dx,dy,dz]=b.map((p,j)=>p-a[j])
  assert(dx>0)
  return Array.from({length:720},(_,i)=>{
    const u=Math.cos(i*Math.PI/360),v=Math.sin(i*Math.PI/360),g=dy*u+dz*v
    const t=Math.max(0,Math.min(1,(x-a[0]+r*g/Math.hypot(dx,g))/dx))
    const h=Math.sqrt(r*r-(x-a[0]-t*dx)**2)
    return [a[1]+t*dy+u*h,a[2]+t*dz+v*h]
  })
}

const report=JSON.parse(readFileSync('model/pixel_roll/notes/drift.json')).data
const h=grasp(press(0).p),skin=flesh(h),tip=h.shapes[15]
const point=([y,z])=>((y+62)*11).toFixed(2)+' '+(185-z*11).toFixed(2)
const path=loops=>loops.map(row=>'M'+row.map(point).join('L')+'Z').join('')
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="538" viewBox="0 0 1000 538">\n'
svg+='<rect width="100%" height="100%" fill="#f7f8f5"/><g font-family="DejaVu Sans, sans-serif" fill="#173947">\n'
const label=(x,y,text,size=17)=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'">'+text+'</text>\n'
svg+=label(24,28,'Middle finger at first touch   ·   USB to the left   ·   Same hand pose',20)
for(const [i,{yaw,original}] of [report.start,report.reversed].entries()){
  const parts=review.pose({page:'mount',at:yaw}).parts
  const bow=parts.find(p=>p.key==='ring').mesh
  const hit=inspectSurface(bow).near(tip,5)
  assert(Math.abs(hit.gap-original.rigid.gap)<1e-6)
  for(const [j,name] of ['Skin','Rigid'].entries()){
    const [x,y,z]=j?hit.v:original.skin.point
    const d=j?hit.gap:original.skin.travel
    const target=j?[slice(tip,x)]:transverse(skin,x)
    const id='panel'+i+j
    const title=name+' · '+yaw+'° · X '+x.toFixed(2)+' mm'
    const gap=Math.abs(d)<.001?'touch':Math.abs(d).toFixed(3)+' mm '+(d>0?'gap':'overlap')
    svg+='<g transform="translate('+(24+i*492)+' '+(66+j*235)+')">\n'
    svg+=label(0,-7,title)+label(275,-7,gap)
    svg+='<clipPath id="'+id+'"><rect width="460" height="194"/></clipPath>\n'
    svg+='<g clip-path="url(#'+id+')"><rect width="460" height="194" fill="#eaf0f0"/>\n'
    for(const key of ['plate','shield','rotor','ring']){
      const mesh=parts.find(p=>p.key===key).mesh
      const color=key==='ring'?'#c57824':'#7c9ba1'
      svg+='<path d="'+path(transverse(mesh,x))+'" fill-rule="evenodd" fill="'+color+'" stroke="#294e57" stroke-width=".7"/>\n'
    }
    svg+='<path d="'+path(target)+'" fill="#5d629e" fill-rule="evenodd" fill-opacity=".55" stroke="#423d75" stroke-width="1.2"/>\n'
    svg+='<circle cx="'+((y+62)*11).toFixed(2)+'" cy="'+(185-z*11).toFixed(2)+'" r="13" stroke="'+(i?'#b73232':'#006f55')+'" stroke-width="2.3" fill="none"/></g></g>\n'
  }
}
svg+='</g></svg>\n'
writeFileSync('model/pixel_roll/notes/contact.svg',svg)
