// Render the same meshes as the live review. No hardware or hand models.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {arc} from '../../docs/objects/pixel-arc.mjs'
import {raster} from '../../docs/objects/orbit.mjs'
import {unpack} from '../../docs/objects/solids.mjs'

const read=file=>JSON.parse(fs.readFileSync(file))
const out='docs/images/arc/'
const data=read('docs/objects/pixel-arc.json'),review=arc(data)
function frame(file,parts,eye,target,span,w=800,h=w){
  const pixels=raster(parts,2*w,2*h,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','92',out+file+'.webp'],
    {input:pixels})
}
const pose=(page,at,plain=false)=>review.pose({page,at,plain}).parts
frame('arc',pose('lift',105),[.47,-.74,1.35],[0,0,2],168)
frame('folded',pose('close',0,true),[.39,-.74,1.28],[0,-36,3],106)
frame('turn',pose('turn',90),[.31,-.48,1.51],[27.3,-27.3,1],184)
frame('puck',pose('mount',0),[.18,-.60,1.36],[0,-12,3],132)
frame('raised',pose('lift',105),[.73,-.92,.66],[0,-32,11],89)
const open=pose('lift',0).filter(p=>!['dummy','sleeve'].includes(p.key))
frame('cover',open.map(p=>p.key==='shield'?{...p,shift:[0,0,-12]}:p),
  [.61,.48,-1.13],[0,-34,-4],110)
if(process.argv[2]){
  const trial=unpack(read(process.argv[2]))
  const parts=['plate','rotor','ring'].map(key=>({mesh:trial[key],color:data.colors[key]}))
  frame('feed',parts,[.82,-.68,-1.03],[0,-36,-3],89)
}
