// Orthographic stills and true cuts through the same meshes as the manual review.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {raster} from '../../docs/objects/orbit.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {loadModel} from '../../docs/objects/use-model.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {designs} from './objects.mjs'

const read=id=>JSON.parse(fs.readFileSync('docs/objects/'+id+'.json'))
const r3=await loadModel('glide-r3',read),r2=await loadModel('glide-r2',read)
const out='docs/images/three/'
function frame(parts,w,h){
  const lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x)
  for(const {mesh,shift=[0,0,0]} of parts)
    for(const p of mesh.points)
      for(let j=0;j<3;j++){
        lo[j]=Math.min(lo[j],p[j]+shift[j])
        hi[j]=Math.max(hi[j],p[j]+shift[j])
      }
  return {target:lo.map((x,j)=>(x+hi[j])/2),span:1.04*Math.max(1,w/h)*Math.hypot(...lo.map((x,j)=>hi[j]-x))}
}
function save(file,parts,eye,focus,w=840,h=w){
  const pixels=raster(parts,w*2,h*2,eye,focus||frame(parts,w,h,eye))
  execFileSync('convert',['-size',w*2+'x'+h*2,'-depth','8','rgba:-','-background','#edf2ee',
    '-alpha','remove','-resize',w+'x'+h,'-quality','90',file],{input:pixels})
}
const service=r3.pose({page:'remove',at:500})
save(out+'glide-r3.webp',service.parts,service.eye,service.focus)
const inside=r3.pose({page:'remove',at:400}).parts.filter(p=>!p.shift)
save(out+'r3-inside.webp',inside,[.54,.8,-1.31],{target:[0,0,0],span:190})
const loop=r3.pose({page:'lift',at:17})
save(out+'r3-lift.webp',loop.parts,[.75,-.87,.69],{target:[0,-22,5],span:97})
const coupon=unpack(JSON.parse(fs.readFileSync('.execution/glide-r3-corner.json')))
const shifts={front_tr:-10,rim:-4,shield:-1.6,nut_tr:-1.6,back_tr:4}
const corner=r3.pose({}).parts.filter(({key})=>coupon[key]).map(p=>
  ({...p,mesh:coupon[p.key],shift:[0,0,shifts[p.key]||0]}))
save(out+'r3-corner.webp',corner,[-.72,-1,-.41],null)

// Equal scale and one colour. Include the same dummy in both.
const both=[r2,r3].flatMap((study,i)=>study.pose({page:'lift',at:0,plain:true}).parts.map(p=>
  ({...p,color:p.key==='phone'?'#9ca8a7':'#436374',shift:[(i-.5)*95,0,0]})))
save(out+'r3-pair.webp',both,[.045,-.54,1.52],{target:[0,0,1.5],span:204},1120,980)

// Internal collision-review views, including the wrist and adjacent fingers.
// The public case guide shows the mechanism. The earlier hand study stays intact.
if(process.argv.includes('--r3')){
  const poses=read('glide-r3-pull').poses
  for(const i of [0,12,21,52,69,80]){
    const p=poses[i]
    const parts=[...designs.glide.model(p),{mesh:forearm(reaching(p),144),color:'#dc966c'}]
    for(const [side,eye] of [['rear',[.3,-1,1]],['side',[-1,.3,.28]],['front',[.01,.46,-2]]])
      save('.execution/r3/hand-'+side+'-'+i+'.png',parts,eye,null,600,500)
  }
}

const draw=rows=>rows.map(r=>'<path fill="'+r.fill+'" d="'+r.d+'"/>').join('\n')
const sections=[[0,true],[500,true],[500,false]].map(([at,corner])=>draw(r3.section(at,corner)))
const titles=['Rim installed','Rim removed','Rear screw stays in']
const text=['10 mm screw from the front','Tab blocks the nut’s exit','3 mm screw from the back']
const profile=sections.map((s,i)=>`<g transform="translate(${i*308+166} 0)">
  <text y="47" font-size="21" font-weight="bold">${titles[i]}</text>
  <g clip-path="url(#cut)"><g transform="translate(0 246) scale(16)">${s}</g></g>
  <text y="379" font-size="17">${text[i]}</text>
</g>`).join('\n')
fs.writeFileSync('model/pixel_three/notes/r3_sections.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="950" height="474" viewBox="0 0 950 474">
<title>Glide R3 · Two fasteners in the camera corner</title>
<desc>The long front screw releases the rim. The square nut stays between the tray and the green shield. The short rear screw fixes the shield independently.</desc>
<defs><clipPath id="cut"><rect x="-139" y="65" width="278" height="282" rx="8"/></clipPath></defs>
<rect width="950" height="474" fill="#f3f6f3" rx="14"/>
<g fill="#172e35" text-anchor="middle" font-family="DejaVu Sans, sans-serif" fill-rule="evenodd">
${profile}
<path d="M25 400H925" stroke="#bbc9c6"/>
<g font-size="17">
<text x="180" y="441">Screen side up · Same scale</text>
<rect x="348" y="425" width="19" height="19" rx="3" fill="#73afa5"/><text x="414" y="441">Shield</text>
<rect x="484" y="425" width="19" height="19" rx="3" fill="#385669"/><text x="542" y="441">Tray</text>
<rect x="602" y="425" width="19" height="19" rx="3" fill="#ab5790"/><text x="664" y="441">Nut</text>
<path d="M776 433H856" stroke="#172e35" stroke-width="4"/><text x="896" y="441">5 mm</text>
</g></g></svg>\n`)
