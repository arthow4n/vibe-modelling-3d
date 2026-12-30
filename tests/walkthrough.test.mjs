// Exercise the real inline player mathematics without installing a browser.
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'

const read = name => readFileSync(new URL('../cad_inspection/'+name, import.meta.url),'utf8')
const math = read('review.html').match(/<script id="review-math">([\s\S]*?)<\/script>/)[1]
const {orderedSteps,assembleTimeline,walkthroughLabels,transform,freeShot,frameCamera} = runInNewContext(
  math+'\n'+read('walkthrough.js')+'\n;({orderedSteps,assembleTimeline,walkthroughLabels,transform,freeShot,frameCamera})')
const axes = [[1,0,0],[0,1,0],[0,0,1]]
const shift = (x,y,z) => axes.map((row,i)=>[...row,[x,y,z][i]])
const meshes = Array.from({length:5},(_,i)=>({p:[i,0,0, i+1,1,1, i+1,0,-1]}))
function join(name,moving,fixed,dx){
  const frames=[shift(-dx,0,0),shift(-dx/2,0,0),shift(0,0,0)]
  const poses=frames.map((_,frame)=>({at:frame/2,frame,status:'passed',hits:[],still:'image'+frame}))
  const parts=[...fixed,...moving].map(name=>({name,mesh:Number(name)}))
  return {name,title:name,axes,parts,purpose:'Install',assembly:{
    steps:['first','second','carry'],fixed,moving,poses,frames,status:'passed',cues:[],
    moves:[{shift_mm:[dx,0,0],turn_deg:0}]
  }}
}
function bench(){
  const first=join('first',['1'],['0'],4)
  const second=join('second',['3'],['2'],3)
  const carry=join('carry',['2','3'],['0','1'],8)
  carry.axes=[[1,0,0],[0,-1,0],[0,0,-1]]
  return [first,second,carry]
}

test('a free camera preserves every kit, dissolve, move and handoff layer without touching the guide',()=>{
  const route=bench()
  route[0].assembly.fade='moving'
  const plan=assembleTimeline(route,meshes,390,530)
  const base=frameCamera([390,530,1,0,0,...axes.flat()].join(','))
  const offset=frameCamera([390,530,2,12,-7,0,1,0,-1,0,0,0,0,1].join(','))
  const kinds=new Set()
  for(const clip of plan.clips){
    const time=clip.start+clip.seconds*.471
    const guide=plan.sample(time),before=JSON.stringify(guide)
    const held=freeShot(guide,base,390,530)
    const moved=freeShot(guide,offset,1170,1060)
    kinds.add(guide.kind)
    assert.equal(moved.at,guide.at)
    for(const [i,{parts,alpha,slide,camera}] of guide.layers.entries()){
      const {camera:unchanged}=held.layers[i],layer=moved.layers[i]
      assert.equal(JSON.stringify(unchanged.axes),JSON.stringify(camera.axes))
      assert.equal(unchanged.scale,camera.scale)
      assert.equal(unchanged.pan[0],390*slide)
      assert.equal(layer.parts,parts)
      assert.equal(layer.alpha,alpha)
      assert.equal(layer.camera.center,camera.center)
      assert.equal(layer.camera.scale,4*camera.scale)
      assert.equal(layer.camera.pan[0],2*(12+780*slide))
      assert.equal(layer.camera.pan[1],-14)
      assert.equal(JSON.stringify(layer.camera.axes[0]),JSON.stringify(camera.axes[1]))
    }
    assert.equal(JSON.stringify(plan.sample(time)),before)
  }
  for(const kind of ['kit','setup','pan','move','finish'])assert.ok(kinds.has(kind))
})

test('reject a broken viewport, zoom, translation or camera basis before restoring a link',()=>{
  const params=[390,530,1,0,0,...axes.flat()]
  for(const bad of [null,'','1,2',...[ [0,0],[1,1e9],[2,-1],[3,Infinity],[4,''],[5,NaN],[13,-1],[6,.2] ]
    .map(([i,v])=>params.with(i,v).join(','))])assert.equal(frameCamera(bad),undefined)
})

test('Play all uses the exported order even from a rejected trial or a reordered selection',()=>{
  const [a,b,c]=bench(),trial=join('wrong',['1'],['0'],-4)
  trial.assembly.trial_of='first'
  const model={scenes:[c,trial,b,a],walkthroughs:[a.assembly.steps]}
  const steps=orderedSteps(trial.assembly,model)
  assert.deepEqual(Array.from(steps,s=>s.name),['first','second','carry'])
  assert.deepEqual(orderedSteps(null,model),steps)
  assert.equal(orderedSteps({...a.assembly,steps:['partial']},model),undefined)
})

test('a formed end first appears after threading and remains on the carried unit',()=>{
  const route=bench()
  route[0].assembly.forming='Form the second head.'
  route[0].assembly.formed_mesh=4
  route[2].parts.find(p=>p.name==='1').mesh=4
  const plan=assembleTimeline(route,meshes,390,530)
  const shot=plan.clips.find(c=>c.info.kind==='forming')
  const pin=t=>plan.sample(t).layers.flatMap(l=>l.parts).find(p=>p.name==='1').mesh
  assert.equal(pin(0),1)
  assert.equal(pin(shot.start),1)
  assert.equal(pin(shot.start+.75*shot.seconds),4)
  assert.equal(pin(plan.duration),4)
  assert.equal(pin(shot.start+.1*shot.seconds),1)
})

function screen(shot,width){
  const seen=new Map()
  for(const {parts,camera,alpha,slide} of shot.layers){
    if(alpha<1e-6)continue
    for(const part of parts){
      const xy=[]
      for(const point of [[0,0,0],...axes]){
        const v=transform(part.m,point)
        for(let i=0;i<2;i++){
          const d=camera.axes[i]
          const projection=d.reduce((s,n,j)=>s+n*(v[j]-camera.center[j]),0)
          xy.push(camera.scale*projection+(i?0:slide*width))
        }
      }
      seen.set(part.name,xy)
    }
  }
  return seen
}

test('No jumps at shot boundaries, including a change of workpiece and a carried half-turn',()=>{
  const route=bench()
  const original=assembleTimeline(route,meshes,390,530)
  for(const [w,h] of [[320,260],[390,530],[920,420]]){
    const plan=assembleTimeline(route,meshes,w,h)
    assert.deepEqual(plan.chapters,original.chapters)
    assert.equal(plan.duration,original.duration)
    for(const {start,seconds} of plan.clips){
      const before=screen(plan.sample(start-1e-8),w),after=screen(plan.sample(start+1e-8),w)
      assert.deepEqual([...before.keys()].sort(),[...after.keys()].sort())
      for(const [key,xy] of before)xy.forEach((v,i)=>assert.ok(Math.abs(v-after.get(key)[i])<.001))
      const half=plan.sample(start+seconds/2).layers[0].camera
      assert.ok(half.scale>0)
      for(const [i,row] of half.axes.entries())for(const [j,col] of half.axes.entries()){
        const dot=row.reduce((s,v,k)=>s+v*col[k],0)
        assert.ok(Math.abs(dot-Number(i===j))<1e-8)
      }
    }
    const last=plan.sample(plan.duration)
    assert.equal(last.kind,'finish')
    assert.equal(screen(last,w).size,4)
    for(const p of last.layers[0].parts)assert.deepEqual(transform(p.m,[1,2,3]),[1,2,3])
    const between=plan.chapters[1]-.3,earlier=plan.sample(between)
    plan.sample(plan.duration)
    assert.deepEqual(plan.sample(between),earlier)
  }
})

test('Scrubbing follows full screw turns around the world pivot, including the axial feed',()=>{
  const s=join('thread',['1'],['0'],0),a=s.assembly
  a.steps=['thread']
  a.moves=[{turn_deg:720,axis:[0,0,1],shift_mm:[0,0,4],pivot_mm:[3,0,0]}]
  a.frames=[shift(0,0,-4),shift(0,0,-2),shift(0,0,0)]
  const plan=assembleTimeline([s],meshes,390,540)
  const move=plan.clips.find(c=>c.info.kind==='move')
  for(const t of [.73,.1,.25,.5,.61,.1]){
    const shot=plan.sample(move.start+t*move.seconds)
    const p=shot.layers[0].parts.find(p=>p.name==='1')
    const [x,y,z]=transform(p.m,[4,0,0]),angle=shot.at*4*Math.PI
    assert.ok(Math.abs(x-3-Math.cos(angle))<1e-8)
    assert.ok(Math.abs(y-Math.sin(angle))<1e-8)
    assert.ok(Math.abs(z+4-shot.at*4)<1e-8)
  }
})

test('Hold a real failed sample and keep its condition through the final view and stills',()=>{
  const route=bench(),a=route[0].assembly
  a.status='failed'
  a.first_failed={sample:1}
  a.poses[1]={...a.poses[1],status:'failed',pairs:[{status:'failed',overlap_mm3:.12,first:'1',second:'0'}],
    hits:[{name:'overlap',mesh:4}]}
  a.fit_note='Check the two pads.'
  for(const stills of [false,true]){
    const plan=assembleTimeline(route,meshes,390,530,stills)
    const clip=plan.clips.find(c=>c.info.kind==='issue')
    assert.ok(clip.seconds>3)
    const shot=plan.sample(clip.start+clip.seconds/2)
    assert.equal(shot.at,.5)
    assert.equal(walkthroughLabels(plan,shot).flag,'Rigid check failed')
    assert.equal(walkthroughLabels(plan,plan.sample(plan.duration)).flag,'Assumes step 1 fits')
    assert.match(shot.caption,/0.12 mm³ overlap.*two pads/)
    if(stills)assert.equal(shot.still,'image1')
    else{
      assert.equal(shot.hits,a.poses[1].hits)
      assert.equal(shot.layers[0].parts.find(p=>p.name==='1').m,a.frames[1])
    }
    assert.equal(plan.firstIssue,0)
    assert.equal(plan.sample(plan.duration).index,2)
  }
})

test('Both assembly controls remember only a valid speed for this project and tolerate blocked storage',()=>{
  const rates=read('review.html').match(/function assemblyRates\(\)\{[\s\S]*?\n\}/)[0]
  const key='arthow4n/vibe-modelling-3d:assembly-speed:v1'
  const stored=new Map([['speed','4'],[key,'NaN']])
  const controls={joinRate:{add(){}},rate:{add(){}}},events={}
  const context={
    $:id=>controls[id],Option:class {},
    window:{addEventListener:(name,f)=>events[name]=f},
    localStorage:{getItem:k=>stored.get(k),setItem:(k,v)=>stored.set(k,v)}
  }
  const check=expected=>{
    for(const input of Object.values(controls))assert.equal(input.value,expected)
  }
  const choose=(input,value)=>{input.value=value;input.onchange()}
  runInNewContext(rates+'\nassemblyRates()',context)
  check('1.5')
  choose(controls.rate,'8')
  check('8')
  assert.deepEqual([...stored],[['speed','4'],[key,'8']])
  stored.set(key,'6')
  events.storage({key:'speed'})
  check('8')
  events.storage({key})
  check('6')
  stored.set(key,'0.5')
  events.pageshow({persisted:true})
  check('0.5')
  context.localStorage=null
  runInNewContext(rates+'\nassemblyRates()',context)
  check('1.5')
  choose(controls.joinRate,'4')
  check('4')
})

test('A long approach and a swing about a distant pin stay in view between checks',()=>{
  const s=join('swing',['1'],['0'],0),a=s.assembly
  a.steps=['swing']
  const approach={turn_deg:0,shift_mm:[0,80,0]}
  const turn={turn_deg:360,axis:[0,0,1],shift_mm:[0,0,0],pivot_mm:[40,0,0]}
  a.moves=[approach,turn]
  a.frames=[shift(0,-80,0)]
  a.poses=[{at:0,frame:0}]
  for(let i=0;i<=4;i++){
    const c=Math.cos(i*Math.PI/2),b=Math.sin(i*Math.PI/2)
    a.poses.push({at:1+i/4,frame:i+1})
    a.frames.push([[c,-b,0,40*(1-c)],[b,c,0,-40*b],[0,0,1,0]])
  }
  for(const [w,h] of [[320,530],[530,320]]){
    const plan=assembleTimeline([s],meshes,w,h)
    for(const c of plan.clips.filter(c=>c.info.kind==='move')){
      for(let j=0;j<=60;j++){
        const shot=plan.sample(c.start+j/60*c.seconds)
        const {camera,parts}=shot.layers[0]
        const m=parts.find(p=>p.name==='1').m
        for(const v of [[1,0,0],[2,1,1],[2,0,-1]]){
          const p=transform(m,v)
          assert.ok(Math.abs((p[0]-camera.center[0])*camera.scale)<w/2,'x at '+shot.at)
          assert.ok(Math.abs((p[1]-camera.center[1])*camera.scale)<h/2,'y at '+shot.at)
        }
      }
    }
  }
})
