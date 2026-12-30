import {launchBrowser,openReview} from '../cad_inspection/read-sketch.mjs'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import test from 'node:test'
import {bindControls,bindGuides,browserFrames,playback,sceneId} from '../examples/fit/controls.mjs'
import {witness} from '../examples/fit/action.mjs'
import {decisions} from '../examples/fit/review.mjs'
import {inspectPose} from '../examples/fit/scene.mjs'
import {partsFor,rules} from '../model/sunglasses_slide/action.mjs'
import {actions,position,product} from '../docs/objects/sunglasses-use.mjs'
import {support} from '../docs/objects/sunglasses-grips.mjs'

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

test('a use guide cannot skip a frame, add an action or substitute a different valid pose',()=>{
  const row={route:'#lever',start:0,end:2,frames:['a','b','c']}
  const shots=row.frames.map((frame,at)=>({route:row.route,at,frame}))
  const bind=(frames,rows=[{...row}])=>bindGuides(rows,[{guide:'#lever&play=use',shots:frames}])
  assert.equal(bind(shots)[0].guide,'#lever&play=use')
  assert.throws(()=>bind(shots.slice(0,2)),/Incomplete/)
  assert.throws(()=>bind([shots[0],shots[2]]),/differs/)
  assert.throws(()=>bind([shots[0],{...shots[1],frame:'c'},shots[2]]),/differs/)
  assert.throws(()=>bind([...shots,{...shots[0],route:'#extra'}]),/Unknown/)
  assert.throws(()=>bind(shots,[{...row},{...row,route:'#missing'}]),/Missing/)
})

test('playback has to visit every position and keep the same hand at joins',()=>{
  const routes=[{route:'#reach',start:-1,end:1,frames:['free','near','held']},
    {route:'#lift',start:0,end:1,frames:['held','up']}]
  const rows=routes.flatMap(({route,start,frames})=>frames.map((scene,i)=>({route,scene,at:start+i})))
  assert.deepEqual(playback(routes,[rows]),[['#reach','#lift']])
  assert.deepEqual(playback(routes,[rows],[rows]),[['#reach','#lift']])
  assert.deepEqual(playback(routes,[],[rows]),[['#reach','#lift']])
  assert.throws(()=>playback(routes,[rows],[rows.slice(0,3)]),/different routes/)
  assert.throws(()=>playback(routes,[rows],[rows.toSpliced(1,1)]),/Skipped/)
  assert.throws(()=>playback(routes,[rows.toSpliced(1,1)]),/Skipped/)
  assert.throws(()=>playback(routes,[rows.slice(0,-1)]),/Incomplete/)
  routes[1].frames[0]=rows[3].scene='other hand'
  assert.throws(()=>playback(routes,[rows]),/Disconnected/)
})

test('the returning hand releases the frame before it withdraws and moves to the cover',()=>{
  for(const kind of ['slide','wrap']){
    const m=partsFor(kind)
    const returning=at=>product(m,kind,'return',at).value
    assert.equal(returning(60),'0 mm up')
    assert.equal(returning(61),'Release')
    assert.equal(returning(72),'Release')
    assert.equal(returning(73),'Withdraw')
    assert.equal(returning(100),'Withdraw')
    assert.equal(returning(101),'To the cover')
  }
})

test('strategy comparisons have to follow the actual order through release',()=>{
  const controls={reach:{route:'#1'},lift:{route:'#2'}},sequences=[['#1','#2']]
  const record='grip.md',views=[{record}],results={reach:{views},lift:{views}}
  const task={actions:['reach','lift'],chosen:'Two hands',alternative:'One hand',record}
  const run=(group,text='| Two hands | held |\n| One hand | blocked |')=>
    decisions([group],controls,sequences,results,()=>text)
  assert.deepEqual(run(task),[task])
  assert.throws(()=>run({...task,actions:['lift','reach']}),/Compare two strategies/)
  assert.throws(()=>run({...task,alternative:task.chosen}),/Compare two strategies/)
  assert.throws(()=>run(task,'| Two hands | held |'),/Describe both/)
  controls.reach.end=10
  controls.lift.start=0
  results.reach.release=7
  results.lift.acquire=4
  assert.throws(()=>run(task),/Compare the free hand/)
  results.lift.views=[{at:2,record}]
  assert.deepEqual(run(task),[task])
  results.lift.views=[]
  assert.throws(()=>run(task),/alongside the recordings/)
})

let skip=false
try{createRequire(import.meta.url).resolve('playwright')}catch{skip='Needs Playwright'}
test('the actual public controls paint exactly the surfaces exercised offline',{skip},async()=>{
  const {routes,assets,sequences}=await browserFrames('docs/reviews/sunglasses-carry.html')
  assert.deepEqual(sequences.map(s=>s.join(' ')).sort(),['slide','wrap'].map(kind=>
    Object.keys(actions).map(step=>'#'+kind+'&view='+step).join(' ')))
  // The printed comparator is fetched even though it has no active fingers.
  assert(assets.includes('docs/objects/sunglasses-e.json'))
  assert.equal(new Set(routes.map(r=>r.guide)).size,2)
  for(const row of routes)assert.match(row.guide,/&play=use/)
  const check=bindControls(routes)
  for(const kind of ['slide','wrap']){
    const m=partsFor(kind)
    for(const step of Object.keys(actions)){
      const spec=rules(kind,step,m),tick=check.action(spec)
      for(let at=spec.start;at<=spec.end;at++){
        const {parts}=product(m,kind,step,at)
        tick({at,parts})
        if(kind==='slide'&&step==='open'&&at===45){
          // Keep the roof at the shared reading. A half-step lag of the
          // driving hand clears every solid but loses the thumb contact.
          const late=at-.5
          const delayed=[...parts.slice(0,-1),product(m,kind,step,late).parts.at(-1)]
          const hands={Support:support(kind),'Right hand':position(kind,step,late).right}
          const pose=inspectPose('lag',delayed,hands,spec.neighbourGap)
          const {h,skin}=pose.actor(spec.actor)
          const hit=witness(h,skin,'thumb',pose.object(spec.object).target,1)
          assert(hit.gap>spec.pads[0].gap)
          // Reject both the delayed contact and an otherwise valid next pose.
          const next=product(m,kind,step,at+1).parts.at(-1)
          for(const wrong of [delayed,[...parts.slice(0,-1),next]]){
            const drift=bindControls(routes).action({...spec})
            for(let i=spec.start;i<at;i++)drift({at:i,parts:product(m,kind,step,i).parts})
            assert.throws(()=>drift({at,parts:wrong}),/displayed geometry/)
          }
        }
      }
    }
  }
  assert.equal(Object.keys(check.finish()).length,routes.length)
})

test('a shared pause keeps the same task framing until Reset',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  const tab=await browser.newPage({viewport:{width:790,height:950}})
  const page='reviews/sunglasses-carry.html'
  const hash='#wrap&view=open&at=46&eye=-0.26429%2C0.26287%2C0.6'
  await openReview(tab,{page,hash})
  const sequence=tab.locator('#sequence')
  await sequence.click()
  await tab.waitForFunction(()=>document.querySelector('#stroke').valueAsNumber>=3)
  await sequence.click()
  await tab.locator('#share').click()
  const pixels=()=>tab.evaluate(async()=>{
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
    return document.querySelector('canvas').toDataURL()
  })
  const frame=await pixels()
  const at=await tab.inputValue('#stroke')
  assert.match(tab.url(),/eye=-0.26429%2C0.26287%2C0.6/)
  await tab.reload({waitUntil:'networkidle'})
  // A quiet network can precede model setup. Orbit hides the poster
  // after painting the requested pose into the visible canvas.
  await tab.locator('.scene:has(#poster[hidden]) canvas').waitFor()
  assert.equal(await tab.inputValue('#stroke'),at)
  assert(frame===await pixels(),'The paused canvas changed on reopening its shared link')
  await tab.locator('#reset').click()
  assert.doesNotMatch(tab.url(),/overview=|eye=/)
})
