import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import test from 'node:test'
import {fixture,events} from '../docs/objects/pixel-pickup.mjs'
import {sequence} from '../docs/objects/use-sequence.mjs'

const data=JSON.parse(readFileSync('docs/objects/pixel-pickup.json'))
const model=fixture(data)
const part=(scene,key)=>scene.parts.find(p=>p.key===key).mesh.points
const axes=[0,1,2],rad=Math.PI/180
function centre(points){
  return axes.map(i=>points.reduce((s,p)=>s+p[i],0)/points.length)
}
function near(first,second,tolerance=1e-5){
  assert.ok(first.every((v,i)=>Math.abs(v-second[i])<=tolerance),first+' ≠ '+second)
}

// The camera points down in the pocket. Check the stored rigid transform
// with an explicit rotation matrix, independent of the renderer's cross products.
function transform(f,[i,j,k]){
  const [w,x,y,z]=f.slice(4,8)
  const a=f[1]+(1-2*y*y-2*z*z)*i+2*(x*y-z*w)*j+2*(x*z+y*w)*k
  const b=f[2]+2*(x*y+z*w)*i+(1-2*x*x-2*z*z)*j+2*(y*z-x*w)*k
  const c=f[3]+2*(x*z-y*w)*i+2*(y*z+x*w)*j+(1-2*x*x-2*y*y)*k
  return [a,c,-b]
}

test('every draw event, free joint and contact belongs to the saved trace',()=>{
  let count=0,loaded=0,overlapWithoutForce=0
  for(const [page,t] of Object.entries(data.trials)){
    const stops=events(t)
    assert.equal(stops.at(-1)[1],t.frames.length-1)
    for(const [at,f] of t.frames.entries()){
      const scene=model.pose({page,at})
      assert.equal(scene.reading,f)
      if(Math.abs(f[0]-1000*(t.result.first_loss_s??Infinity))<1e-6){
        assert.ok(scene.pins.some(pin=>pin.text==='Lost · 0.00 N'))
      }
      near(centre(part(scene,'body')),transform(f,data.geometry.mid))
      const [x,y,z]=t.stem.map((d,i)=>f[10+i]+.5*d)
      near(centre(part(scene,'probe')),[x,z,-y])
      const a=rad*f[8],b=rad*f[9],{radius:r,centre:cy,pivot}=data.geometry
      const shift=r*(1-Math.cos(b))
      near(centre(part(scene,'ring')),transform(f,[-shift*Math.sin(a),cy+shift*Math.cos(a),pivot+r*Math.sin(b)]))
      assert.equal(scene.parts.some(p=>p.key==='contact'),f[19]!==null)
      assert.ok(Number.isFinite(scene.gap))
      if(f[19]){
        assert.ok(scene.gap<=1e-5 && scene.gap>=-t.result.max_depth_mm-1e-5)
        loaded++
        const [u,v,w]=f[19]
        near(centre(part(scene,'contact')),[u,w+.0005,-v])
      }else if(scene.gap< -1e-5)overlapWithoutForce++
      count++
    }
  }
  const final=data.trials.slip.frames.length-1
  assert.ok(readFileSync('README.md','utf8').includes('images/pickup/drop.webp#slip&at='+final+')'))
  assert.equal(count,2921)
  assert.equal(loaded,1471)
  assert.equal(overlapWithoutForce,7)
})

test('zero compression, separation and downward recontact are different events',()=>{
  const pose=(page,label)=>{
    const at=new Map(events(data.trials[page])).get(label)
    return model.pose({page,at})
  }
  // Independent segment distance checks on the recorded rigid transforms.
  near(['Lost','Last loss','End'].map(k=>pose('slip',k).gap),[.001678,.011244,16.789913])
  const lost=pose('diagonal','Lost'),away=pose('diagonal','Gap'),hit=pose('diagonal','Downforce')
  near([lost.gap,away.gap,hit.gap],[-.034089,4.238310,-.02803])
  assert.equal(lost.reading[17],0)
  assert.equal(away.reading[17],0)
  assert.ok(hit.reading[17]>0 && hit.reading[13]<-3)
  assert.ok(hit.pins.some(pin=>pin.text==='Hoop -3.07 N'))
  assert.ok(readFileSync('model/pixel_pickup/notes/mechanics.md','utf8').includes(
    '#diagonal&at='+new Map(events(data.trials.diagonal)).get('Gap')+'&detail=1)'))
})

test('all full gauges, offsets and ridge reversals preserve the rigid footprint',()=>{
  for(const entry of data.hulls){
    const {width:w,length:l,x,y,yaw:skew}=entry
    const size=model.gauges.findIndex(([a,b])=>a===w&&b===l)
    assert.ok(size>=0)
    const scene=model.pose({page:'bank',size,x,y,skew,at:135})
    const points=part(scene,'gauge')
    near(centre(points),[y,-x,11])
    const c=Math.cos(rad*skew),s=Math.sin(rad*skew)
    const a=points.map(([u,v])=>(-v-x)*c+(u-y)*s)
    const b=points.map(([u,v])=>(u-y)*c+(v+x)*s)
    near([Math.max(...a)-Math.min(...a),Math.max(...b)-Math.min(...b)],[w,l||w])
    assert.equal(Math.min(...points.map(p=>p[2])),6.5)
    assert.equal(Math.max(...part(scene,'ring').map(p=>p[2])),5.5)
  }
  for(const [page,w] of Object.entries(data.support.witnesses)){
    for(const [at,r] of w.states.entries()){
      const scene=model.pose({page,at})
      const underside=part(scene,'gauge').filter(p=>p[2]<10)
      const z=underside.map(p=>p[2])
      near([Math.max(...z)-Math.min(...z)],[r.rise_mm])
      for(const [x,,h] of underside)near([h],[6.5+(x-w.crest)*Math.tan(rad*r.tilt_deg)])
      near([centre(part(scene,'load'))[0]],[r.load_y])
    }
  }
})

test('guide and export sample only existing poses, including the five-degree map',()=>{
  const plan=sequence(model.guide)
  assert.deepEqual(new Set(plan.steps.map(s=>s.id)),
    new Set([...Object.keys(data.trials),'bank','map','full','disc','shift']))
  for(let i=0;i<Math.ceil(plan.duration*24);i++){
    const {state:{page,at},caption,step}=plan.sample(i/24)
    if(data.trials[page])assert.ok(data.trials[page].frames[at])
    else if(page==='map')assert.equal(at%5,0)
    else if(page!=='bank'){
      assert.ok(data.support.witnesses[page].states[at])
      assert.equal(at,step.cues.findIndex(cue=>cue[2]===caption))
    }
  }
})
