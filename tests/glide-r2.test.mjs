import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {withUse} from '../docs/portable-review.mjs'
import {loadModel} from '../docs/objects/use-model.mjs'
import {sections,slide} from '../docs/objects/glide-r2.mjs'
import {guides} from '../docs/objects/use-guides.mjs'
import {sequence} from '../docs/objects/use-sequence.mjs'

const read=file=>readFileSync(new URL('../'+file,import.meta.url),'utf8')
const main=read('docs/reviews/glide-r2.html')
const source=await loadModel('glide-r2',id=>JSON.parse(read('docs/objects/'+id+'.json')))
const part=(scene,key)=>scene.parts.find(p=>p.key===key).mesh
const bounds=({points},i)=>[Math.min(...points.map(p=>p[i])),Math.max(...points.map(p=>p[i]))]

test('the original STEP links survive as history and the current print links match the checked jobs',()=>{
  const file='docs/reviews/pixel-three.html'
  const page=withUse(read(file),file)
  assert.ok(page.includes('glide-r2.html#print'))
  assert.match(page,/<details><summary>Identify the old parts · Do not reprint<\/summary>.*glide_trial\.step.*compare\.step.*<\/details>/)
  assert.doesNotMatch(page,/Try Glide for lift|Choose a trial|Cut straight 1.75/)
  assert.equal(page,withUse(page,file))
  const folder='model/pixel_three/'
  const {beds,source_sha256}=JSON.parse(read(folder+'notes/glide_r2_beds.json'))
  const sha=f=>createHash('sha256').update(readFileSync(new URL('../'+f,import.meta.url))).digest('hex')
  assert.deepEqual(beds.map(b=>b.solids),[3,5,6])
  for(const [name,sum] of Object.entries(source_sha256))assert.equal(sha(folder+name),sum,name)
  for(const job of beds){
    assert.ok(main.includes('/blob/master/'+folder+job.name+'.step"'))
    assert.equal(sha(folder+job.name+'.step'),job.step_sha256)
    assert.equal(sha(folder+job.name+'.py'),job.orca.cad.source_sha256)
    assert.equal(job.orca.cad.step_sha256,job.step_sha256)
    assert.equal(job.orca.cad.stl_sha256,job.stl_sha256)
    for(const profile of Object.values(job.orca.profiles))assert.equal(sha(profile.file),profile.sha256)
    assert.ok(job.orca.review_required && job.orca.support_probe.generated)
    assert.ok(job.interface_commands.left>0 && job.interface_commands.right>0)
    for(const k of ['keeper_entry_mm','ramp_spare_mm','bore_mm','slot_mm'])assert.ok(job.command_screen[k]>0)
  }
  assert.doesNotMatch(main,/href="[^"]+\.stl"|\/glide_trial\.step/)
})

test('the published guide inserts the raw keeper and tests the formed keeper on both routes',()=>{
  const file=main.match(/data-assembly href="([^"]+)#play=all&amp;start=trial-hoop"/)[1]
  assert.ok(main.includes(file+'#play=all"')&&main.includes(file+'#view=trial-keeper&amp;sample=20"'))
  const json=read('docs/reviews/'+file).split('id="data">')[1].split('</script>')[0]
  const data=JSON.parse(json)
  assert.equal(data.source,'glide_r2_guide.py')
  assert.equal(data.walkthroughs.length,2)
  const scenes=new Map(data.scenes.map(s=>[s.name,s]))
  const check=k=>scenes.get(k).assembly
  const mesh=k=>scenes.get(k).parts.find(p=>p.name==='keeper').mesh
  const [whole,trial]=data.walkthroughs
  assert.deepEqual(whole,['hoop','pin','keeper','trim','mount','rest','shield'])
  assert.deepEqual(trial,['hoop','pin','keeper','mount','rest','shield','dummy'].map(k=>'trial-'+k))
  for(const k of [...whole,...trial]){
    const a=check(k)
    assert.ok(a.calculation_completed&&a.separated_start)
    assert.ok(a.poses.every(p=>p.pairs.length===a.fixed.length*a.moving.length))
    assert.equal(a.status,['trim','mount'].includes(k)?'failed':'passed',k)
    if(k.endsWith('pin'))assert.ok(a.minimum_sampled_gap.gap_mm>=.15)
    if(k.endsWith('keeper')){
      assert.equal(a.formed_fit.length,3)
      assert.ok(a.formed_fit.every(r=>r.status==='passed'))
      assert.notEqual(mesh(k),a.formed_mesh)
      assert.equal(a.formed_mesh,mesh(k.replace('keeper','mount')))
      assert.match(a.forming,/Fold flat before heat staking/)
    }
  }
  assert.equal(check('trim').poses.at(-1).status,'passed')
  assert.equal(check('mount').poses.at(-1).hits.length,3)
  assert.ok(check('trim-trial').maximum_sampled_overlap.overlap_mm3>check('trim').maximum_sampled_overlap.overlap_mm3)
})

test('drift stops, moving sections and return are tied to the R2 hardware',()=>{
  for(const sign of [-1,1]){
    const pins=source.pose({page:'walk',at:sign*5}).parts.filter(p=>p.key==='axle')
    assert.deepEqual(bounds(pins[0].mesh,0),[-21+5*sign,21+5*sign])
    assert.deepEqual(bounds(pins[1].mesh,0),[-20.23+.25*sign,19.77+.25*sign])
  }
  const closed=source.pose({page:'lift',at:0})
  assert.deepEqual(bounds(part(closed,'axle'),0),[-20.23,19.77])
  for(const at of [0,5,17,18,95,110]){
    const pose=source.pose({page:'lift',at})
    const y=part(pose,'axle').points[0][1]
    assert.ok(Math.abs(y-part(closed,'axle').points[0][1]-slide(at))<1e-8)
    assert.deepEqual(part(pose,'keeper').points,part(closed,'keeper').points)
    const cuts=sections(pose)
    const visible=cut=>cut.map(([,d])=>Boolean(d&&!d.includes('NaN')))
    assert.deepEqual(visible(cuts.axis),[true,true,true,true])
    // At X = 18.85 the second cut is outside the 16.9 mm half-width of the hoop.
    assert.deepEqual(visible(cuts.posts),[true,false,true,true])
    assert.equal(cuts.posts[1][1],'')
  }
  assert.equal(slide(0),0)
  assert.equal(slide(18),3.6)
  assert.ok(bounds(part(source.pose({page:'fit',at:3}),'keeper'),2)[1]>6.8)
  assert.ok(bounds(part(source.pose({page:'fit',at:4}),'keeper'),2)[1]<5.9)
  const [guide]=guides(source,'lift',new URLSearchParams())
  const action=sequence(guide)
  for(const t of action.chapters.slice(1)){
    const parts=dt=>source.pose(action.sample(t+dt).state).parts
    assert.deepEqual(parts(-.01),parts(0))
  }
  assert.deepEqual(source.pose(action.sample(action.duration).state).parts,closed.parts)
})
