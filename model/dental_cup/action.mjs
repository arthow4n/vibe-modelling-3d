// The release flexes in place. The other three parts are carried by
// friction. This older scene has no shoulder model. Check its actual
// contacts and motion without implying full arm or comfort evidence.
import assert from 'node:assert/strict'
import {grasp,pickup,stroke} from '../../docs/objects/dental-cup.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {witness,pad} from '../../examples/fit/action.mjs'
import {attached,brace,counter,trace,world} from '../../examples/fit/trace.mjs'

// Regression margins within the 0.9 mm closure assumption of grip.py.
// The thumb release already had a 0.1 mm probe test. Keep that test too.
const release={digit:'thumb',gap:.05,palmar:2,alignment:.5,
  region:([x,,z],n)=>Math.abs(x-15.75)<8&&Math.abs(z-69)<5&&n[1]>.95}
const carry={gap:.30,palmar:2,alignment:.5}
const lift={
  hood:{digits:['thumb','ring'],region:([,y,z])=>Math.abs(y)>29&&z>125&&z<195},
  handle:{digits:['thumb','index'],region:([,,z])=>z>140&&z<150},
  paste:{digits:['thumb','index'],region:([,,z])=>z>205&&z<225}
}

export function checkUse(build){
  const indices=new WeakMap()
  function index(mesh){
    if(!indices.has(mesh))indices.set(mesh,inspectSurface(mesh))
    return indices.get(mesh)
  }
  const result={}
  for(const name of ['thumb release','hood','handle','paste']){
    const pressing=name==='thumb release',opening=pressing||name==='hood'
    const tube=name==='paste',start=name==='hood'?12:0
    const end=pressing?12:opening?100:125
    const handName=opening?pressing?'cup hand':'lifting hand':'taking hand'
    const scene=at=>opening?build('open',at):build('reach',tube?2:1,at)
    const seated=world(scene(opening?-20:-40).parts,name)
    // The part must stay on its seat until the pads arrive. A press
    // starts from the undeformed leaf. Test motion rather than the label.
    for(let at=opening?-20:-40;at<start;at++){
      const before=world(scene(at).parts,name)
      assert.deepEqual(before.points,seated.points,name+' moved early at '+at)
    }
    const check=trace({label:name,start,end,acquire:start,release:end,reference:seated,
      ...pressing?{pads:[release],drive:.5,travelError:.15}:{
        pads:lift[name].digits.map(digit=>({...carry,digit,region:lift[name].region})),
        opposition:-.7,travelError:1e-6}})
    for(let at=start;at<=end;at++){
      const label=name+' at '+at
      const {parts}=scene(at)
      const {press,lift:rise,approach}=stroke(at)
      const h=opening?grasp(press,rise,approach)[pressing?0:1]:pickup(tube,at).moving
      const skin=world(parts,handName),object=world(parts,name)
      if(at===start)assert.deepEqual(object.points,seated.points,label+' left seat')
      const dz=object.points[0][2]-seated.points[0][2]
      if(!pressing)assert(Math.abs(dz-(opening?rise:at))<1e-6,label+' lift')
      // A low rear pad opposes the loaded thumb. The tube and opening
      // sequences have no counter at z=0. Only the brush rests on one.
      let support
      if(tube||opening){
        const lower=opening?grasp(press,rise,approach)[0]:pickup(true,at).held
        const base=world(parts,'cup hand')
        const cup=index(world(parts,'cup'))
        const back=pad(label+' rear',witness(lower,base,'little',cup,1),
          {gap:.6,palmar:4,alignment:.7,region:([,y,z])=>y>29&&z<30})
        const front=pad(label+' thumb',witness(lower,base,'thumb',
          tube?cup:index(world(parts,'thumb release')),1),release)
        attached(label,lower,base)
        support=brace(label,front,back,-.9)
      }else support=counter(label,world(parts,'cup'),0,[skin])
      const [a,b]=check.sample({at,h,skin,object,support})
      if(name==='handle')assert(Math.abs(a.v[2]-b.v[2])<1,label+' staggered brush pads')
    }
    result[name]=check.finish()
  }
  return result
}
