// Four digits on the visible surface. Perturb each digit into its
// bearing, independently of the direction used to find the pose.
import assert from 'node:assert/strict'
import {vertices} from '../../docs/objects/webxr-hand.mjs'
import {grip,closed,braced} from '../../docs/objects/three-hold.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {designs} from './objects.mjs'
import {check} from './audit.mjs'
import {approach} from './sweep.mjs'
import {centre,turn,types,hinge,ridge} from '../../docs/objects/three-model.mjs'
import {add} from '../../docs/objects/myohand.mjs'

const result={}
for(const type of types)for(const test of (type==='span'?['brace']:['edge','brace'])){
  const {state,handPose:h}=grip(type,0,false,test==='brace'?braced(type):closed[type])
  check(type,state,h,type+' loaded',{anatomy:true})
  const m=forearm(h,144)
  const parts=designs[type].model(state,{glass:false})
  const contacts=[]
  for(let k=1;k<=4;k++){
    const skin=vertices.map(v=>v.slice(3).some((j,i)=>i%2===0&&Math.floor(j/5)===k))
    const faces=m.faces.filter(f=>f.every(i=>skin[i]))
    const find=approach({points:m.points,faces},[0,0,k===2?1:-1])
    const [first]=parts.map(({key,mesh})=>({key,...find(mesh,undefined,0)}))
      .sort((a,b)=>a.travel-b.travel)
    assert(first.travel<.001,type+' unseated digit '+k+' '+first.travel)
    assert(k!==2||['ring','roller'].includes(first.key))
    const body=['ring','roller'].includes(first.key)?'grip':first.key==='hub'?'carrier':'case'
    contacts.push({body,...first})
  }
  // Alternate anatomical envelopes are a sensitivity test. Never use
  // a hidden capsule as a source of force on the displayed product.
  let worst=0
  for(const {mesh} of parts){
    const index=inspectSurface(mesh)
    for(const s of h.shapes)worst=Math.min(worst,index.bound(s,.01))
  }
  const axis=centre(type)
  const p=type==='span'?[0,0,ridge(state.usb,state.camera).z]:add(hinge(type),[0,type==='glide'?3.6:0,0])
  const dir=v=>turn(v,state.angle)
  result[type+' '+test]={type,axis,contacts,hinge:add(axis,dir(p)),across:dir([1,0,0]),forward:dir([0,1,0]),
    gain:type==='span'?ridge(state.usb,state.camera).gain:null,alternateBound:worst}
}
console.log(JSON.stringify(result))
