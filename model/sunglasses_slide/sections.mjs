// Cut the displayed surfaces, including the moving spring tips and loop.
// Run node model/sunglasses_slide/sections.mjs. Coordinates in mm.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {map,prepare,slideAt,wrapAt,travel} from '../../docs/objects/sunglasses-motion.mjs'
import {transverse} from '../../docs/objects/sections.mjs'
import {rested,excursion} from '../../docs/objects/shades.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {contacts,join} from '../../examples/fit/contact.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {pickup} from '../../docs/objects/sunglasses-grips.mjs'

const read=k=>prepare(JSON.parse(fs.readFileSync(new URL(
    '../../docs/objects/sunglasses-'+k+'.json',import.meta.url))))
const slide=read('slide'),wrap=read('wrap')
const shift=({mesh,shift:[x,y,z]=[0,0,0]})=>map(mesh,([a,b,c])=>[a+x,b+y,c+z])
const blue='#315c6b',plum='#654e6b',amber='#e8a353',ink='#19383a'
function save(file,title,content,h=308){
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="'+h+
    '" viewBox="0 0 1020 '+h+'" font-family="DejaVu Sans, sans-serif" fill="'+ink+'">'+
    '<title>'+title+'</title><rect width="100%" height="100%" fill="#f3f4ef"/>'+content+'</svg>\n'
  fs.writeFileSync(new URL(file,import.meta.url),svg)
}
function text(x,y,s,size=18){
  return '<text x="'+x+'" y="'+y+'" font-size="'+size+'" font-weight="600">'+s+'</text>'
}
function path(part,colour,plane,cut,coords){
  const mesh=shift(part)
  const loops=transverse(plane==='xy'?map(mesh,([x,y,z])=>[z,x,y]):mesh,cut)
  const d=loops.map(row=>'M'+row.map(point=>coords(...point).map(v=>+v.toFixed(2)).join(' ')).join('L')+'Z').join(' ')
  return d?'<path fill="'+colour+'" stroke="'+ink+'" stroke-width=".66" fill-rule="evenodd" d="'+d+'"/>':''
}
function panel(i,w,content,h=191){
  const id='crop'+i
  return '<g transform="translate('+w*i+' 0)"><clipPath id="'+id+'">'+
    '<rect x="14" y="52" width="'+(w-28)+'" height="'+h+'" rx="8"/></clipPath>'+
    '<g clip-path="url(#'+id+')"><rect x="14" y="52" width="'+(w-28)+
    '" height="'+h+'" fill="#fff"/>'+content+'</g></g>'
}
const front=[0,3.8,11]
save('notes/cams.svg','Plan cut across one runner at 31.7 mm. The tip is orange.',
  text(19,33,'Sliding roof    /    Right spring tip at the front',22)+
  front.map((t,i)=>{
    const parts=slideAt(slide,t)
    const cut=(j,c)=>path(parts[j],c,'xy',31.703,(x,y)=>[25+12*(y+52.1),213-12*(x-79)])
    return panel(i,340,cut(0,blue)+cut(2,amber))+
      text(340*i+18,278,['At rest','1.30 mm out','Past the bump'][i])
  }).join(''))
const stations=[0,5/160,14/160]
save('../sunglasses_wrap/notes/button-action.svg','Plan cut through the button at 26.3 mm. The loop is orange.',
  text(19,33,'Wraparound    /    Loop and button seen from above',22)+
  stations.map((t,i)=>{
    const parts=wrapAt(wrap,t)
    const cut=(j,c)=>path(parts[j],c,'xy',26.303,(x,y)=>[170+12*x,84-12*(y+42)])
    return panel(i,340,cut(0,plum)+cut(7,amber))+
      text(340*i+18,278,['Button through loop','Loop spreads at 5°','Clear at 14°'][i])
  }).join(''))
const photos=[slideAt(slide,0),wrapAt(wrap,0)]
save('notes/inside.svg','Side cut 17.67 mm from the centre of both cases. The lenses face left.',
  text(19,33,'Lined seat    /    Example frame in the carrying position',22)+
  photos.map((parts,i)=>{
    const section=[...parts,...rested()].map(p=>path(p,p.color,'yz',-17.67,
      (y,z)=>[254+4.1*y,361-4.1*z])).join('')
    return panel(i,510,section,330)+
      text(510*i+18,416,i?'Wrap · 60.2 mm at midspan':'Slide · 60.1 mm at midspan')
  }).join(''),446)

// Keep the 12° challenge from the hinged model. Try both orientations.
// A high placement must hit the roof, even if the empty seat is clear.
const alternative=rested(12*Math.PI/180)
const raised=rested().map(p=>({...p,shift:[0,0,8]}))
console.log('Alternate pitch, nominal side and roof margins',excursion(alternative,false))
for(const [kind,motion,m,end] of [['slide',slideAt,slide,travel],['wrap',wrapAt,wrap,1]]){
  const cover=inspectSurface(join(motion(m,0).slice(2).map(shift)))
  assert(cover.against(join(raised.map(shift))).length)
  const wall=inspectSurface(join(motion(m,0).slice(0,2).map(shift)))
  for(const sign of [1,-1]){
    const mesh=map(join(alternative.map(shift)),([x,y,z])=>[x*sign,y*sign,z])
    const item=inspectSurface(mesh)
    const resting=wall.against(mesh)
    assert(resting.every(h=>Math.abs(h.point[2]-4.8)<.001))
    for(let i=0;i<=40;i++){
      const cap=join(motion(m,end*i/40).slice(2).map(shift))
      const hits=item.against(cap)
      assert(!hits.length,kind+' at '+i+' hits tilted frame '+hits[0]?.point)
    }
  }
  const lens=join(rested().filter(p=>p.name==='lens').map(shift))
  const near=contacts(forearm(pickup(kind,0,0),215),lens,{
    distance:6,spacing:1.55,resolution:7,region:([x,y,z])=>Math.abs(x)<100&&z<70&&Math.abs(y)<45
  })
  console.log(kind,'41 tilted poses each way clear. High frame blocked. Nearest sampled lens gap at pinch',near[0][2])
}
