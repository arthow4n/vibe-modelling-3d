// Render the R2 hardware and the same three checked points on the original pickup path.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {raster} from '../../docs/objects/orbit.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {withSteel} from './objects.mjs'
import {studies} from '../../docs/objects/three-scenes.mjs'
import {glideReview,sections} from '../../docs/objects/glide-r2.mjs'
const read=id=>JSON.parse(fs.readFileSync('docs/objects/'+id+'.json'))
const data=read('glide-r2'), family=read('pixel-three'), base=read('pixel-pocket')
const {pose}=glideReview(data,family,base)

// A static comparison for the GitHub record, from the same through-axis
// cuts as the drift slider. The case and backing are absent on purpose.
const trial=pose({page:'walk',at:5})
const cut=side=>sections({...trial,parts:trial.parts.filter(p=>p.shift[1]*side>0)})
const section=rows=>rows.map(([colour,d])=>d&&'<path fill="'+colour+'" d="'+d+'"/>').join('\n')
const r2=cut(-1)
fs.writeFileSync('model/pixel_three/notes/r2_sections.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="900" height="552" viewBox="0 0 900 552">
<title>Slide the axle right with the swivel out of the case</title>
<desc>R1 loses its left support. The red keeper in R2 stops steel pin drift. Two recessed heads hold the keeper in place.</desc>
<rect width="900" height="552" fill="#f3f6f3" rx="14"/>
<g fill="#172e35" font-family="DejaVu Sans, sans-serif" font-size="21" fill-rule="evenodd">
<text x="34" y="40" font-weight="bold">R1 · Filament pin</text>
<text x="866" y="40" text-anchor="end">5 mm to the right</text>
<g transform="translate(450 151) scale(15)">${section(cut(1).axis)}</g>
<text x="34" y="185" fill="#9e254a" font-size="18">Left cheek empty</text>
<path d="M155 164L155 108" stroke="#9e254a" stroke-width="2" fill="none"/>
<circle cx="155" cy="106" r="4" fill="#9e254a"/>
<path d="M26 207H874M26 414H874" stroke="#bbc9c6"/>
<text x="34" y="245" font-weight="bold">R2 · Steel pin</text>
<text x="866" y="245" text-anchor="end">Stops after 0.25 mm</text>
<g transform="translate(450 356) scale(15)">${section(r2.axis)}</g>
<text x="34" y="390" font-size="18">Blind end</text>
<text x="866" y="390" text-anchor="end" fill="#9e254a" font-size="18">Keyed stop</text>
<path d="M99 369L133 314M789 369L763 314" fill="none" stroke="#172e35" stroke-width="2"/>
<circle cx="133" cy="314" r="4" fill="#172e35"/><circle cx="763" cy="314" r="4" fill="#172e35"/>
<text x="34" y="466" font-weight="bold">Right cheek</text>
<text x="34" y="496" font-size="18">Two heads keep the</text>
<text x="34" y="521" font-size="18">red key in its seat.</text>
<g transform="translate(584 534) scale(15)">${section(r2.posts)}</g>
<path d="M780 458H855" stroke="#172e35" stroke-width="3"/>
<text x="817" y="484" text-anchor="middle" font-size="16">5 mm</text>
</g>
</svg>\n`)

const m=withSteel(unpack(family),unpack(data))
const old=studies(m,unpack(base),read('three-reaches'))
function save(name,scene,w,h,focus=scene.focus,eye=scene.eye){
 const pixels=raster(scene.parts,w*2,h*2,eye,focus)
 execFileSync('convert',['-size',w*2+'x'+h*2,'-depth','8','rgba:-','-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','90','docs/images/three/'+name+'.webp'],{input:pixels})
}
for(const [label,page,at,detail] of [['glide-r2','lift',0,false],['r2-hook','lift',25,true],['r2-stop','fit',2],['r2-heads','fit',4],['r2-walk','walk',5]]){
 const scene=pose({page,at,detail})
 save(label,scene,860,860)
}
for(const [name,at,look] of [['r2-touch',12,'close'],['r2-lift',21,'close'],['r2-brace',69,'tips']]){
 const s=old({page:'pickup',v:'glide',path:'pull',at,look})
 save(name,s,850,675)
}
