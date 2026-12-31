// Fixed views of the public meshes. Use the same camera for both gauges.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {keyStudy} from '../../docs/objects/pixel-key.mjs'
import {raster} from '../../docs/objects/orbit.mjs'

const read=id=>JSON.parse(fs.readFileSync('docs/objects/pixel-'+id+'.json'))
const source=keyStudy(read('key'),read('arc'))
function frame(file,state,eye,target,span,w=800,h=w){
  const parts=state.parts??source.pose(state).parts
  const pixels=raster(parts,2*w,2*h,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','92',
    'docs/images/key/'+file+'.webp'],{input:pixels})
}
frame('bank',{page:'bank',at:0},[1.2,-.63,.69],[0,-2,3],190)
frame('folded',{page:'close',at:0},[.48,-.80,1.42],[0,-4,4],202)
frame('hook',{page:'lift',at:94},[.58,-.94,.80],[0,-44,7],94)
frame('turn',{page:'turn',at:90},[.3,-.56,1.39],[36,-36,3],196)
frame('seated',{page:'bank',at:175},[1.75,-.10,.055],[0,0,6],179,1100,310)
frame('tip',{page:'failure',at:100},[1.75,-.10,.055],[0,0,6],179,1100,310)
frame('above',{page:'bank',at:35,above:true},[1.2,-.84,.36],[0,-14,12],158)

// The button travels with the ring at assembly sample 15 of 24.
function build(names,moving,dz){
  const parts=source.pose({page:'lift',at:90}).parts.filter(p=>names.includes(p.key))
    .map(p=>moving.includes(p.key)?{...p,shift:[0,0,dz]}:p)
  return {parts}
}
frame('feed',build(['rotor','ring','key'],['ring','key'],-13.5),[.80,-.48,-1.13],[0,-46,-7],86)
frame('cover',build(['plate','rotor','ring','key','shield'],['shield'],-8.5),[.99,-.48,-.114],[0,-8,-2],204,960,420)
frame('rock',{page:'rock',at:1},[1.75,-.10,.055],[0,0,6],179,1100,310)
