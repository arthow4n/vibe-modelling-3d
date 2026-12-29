// Static grip and viewfinder estimates, plus the 32° adjustment in
// between. Test the original primitive envelopes separately from the skin.
import assert from 'node:assert/strict'
import {forearm} from '../../docs/objects/palm.mjs'
import {lenses,frame} from '../../docs/objects/pixel-lens.mjs'
import {types,joint} from '../../docs/objects/three-model.mjs'
import {grip} from '../../docs/objects/three-hold.mjs'
import {subtract} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {contacts} from '../../examples/fit/contact.mjs'
import {designs} from './objects.mjs'
import {local,check} from './audit.mjs'

const num=x=>+x.toFixed(3)
function inspect(type){
  const {fixed,local:parts,item}=designs[type]
  const test=[]
  for(const [k,m] of Object.entries({...fixed,...parts})){
    if(k!=='frame')test.push([k,inspectSurface(m)])
  }
  for(const left of [false,true]){
    const worst={wide:1,ultra:1}
    let margin=Infinity
    for(let i=0;i<=20;i++){
      const {state,handPose:h}=grip(type,i/20,left)
      const label=type+' '+h.side+' '+i
      check(type,state,h,label,{anatomy:i%5===0})
      const skin=forearm(h,144)
      for(const [name,lens] of Object.entries(lenses)){
        worst[name]=Math.min(worst[name],frame(skin,{...lens,z:2.5}).top)
      }
      for(const [k,index] of test){
        const move=parts[k]?local(joint(type,state,k)):p=>p
        const dir=v=>subtract(move(v),move([0,0,0]))
        for(const s of h.shapes){
          const posed=s.c?{...s,c:move(s.c),R:s.R.map(dir)}:{...s,a:move(s.a),b:move(s.b)}
          const gap=index.bound(posed,.5)
          assert(gap>=0,label+' '+k+' '+s.name+' '+gap)
          margin=Math.min(margin,gap)
        }
      }
      if(i===0||i===20){
        console.log(label,'thumb end',h.shapes[5].b.map(num),'cap to glass',
          num(-8.5-h.shapes[5].b[2]-h.shapes[5].r))
        if(!left&&i===0){
          for(const k of type==='span'?['shell','hub','roller','inner','outer']:['shell','hub','ring']){
            const m=contacts(skin,item(k,state).mesh,{resolution:3,distance:3.1})
            console.log('  closest sampled gap',k,m.length?num(m[0][2]):'>3.1')
          }
        }
      }
    }
    console.log(type,left?'left':'right','least bound',num(margin),'fields',worst)
    assert(worst.wide===1&&worst.ultra===1)
  }
}
for(const t of process.argv.slice(2).length?process.argv.slice(2):types)inspect(t)
