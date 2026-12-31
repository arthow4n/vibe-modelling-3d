// Fixed views of the public meshes. Use the same camera for both gauges.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {harbour} from '../../docs/objects/pixel-harbour.mjs'
import {raster} from '../../docs/objects/orbit.mjs'

const read=id=>JSON.parse(fs.readFileSync('docs/objects/pixel-'+id+'.json'))
const source=harbour(read('harbour'))
function frame(file,state,eye,target,span,w=800,h=w){
  const parts=state.parts??source.pose(state).parts
  const pixels=raster(parts,2*w,2*h,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','92',
    'docs/images/harbour/'+file+'.webp'],{input:pixels})
}
frame('bank',{page:'bank',at:0},[1.2,-.63,.69],[0,-2,3],190)
frame('folded',{page:'close',at:0,plain:true},[.48,-.80,1.42],[0,0,4],202)
frame('open',{page:'lift',at:90},[.74,-.64,.52],[0,35,11],78)
frame('turn',{page:'turn',at:90},[.18,-.78,1.38],[0,0,4],193)
frame('above',{page:'bank',at:35,above:true},[1.2,-.63,.69],[0,-2,12],190)
frame('rock',{page:'rock',at:1},[1.5,-.001,.018],[0,5,6],179,1100,310)
frame('shift',{page:'bank',size:40,base:-15,y:-5},[.64,-.42,1.2],[0,-2,3],190)
frame('screen',{page:'close',at:0,plain:true},[-.49,.18,-1.15],[0,0,0],193)
frame('usb',{page:'bank',at:0,above:true,plain:true},[-.2,-1,.18],[0,-83,0],106,960,390)
frame('buttons',{page:'close',at:0,plain:true},[1,-.2,.25],[40,-19,-3],85,950,370)

// Inside view in the assembly coordinate system. Negative Z is above
// the face-down table. The mid-step shift is half of the stated travel.
const fitted=source.pose({page:'bank',at:0}).parts
function loose(keys,part,distance){
  return {parts:fitted.filter(p=>keys.includes(p.key))
    .map(p=>p.key===part?{...p,shift:[0,0,-distance]}:p)}
}
frame('feed',loose(['back','loop'],'loop',12),[.36,-.45,-1.15],[0,-32,-5],108)
frame('cover',loose(['back','loop','floor'],'floor',9.5),[.85,-.35,-.65],[0,-35,-5],118)
