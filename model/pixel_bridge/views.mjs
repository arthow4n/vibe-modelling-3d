// Fixed views of the public meshes. Use the same camera for both gauges.
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {bridge} from '../../docs/objects/pixel-bridge.mjs'
import {raster} from '../../docs/objects/orbit.mjs'

const read=id=>JSON.parse(fs.readFileSync('docs/objects/pixel-'+id+'.json'))
const source=bridge(read('bridge'),read('arc'))
function frame(file,state,eye,target,span,w=800,h=w){
  const parts=state.parts??source.pose(state).parts
  const pixels=raster(parts,2*w,2*h,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','92',
    'docs/images/bridge/'+file+'.webp'],{input:pixels})
}
frame('bank',{page:'bank',at:0},[1.2,-.63,.69],[0,-2,3],190)
frame('folded',{page:'close',at:0,plain:true},[.48,-.80,1.42],[0,-19,4],142)
frame('hook',{page:'lift',at:105},[.58,-.94,.80],[0,-32,7],94)
frame('turn',{page:'turn',at:90},[.3,-.56,1.39],[36,-36,3],196)
frame('seated',{page:'bank',at:175},[1.75,-.10,.055],[0,0,6],179,1100,310)
frame('tip',{page:'failure',at:100},[1.75,-.10,.055],[0,0,6],179,1100,310)
frame('above',{page:'bank',at:35,above:true},[1.2,-.84,.36],[0,-14,12],158)

// Assembly samples 15/24 and 5/10 in bridge_guide.py.
function build(fold,move,shift){
  const show=move==='ring'?['plate','rotor','ring']:['plate','rotor','ring','shield']
  const result=source.pose({page:'lift',at:fold})
  const parts=result.parts.filter(p=>show.includes(p.key))
    .map(p=>p.key===move?{...p,shift:[0,0,shift]}:p)
  return {parts}
}
frame('feed',build(60.5,'ring',-13.5),[.80,-.48,-1.13],[0,-30,-7],94)
frame('cover',build(0,'shield',-8.5),[.99,-.48,-.114],[0,-30,-3],148,960,420)
