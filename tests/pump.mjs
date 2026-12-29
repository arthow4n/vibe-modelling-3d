// A different held-out task. See examples/fit/coordination.md for the
// observed digit and why this covers approach and depression only.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {reach} from '../docs/objects/myoarm.mjs'
import {forearm,landmarks} from '../docs/objects/palm.mjs'
import {stock,cross,unit,subtract} from '../docs/objects/solids.mjs'
import {inspectSurface} from '../examples/fit/hand-clearance.mjs'
import {markPad,leadingPad,witness} from '../examples/fit/action.mjs'
import {inspectPose,study} from '../examples/fit/scene.mjs'
import {snapshot} from '../examples/fit/comparison.mjs'
import {evaluate as review} from '../examples/fit/review.mjs'

const input=JSON.parse(readFileSync(0,'utf8'))
const {digit}=input
const arm=q=>reach('r',q,input.centre)
function block(name,...bounds){
  const m=stock()
  m.block(...bounds)
  const color={bottle:'#347989',stem:'#444348',plunger:'#dd8e44'}[name]
  return {name,mesh:m.finish(),color}
}

function pose(at,q){
  const h=arm(q),d=Math.max(0,at)
  const parts=[block('bottle',-32,32,-32,32,0,79),block('stem',-7,7,-7,7,79,105-d),
    block('plunger',-18,18,-15,15,105-d,110-d),{name:'hand',mesh:forearm(h,220),color:'#eaba90'}]
  return {at,parts,hands:{hand:h}}
}

function evaluate(){
  const miss=pose(0,input.unconstrained)
  const {parts,hands}=miss
  const head=inspectSurface(parts[2].mesh)
  const collisions=head.against(parts[3].mesh).length
  assert(collisions>0)
  assert.throws(()=>inspectPose('unconstrained',parts,hands,.2),/crosses|bound/)
  if(input.low){
    const low=pose(-9,input.low)
    assert.throws(()=>inspectPose('low',low.parts,low.hands,.2),/against bottle.*bound/)
  }
  const frames=input.poses.map(([at,q])=>pose(at,q))
  const spec={label:'soap',actor:'hand',object:'plunger',start:-12,end:6,acquire:0,release:6,
    support:{object:'bottle',level:0},followers:['stem'],
    reference:parts[2].mesh,
    pads:[{digit,gap:.10,palmar:3,alignment:.7,
      region:([x,y,z],n)=>Math.abs(x)<4&&Math.abs(y)<4&&Math.abs(z-110)<.01&&n[2]<-.99}],
    travelError:.001,drive:.99,neighbourGap:.2}
  let free=Infinity
  function exercise(action){
    const tick=action(spec)
    for(const frame of frames){
      const {pose:p}=tick(frame)
      const {h,skin}=p.actor('hand')
      const others=['thumb','index','middle','ring','little'].filter(d=>d!==digit)
      for(const name of ['plunger','stem','bottle'])for(const d of others){
        const hit=witness(h,skin,d,p.object(name).target,Infinity)
        if(hit)free=Math.min(free,hit.gap)
      }
    }
  }
  // Exercise the same offline runner as a published study. Only the HTML
  // entry is virtual. Read the actual paired record and capture the load.
  const page='docs/reviews/pump.html'
  const [episode,image]=digit==='thumb'?[0,144]:[100,231]
  const view={label:'soap',at:6,eye:[.21,-1,1.5],target:[36,9,92],span:330,
    image:'pump/'+digit+'.webp',reference:'pump/recorded-'+episode+'-'+image+'.jpg',
    frame:'Episode '+episode+', image '+image}
  const comparisons=[{record:'examples/fit/pump.md',rights:'CC BY 4.0',views:[view],
    source:'https://huggingface.co/datasets/BrainCoTech/BrainCo-CoMaR-RevoHuman'}]
  const {report,pictures:captures,limbs}=review({page,assets:[],exercise,comparisons,
    step:{mm:16,degrees:6}},'tests/pump.mjs',
    file=>file===page?'':readFileSync(new URL('../'+file,import.meta.url),'utf8'))
  assert(report.records.includes('examples/fit/'+view.reference))
  assert(report.results.soap.followers.stem===6)
  assert(Number.isFinite(free)&&free>1)
  const load=frames.find(f=>f.at===0)
  const simple={...spec,start:0,end:6}
  const first=(frame,opts={})=>study().action({...simple,...opts})(frame)
  // Same valid limb and moving part. The contact is now off the specified
  // push zone. A gap, joint or part-name test alone would still pass.
  const offCentre=structuredClone(load.parts)
  offCentre[2].shift=[-6,0,0]
  assert.throws(()=>first({...load,parts:offCentre}),/wrong contact/)
  assert.throws(()=>first(load,{support:{}}),/braced base/)
  assert.throws(()=>first(load,{support:{object:'bottle',level:-5}}),/counter support/)
  assert.throws(()=>first(load,{pads:[{...spec.pads[0],digit:'middle'}]}),/missing contact/)
  assert.throws(()=>first(load,{start:-1}),/expected step/)
  const lag=study().action(simple)
  lag(load)
  const moved=frames.find(f=>f.at===1)
  const drift=study().action(simple)
  drift(load)
  const shifted=structuredClone(moved.parts)
  shifted[0].shift=[1,0,0]
  assert.throws(()=>drift({...moved,parts:shifted}),/base moved/)
  const missing=study().action({...simple,followers:[]})
  missing(load)
  assert.throws(()=>missing(moved),/unowned motion of stem/)
  const holding=load.parts.at(-1)
  assert.throws(()=>lag({...moved,hands:load.hands,parts:[...moved.parts.slice(0,-1),holding]}),
    /missing contact/)
  // The same small sideways drift can fall under the tolerance on
  // every half step while exceeding it across a public step.
  function driftOverTick(travelError){
    const run=study(),tick=run.action({...simple,release:1,end:1,travelError})
    for(const at of [0,.5,1]){
      const base=frames.find(f=>f.at===2*at)
      const parts=base.parts.map(p=>p.name==='plunger'?{...p,shift:[at*.01,0,0]}:p)
      tick({...base,at,parts})
    }
    return run.finish().results.soap
  }
  assert.throws(()=>driftOverTick(.007),/relative travel/)
  assert(driftOverTick(.012).slip>.009)
  // A separate control with a plunger stopped halfway. Explicitly assume
  // a catch holds the head still. No spring or second thumb is simulated.
  const second={acquire:5,release:8,pads:spec.pads,travelError:spec.travelError,drive:.99}
  const twice={...simple,end:8,release:3,regrips:[second]}
  const stop=frames.find(f=>f.at===3),up=frames.find(f=>f.at===-5)
  function repeat(during){
    const run=study(),tick=run.action(twice)
    for(let i=0;i<=8;i++){
      const current=i===4?during:frames.find(f=>f.at===(i<4?i:i-2))
      tick({...current,at:i})
    }
    return run.finish().results.soap
  }
  const apart=frame=>({hands:up.hands,parts:[...frame.parts.slice(0,-1),up.parts.at(-1)]})
  const regrip=repeat(apart(stop))
  assert.deepEqual(regrip.holds.map(h=>h.moves),[3,3])
  assert.deepEqual([regrip.poses,regrip.moves],[9,6])
  assert.throws(()=>repeat(stop),/hand still on part/)
  assert.throws(()=>repeat(apart(moved)),/moved without an owner/)
  assert.throws(()=>study().action({...twice,regrips:[{...second,acquire:4}]}),/free step/)
  const spoof=structuredClone(load.parts)
  spoof[3].shift=[0,0,1]
  assert.throws(()=>first({...load,parts:spoof}),/detached/)
  const prop=block('tiny solid',-.1,.1,-.1,.1,-.1,.1)
  // Use a point strictly inside the valid distal thumb.
  prop.shift=landmarks(load.hands.hand).filter(s=>s.name==='FPL').at(-1).point
  assert.throws(()=>first({...load,parts:[...load.parts,prop]}),/contained surface/)
  assert.throws(()=>study().finish(),/No hand actions/)
  const empty=study()
  empty.action(spec)
  assert.throws(()=>empty.finish(),/incomplete/)
  const control=input.unconstrainedPalm?pose(0,input.unconstrainedPalm):load
  first(control)
  const orientations=[control,load].map(({hands:{hand:{P}}})=>{
    const z=unit(subtract(P[17],P[1])),x=unit(cross(subtract(P[13],P[25]),z))
    return [x[2],cross(z,x)[2],z[2]]
  })
  const pictures={}
  if(input.pictures){
    const view=(name,frame,eye=[.21,-1,1.5],target=[36,9,92],span=330)=>{
      pictures[name+'.webp']=snapshot(frame.parts,{eye,target,span})
    }
    if(digit==='thumb'){
      view('through',miss,[-1,-1,.3])
      view('unobserved',control)
      view('approach',frames[0])
    }
    pictures[digit+'.webp']=captures['examples/fit/pump/'+digit+'.webp']
    view(digit+'-side',frames.at(-1),[-1,-1,.25],[0,0,100],178)
  }
  return {collisions,free,orientations,pictures,results:report.results,limbs}
}

if(input.poses)console.log(JSON.stringify(evaluate()))
else{
  const h=arm(input.q),skin=forearm(h,220)
  console.log(JSON.stringify(input.leading?
    leadingPad(h,skin,digit,[0,0,-1]):markPad(h,skin,digit)))
}
