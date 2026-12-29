// The release flexes in place. The other three parts are carried by
// friction. Use the actual triangles drawn in the public review, including
// the moving part's separate scene translation.
import assert from 'node:assert/strict'
import {grasp,pickup,stroke} from '../../docs/objects/dental-cup.mjs'
import {dot} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {witness,pad,follow} from '../../examples/fit/action.mjs'

function world(parts,name){
  const {mesh,shift}=parts.find(p=>p.name===name)
  if(!shift)return mesh
  return {...mesh,points:mesh.points.map(p=>p.map((x,i)=>x+shift[i]))}
}

// Regression margins within the 0.9 mm closure assumption of grip.py.
// The thumb release already had a 0.1 mm probe test. Keep that test too.
const release={gap:.05,palmar:2,alignment:.5,
  region:([x,,z],n)=>Math.abs(x-15.75)<8&&Math.abs(z-69)<5&&n[1]>.95}
const carry={gap:.30,palmar:2,alignment:.5}
const lift={
  hood:{digits:['thumb','ring'],region:([,y,z])=>Math.abs(y)>29&&z>125&&z<195},
  handle:{digits:['thumb','index'],region:([,,z])=>z>140&&z<150},
  paste:{digits:['thumb','index'],region:([,,z])=>z>205&&z<225}
}

export function checkUse(build){
  const indices=new WeakMap()
  function cupIndex(cup){
    if(!indices.has(cup))indices.set(cup,inspectSurface(cup))
    return indices.get(cup)
  }
  const result={}
  for(const name of ['thumb release','hood','handle','paste']){
    const pressing=name==='thumb release',opening=pressing||name==='hood'
    const tube=name==='paste',start=name==='hood'?12:0
    const end=pressing?12:opening?100:125
    const digits=pressing?['thumb']:lift[name].digits
    const handName=opening?pressing?'cup hand':'lifting hand':'taking hand'
    const scene=at=>opening?build('open',at):build('reach',tube?2:1,at)
    const seated=world(scene(opening?-20:-40).parts,name)
    // The part must stay on its seat until the pads arrive. A press
    // starts from the undeformed leaf. Test motion rather than the label.
    for(let at=opening?-20:-40;at<start;at++){
      const before=world(scene(at).parts,name)
      assert.deepEqual(before.points,seated.points,name+' moved early at '+at)
    }
    let previous,maxGap=0,relative=0,worstOpposition=-1
    for(let at=start;at<=end;at++){
      const label=name+' at '+at
      const {parts}=scene(at)
      const {press,lift:rise,approach}=stroke(at)
      const h=opening?grasp(press,rise,approach)[pressing?0:1]:pickup(tube,at).moving
      const skin=world(parts,handName),object=world(parts,name)
      if(at===start)assert.deepEqual(object.points,seated.points,label+' left seat')
      const dz=object.points[0][2]-seated.points[0][2]
      if(!pressing)assert(Math.abs(dz-(opening?rise:at))<1e-6,label+' lift')
      const target=inspectSurface(object)
      assert.equal(target.against(skin).length,0,label+' crossing')
      const current=digits.map((digit,i)=>{
        const rule=pressing?release:{...carry,
          region:([x,y,z])=>lift[name].region([x,y,z-dz])}
        const hit=pad(label+' '+digit,witness(h,skin,digit,target,1),rule)
        maxGap=Math.max(maxGap,hit.gap)
        const state={skin,object,hit}
        if(previous){
          // The pressing pad can roll. In a rigid pickup, the displayed
          // object and each patch must undergo exactly the same motion.
          const motion=follow(label+' '+digit,previous[i],state,
            pressing?{travelError:.15,drive:.5}:{travelError:1e-6})
          relative=Math.max(relative,motion.error)
        }
        return state
      })
      if(!pressing){
        const [a,b]=current.map(s=>s.hit)
        const opposition=dot(a.into,b.into)
        assert(opposition<-.7,label+' pads on same side')
        worstOpposition=Math.max(worstOpposition,opposition)
        if(name==='handle')assert(Math.abs(a.v[2]-b.v[2])<1,label+' staggered brush pads')
      }
      // A low rear pad opposes the loaded thumb. The tube and opening
      // sequences have no counter at z=0. Only the brush rests on one.
      if(tube||opening){
        const lower=opening?grasp(press,rise,approach)[0]:pickup(true,at).held
        const base=world(parts,'cup hand')
        const index=cupIndex(world(parts,'cup'))
        const back=pad(label+' rear',witness(lower,base,'little',index,1),
          {gap:.6,palmar:4,alignment:.7,region:([,y,z])=>y>29&&z<30})
        const front=pressing?current[0].hit:pad(label+' brace',
          witness(lower,base,'thumb',tube?index:inspectSurface(world(parts,'thumb release')),1),
          release)
        assert(dot(front.into,back.into)<-.9,label+' lost support')
      }else{
        assert.equal(Math.min(...world(parts,'cup').points.map(p=>p[2])),0,label+' counter')
        assert(skin.points.every(p=>p[2]>0),label+' below counter')
      }
      previous=current
    }
    result[name]={poses:end-start+1,maxGap,relative,...(pressing?{}:{worstOpposition})}
  }
  return result
}
