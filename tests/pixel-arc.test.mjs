// Check the released model against its assembly, print beds and manual stops.
import test from 'node:test'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {arc} from '../docs/objects/pixel-arc.mjs'
import {lane} from '../model/pixel_arc/engage.mjs'
import {bands,transverse} from '../docs/objects/sections.mjs'
import {sequence} from '../docs/objects/use-sequence.mjs'

const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
const model=file=>read('model/pixel_arc/'+file)
const sha=file=>createHash('sha256').update(model(file)).digest('hex')
const data=JSON.parse(read('docs/objects/pixel-arc.json'))
const product=read('docs/reviews/pixel-arc.html')
const source=arc(data)
const guide=sequence(source.guide)
const where=pose=>Object.fromEntries(pose.parts.map(p=>[p.key,p.mesh.points]))
const scene=(page,at)=>source.pose({page,at})

// Compare the shared player's compressed solids to the independent
// product tessellation, after the fully seated installation.
function sameContents(raw,shown){
  const packed=gunzipSync(Buffer.from(raw.data,'base64'))
  const points=new Float32Array(packed.buffer,packed.byteOffset,3*raw.vertices)
  const indices=new Uint32Array(packed.buffer,packed.byteOffset+points.byteLength,
    (packed.byteLength-points.byteLength)/4)
  function volume(xyz,ids){
    let v=0
    for(let i=0;i<ids.length;i+=3){
      const j=ids[i]*3,k=ids[i+1]*3,m=ids[i+2]*3
      v+=xyz[j]*(xyz[k+1]*xyz[m+2]-xyz[k+2]*xyz[m+1])
        +xyz[j+1]*(xyz[k+2]*xyz[m]-xyz[k]*xyz[m+2])
        +xyz[j+2]*(xyz[k]*xyz[m+1]-xyz[k+1]*xyz[m])
    }
    return v/6
  }
  function bounds(points){
    const lo=[Infinity,Infinity,Infinity],hi=lo.map(v=>-v)
    for(let i=0;i<points.length;i++){
      lo[i%3]=Math.min(points[i],lo[i%3])
      hi[i%3]=Math.max(points[i],hi[i%3])
    }
    return lo.concat(hi)
  }
  const visible=shown.points.flat()
  const a=volume(points,indices),b=volume(visible,shown.faces.flat())
  const box=bounds(visible)
  const error=Math.max(...bounds(points).map((v,i)=>Math.abs(v-box[i])))
  assert.ok(error<.01&&Math.abs(a/b-1)<.001,'Assembly and manual part envelopes or volumes differ')
}

test('Arc uses four real print beds and the same reviewed CAD',()=>{
  const report=JSON.parse(model('notes/beds.json'))
  assert.equal(sha('arc.py'),data.model)
  for(const [path,id] of Object.entries(report.source_sha256))assert.equal(sha(path),id)
  assert.deepEqual(Object.keys(report.beds).sort(),['back','full','rim','trial'])
  for(const [job,bed] of Object.entries(report.beds)){
    const file='arc_'+job+'.step'
    assert.ok(product.includes('/model/pixel_arc/'+file))
    assert.equal(bed.step_sha256,sha(file))
    assert.equal(bed.solids,['trial','full'].includes(job)?4:1)
  }
  const {trial,full,rim}=report.beds
  for(const key of ['rotor_x_mm','rotor_y_mm'])
    assert.ok(Math.abs(trial.commands[key]-full.commands[key])<.001)
  for(const {commands:c} of [trial,full]){
    assert.equal(c.roof_stations,322)
    assert.ok(c.roof_layers_min>=8&&c.roof_centre_layers>=9)
  }
  assert.ok(rim.commands.front_bias_min_mm>.07&&rim.commands.front_bias_max_mm<.09)
  assert.deepEqual(Object.keys(where(scene('lift',0))).sort(),['dummy','plate','ring','rotor','shield','sleeve'])
})

test('Arc loads from inside on both routes. The upright shortcut hits the swivel',()=>{
  const links=[...product.matchAll(/href="(pixel-arc-[0-9a-f]+\.html)#([^"]+)"/g)]
  const files=new Set(links.map(m=>m[1]))
  assert.equal(files.size,1)
  const html=read('docs/reviews/'+links[0][1])
  const exported=JSON.parse(html.split('id="data">')[1].split('</script>')[0])
  assert.equal(exported.source,'arc_guide.py')
  const installed=exported.scenes.find(s=>s.name==='port').parts
  for(const {name,mesh} of installed)if(name!=='cable')
    sameContents(exported.meshes[mesh],source.base[name])
  const [whole,trial]=exported.walkthroughs
  assert.deepEqual(whole,['wheel','hoop','cover','dummy','wrap','port'])
  assert.deepEqual(trial,['trial-wheel','trial-hoop','trial-cover','trial-board'])
  const checks=Object.fromEntries(exported.scenes.map(s=>[s.name,s.assembly]))
  for(const id of whole.concat(trial)){
    const a=checks[id]
    assert.equal(a.status,'passed')
    assert.ok(a.calculation_completed&&a.separated_start)
    assert.ok(a.poses.every(p=>p.pairs.length===a.fixed.length*a.moving.length))
  }
  assert.equal(checks.wrap.formed_fit.length,5)
  assert.ok(checks.wrap.formed_fit.every(s=>s.status==='passed'))
  const wrong=checks['hoop-trial']
  assert.equal(wrong.trial_of,'hoop')
  assert.equal(wrong.status,'failed')
  assert.equal(wrong.maximum_sampled_overlap.sample,7)
  const starts=[]
  for(const [,,hash] of links){
    const params=new URLSearchParams(hash.replaceAll('&amp;','&'))
    if(params.has('play'))starts.push(params.get('start')||whole[0])
    else assert.ok(checks[params.get('view')].poses[+params.get('sample')])
  }
  assert.deepEqual(starts,[whole[0],trial[0]])
})

test('Arc stays together through the joins and turns the phone around a stationary grip',()=>{
  const [lift,turn,close]=source.guide.steps
  const raised=where(scene('lift',lift.cues.at(-1)[0]))
  const portrait=where(scene('turn',0)),landscape=where(scene('turn',90))
  assert.deepEqual(raised,portrait)
  assert.deepEqual(raised,where(scene('close',close.start)))
  assert.deepEqual(portrait,where(scene('turn',360)))
  for(const key of Object.keys(raised)){
    if(key==='ring'||key==='rotor')assert.deepEqual(portrait[key],landscape[key])
    else assert.notDeepEqual(portrait[key][0],landscape[key][0])
  }
  assert.equal(turn.start,0)
  assert.deepEqual(where(source.pose(guide.sample(0).state)),where(source.pose(guide.sample(guide.duration).state)))
  const {puck}=JSON.parse(model('notes/fit.json'))
  for(let at=0;at<=15;at++){
    const gauge=scene('mount',at).parts.find(p=>p.key==='gauge')
    assert.equal(gauge.color==='#b64651',puck[at+'deg_0_0'][1]>.0001)
  }
  const disc=scene('mount',6).parts.find(p=>p.key==='gauge')
  assert.equal(disc.kind,'reference')
  assert.notEqual(disc.color,scene('mount',5).parts.find(p=>p.key==='gauge').color)
})

test('A low entry works near USB. The same contact can close an off-centre bow',()=>{
  const parked=lane()
  assert.equal(parked(180).block,'rotor')
  for(const angle of [0,20,-20])assert.ok(parked(angle).drive>3)
  for(const angle of [45,-45])assert.ok(parked(angle).drive<0)
})

test('Section cuts stay closed on both axes at every manual degree',()=>{
  for(const [page,max] of [['lift',130],['turn',360]]){
    for(let at=0;at<=max;at++){
      const pose=scene(page,at)
      for(const name of ['hinge','flange']){
        const cut=source.section(pose,name)
        for(const {key,d} of cut){
          assert.doesNotMatch(d,/NaN|undefined/)
          if(key!=='ring'||name==='hinge')assert.match(d,/Z$/)
        }
      }
    }
  }
  const spans=(key,x,y)=>bands(transverse(source.base[key],x),y)
  const roof=spans('rotor',19.4837,data.pivot[1])
  assert.equal(roof.length,1)
  const [lo,hi]=roof[0]
  assert.ok(hi-lo>1.89&&hi-lo<1.91)
  const journal=spans('ring',19.4837,data.pivot[1])[0]
  assert.ok(journal[1]<lo&&journal[0]>.6)
})
