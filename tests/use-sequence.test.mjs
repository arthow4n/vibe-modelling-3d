import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {action,position,sequence} from '../docs/objects/use-sequence.mjs'
import {guides} from '../docs/objects/use-guides.mjs'
import {duo} from '../docs/objects/dental-duo.mjs'
import {loadModel} from '../docs/objects/use-model.mjs'

const read=id=>JSON.parse(readFileSync(new URL('../docs/objects/'+id+'.json',import.meta.url)))

test('a use guide plays native stops in either direction and cuts only after a hold',()=>{
  const steps=[
    action('lift','Lift',{page:'case'},-5,[[10,2,'Raise'],[24,3,'Lift',{side:1}]]),
    action('turn','Turn',{page:'ring',at:1},90,[[0,4,'Return']],'angle')
  ]
  const all=sequence({steps})
  assert.deepEqual(all.chapters,[0,5])
  assert.equal(all.duration,9)
  assert.deepEqual(all.sample(0).state,{page:'case',at:-5})
  assert.equal(all.sample(.2).at,-5)
  assert.equal(all.sample(1.9).at,10)
  assert.deepEqual(all.sample(2).state,{page:'case',at:10,side:1})
  assert.deepEqual(all.sample(4.99).state,{page:'case',at:24,side:1})
  assert.deepEqual(all.sample(5).state,{page:'ring',at:1,angle:90})
  const clip=sequence({steps},'turn')
  assert.equal(clip.duration,4)
  assert.deepEqual(clip.sample(4).state,{page:'ring',at:1,angle:0})
  assert.throws(()=>sequence({steps},'missing'),/Missing use action/)
})

const reviews=[
  ['pixel-arc',['lift','turn','close'],['lift turn close']],
  ['lookout',['lift'],['lift remove refit']],
  ['flick',['flick'],['flick remove refit']],
  ['squirrel',['swing'],['swing remove refit']],
  ['glide-r2',['lift'],['lift turn close']],
  ['glide-r3',['remove'],['remove refit lift turn close']],
  ['pixel-three',['bow','glide','span'],['pickup brace hold']],
  ['pixel-pocket',['case'],['pickup hook hold fold']],
  ['pixel-grip',['case'],['scoop swivel remove lift refit']],
  ['sunglasses-shell',['box'],['open take']],
  ['sunglasses-carry',['slide','wrap'],['open take return close']],
  ['dental-pods',['pods'],['tall brush','short paste']],
  ['dental-wrap',['wrap'],['band front tip paste brush']],
  ['dental-duo',['cove','rail'],['release open paste brush seat tube close']],
  ['dental-cup',['case'],['open brush','open paste']]
]

// Sample the assemblies themselves. A changing number or camera on an
// otherwise fixed render would still pass a check of the captions alone.
function locations(parts){
  return parts.map(({mesh,shift})=>[shift,mesh.points[0],mesh.points.at(-1)])
}

for(const [id,pages,orders] of reviews)test(id+' uses the review meshes for each full guide and individual action',async()=>{
  const model=id==='dental-duo'?duo(read(id)):await loadModel(id,read)
  for(const page of pages){
    const choices=id==='dental-duo'?[model.guide[page]]:guides(model,page,new URLSearchParams({v:page}))
    assert.deepEqual(choices.map(g=>g.steps.map(s=>s.id).join(' ')),orders)
    for(const guide of choices){
      const full=sequence(guide)
      assert.ok(guide.name&&guide.notice)
      for(const [i,step] of guide.steps.entries()){
        const clip=sequence(structuredClone(guide),step.id)
        const start=full.chapters[i]
        // Decimal cue times accumulate differently on the whole timeline.
        const span=(full.chapters[i+1]??full.duration)-start
        assert.ok(Math.abs(clip.duration-span)<1e-12)
        assert.equal(clip.sample(0).at,step.start)
        let changed=false,elapsed=0
        const first=locations(model.pose(clip.sample(0).state).parts)
        for(const [to,seconds,caption] of step.cues){
          assert.ok(caption&&seconds>0&&Number.isInteger(to))
          for(const t of [elapsed,elapsed+seconds/2,elapsed+seconds-.01]){
            const {state}=clip.sample(t)
            assert.deepEqual(state,full.sample(start+t).state)
            const [tab,params]=position(state)
            assert.equal(tab,state.page)
            assert.equal(params.get(step.field),String(state[step.field]))
            const {parts,value,eye}=model.pose(state)
            assert.ok(parts.length&&eye.every(Number.isFinite))
            assert.ok(value&&!/undefined|NaN/.test(value))
            if(JSON.stringify(first)!==JSON.stringify(locations(parts)))changed=true
          }
          elapsed+=seconds
          assert.equal(clip.sample(elapsed-.01).at,to)
        }
        assert.ok(changed,guide.name+' · '+step.id)
      }
    }
  }
  if(id==='flick'){
    const [guide]=guides(model,'flick')
    const view=(page,at)=>model.pose({page,at})
    const folded=view('flick',0),turn=view('flick',7),hook=view('flick',8)
    assert.deepEqual(locations(folded.parts.slice(0,2)),locations(hook.parts.slice(0,2)))
    assert.deepEqual(turn.angles,[19,63,67])
    assert.deepEqual(hook.angles,[9,82,131])
    assert.equal(model.pose(sequence(guide).sample(7).state).value,'43.12 s in film')
    assert.deepEqual(locations(folded.parts),locations(view('flick',20).parts))
    assert.deepEqual(locations(view('remove',0).parts),locations(folded.parts))
    assert.deepEqual(view('off',0).parts.map(p=>p.name),['Body'])
    for(const at of [0,.5,1,1.25,1.5,2]){
      const {parts}=view('remove',at)
      assert.deepEqual(locations(parts),locations(view('refit',2-at).parts))
      for(const {shift} of parts.slice(1))
        assert.deepEqual(shift,[Math.max(0,at-1)*24,0,Math.min(1,at)*4.2])
    }
    const bend=bends=>model.pose({page:'bend',bends})
    assert.deepEqual(bend([90,120,190]).angles,[34,88,132])
    assert.deepEqual(bend([-6,NaN]).angles,[0,0,0])
    for(let i=0;i<3;i++){
      const single=bend([0,1,2].map(j=>i===j?15:0))
      const before=locations(folded.parts),after=locations(single.parts)
      assert.deepEqual(before.slice(0,2+i),after.slice(0,2+i))
      assert.notDeepEqual(before[2+i],after[2+i])
    }
  }
  if(id==='lookout'){
    const [guide]=guides(model,'lift')
    const view=(page,at)=>model.pose({page,at})
    const folded=view('lift',0),raised=view('lift',28)
    assert.deepEqual(locations(folded.parts)[0],locations(raised.parts)[0])
    assert.deepEqual(folded.parts[1].shift,raised.parts[1].shift)
    assert.deepEqual(view('off',0).parts.map(p=>p.name),['Body'])
    assert.deepEqual(locations(view('remove',1).parts),locations(view('lift',12).parts))
    for(const at of [0,.5,1,1.25,1.5,2])
      assert.deepEqual(locations(view('remove',at).parts),locations(view('refit',2-at).parts))
    const [x,y,z]=view('remove',2).parts[1].shift
    assert.ok(Math.abs(x-23.3-25*Math.sin(21*Math.PI/180))<1e-8)
    assert.equal(y,0)
    assert.ok(Math.abs(z-17.8-25*Math.cos(21*Math.PI/180))<1e-8)
    assert.equal(model.pose(sequence(guide).sample(10).state).value,'12°')
  }
  if(id==='squirrel'){
    const [guide]=guides(model,'swing')
    for(const mode of ['remove','refit']){
      const clip=sequence(guide,mode)
      const ticks=new Set()
      for(let i=0;i<=clip.duration*100;i++)ticks.add(clip.sample(i/100).at)
      assert.deepEqual([...ticks],Array.from({length:401},(_,i)=>i/100))
    }
    const lift=model.pose({page:'remove',at:1.5,detail:1})
    assert.equal(lift.value,'40° left · 1.3 mm up')
    assert.deepEqual(lift.parts[1].shift,[-30.6,0,7.6+1.3])
    assert.deepEqual(locations(model.pose({page:'remove',at:4}).parts),
      locations(model.pose({page:'refit',at:0}).parts))
    assert.deepEqual(locations(model.pose({page:'refit',at:4}).parts),
      locations(model.pose({page:'swing',at:0}).parts))
  }
  if(id==='dental-pods'){
    const [,paste]=guides(model,'pods')
    assert.match(sequence(paste,'short').sample(8).notice,/Part inspection only.*shoulder/)
  }
  if(id==='sunglasses-carry'){
    assert.deepEqual(guides(model,'printed'),[])
    const readout=at=>model.pose({page:'slide',view:'return',at}).value
    assert.deepEqual([0,62,100].map(readout),['80 mm up','Release','Withdraw'])
    for(const at of [0,60,61,72,73,100])assert.equal(model.build('slide','return',at).value,readout(at))
    for(const [kind,first,last] of [['wrap',-60,140],['slide',-22,136]]){
      const [guide]=guides(model,kind)
      const full=sequence(guide)
      const take=sequence(structuredClone(guide),'take')
      const back=sequence(structuredClone(guide),'return')
      assert.deepEqual(full.sample(14).state,{page:kind,view:'take',at:first})
      assert.deepEqual(full.sample(27.99).state,{page:kind,view:'return',at:last})
      assert.equal(take.sample(0).at,first)
      assert.equal(back.sample(back.duration).at,last)
      for(const [view,at,value] of [['take',first,'To the rim'],['return',last,'To the cover']]){
        const manual=model.build(kind,view,at)
        const movie=model.pose({page:kind,view,at})
        assert.equal(movie.value,value)
        assert.deepEqual(locations(manual.parts),locations(movie.parts))
      }
    }
    const [wrap]=guides(model,'wrap')
    assert.match(sequence(wrap,'open').sample(6.99).caption,/index finger/)
    assert.equal(sequence(wrap,'open').sample(6.99).at,46)
    assert.equal(sequence(wrap,'take').sample(0).notice,wrap.notice)
    assert.match(sequence(wrap,'close').sample(0).caption,/index pad/)
    const [slide]=guides(model,'slide')
    assert.equal(sequence(slide,'open').sample(3.99).at,45)
    assert.match(sequence(slide,'open').sample(8).caption,/exposed edge/)
    assert.match(sequence(slide,'close').sample(0).caption,/middle finger/)
  }
  if(id==='pixel-three'||id==='pixel-pocket'){
    const param=id==='pixel-three'?{path:'left'}:{variant:'1'}
    const [manual]=guides(model,'hold',new URLSearchParams({v:'glide',...param}))
    const start=position(sequence(manual).sample(0).state)
    start[1].set('hand',manual.hand)
    const [restored]=guides(model,...start)
    assert.deepEqual(restored,manual)
    const turn=sequence(restored,'hold')
    const {state,step}=turn.sample(turn.duration)
    assert.match(step.title,/left hand/)
    assert.equal(state.path||state.variant,id==='pixel-three'?'left':1)
    assert.equal(model.pose(state).value,'32° turn')
  }
})
