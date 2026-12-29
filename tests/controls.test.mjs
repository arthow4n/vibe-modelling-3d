import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import test from 'node:test'
import {bindControls,browserFrames,sceneId} from '../examples/fit/controls.mjs'
import {partsFor,rules} from '../model/sunglasses_slide/action.mjs'
import {actions,product} from '../docs/objects/sunglasses-use.mjs'

test('bind the adapter to visible controls, including hides, jumps and extra actions',()=>{
  const triangle={name:'lever',mesh:{points:[[0,0,0],[0,1,0],[1,0,0]],faces:[[0,1,2]]}}
  const sample=at=>({at,parts:[{...triangle,shift:[0,0,at]}]})
  const frames=[-1,0,1].map(at=>sceneId(sample(at).parts))
  const control={route:'#lever',start:-1,end:1,frames},spec={...control,label:'raise'}
  const begin=()=>bindControls([control])
  assert.throws(()=>begin().action({...spec,start:0}),/range/)
  const shortened=begin()
  shortened.action(spec)(sample(-1))
  assert.throws(()=>shortened.finish(),/Incomplete/)
  for(const wrong of [sample(1),{at:0,parts:[]},{at:0,parts:sample(1).parts},
    {at:0,parts:[{...triangle,mesh:{...triangle.mesh,faces:[[0,2,1]]}}]}]){
    const tick=begin().action(spec)
    tick(sample(-1))
    assert.throws(()=>tick(wrong),/displayed geometry/)
  }
  const extra=bindControls([control,{...control,route:'#second'}])
  const tick=extra.action(spec)
  for(const at of [-1,0,1])tick(sample(at))
  assert.throws(()=>extra.finish(),/Unchecked public action #second/)
})

let skip=false
try{createRequire(import.meta.url).resolve('playwright')}catch{skip='Needs Playwright'}
test('the actual public controls paint exactly the surfaces exercised offline',{skip},async()=>{
  const {routes,assets}=await browserFrames('docs/reviews/sunglasses-carry.html')
  // The printed comparator is fetched even though it has no active fingers.
  assert(assets.includes('docs/objects/sunglasses-e.json'))
  const check=bindControls(routes)
  for(const kind of ['slide','wrap']){
    const m=partsFor(kind)
    for(const step of Object.keys(actions)){
      const spec=rules(kind,step,m),tick=check.action(spec)
      for(let at=spec.start;at<=spec.end;at++){
        const {parts}=product(m,kind,step,at)
        tick({at,parts})
        if(kind==='slide'&&step==='open'&&at===45){
          // Keep the roof at the shared reading. Substituting even the next
          // valid arm pose cannot stand in for what the owner actually saw.
          const drift=bindControls(routes).action({...spec})
          for(let i=spec.start;i<at;i++)drift({at:i,parts:product(m,kind,step,i).parts})
          const next=product(m,kind,step,at+1).parts.at(-1)
          assert.throws(()=>drift({at,parts:[...parts.slice(0,-1),next]}),/displayed geometry/)
        }
      }
    }
  }
  assert.equal(Object.keys(check.finish()).length,routes.length)
})
