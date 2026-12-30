import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {loadModel} from '../docs/objects/use-model.mjs'
import {release} from '../docs/objects/glide-r3.mjs'
import {guides} from '../docs/objects/use-guides.mjs'
import {sequence} from '../docs/objects/use-sequence.mjs'

const read=f=>readFileSync(new URL('../'+f,import.meta.url),'utf8')
const model=id=>loadModel(id,k=>JSON.parse(read('docs/objects/'+k+'.json')))
const [source,earlier]=await Promise.all(['glide-r3','glide-r2'].map(model))
const main=read('docs/reviews/glide-r3.html')
const folder='model/pixel_three/'
const r2=['hub','ring','axle','keeper']
const corners=['tr','bl','tl','br']
const pose=(page,at)=>source.pose({page,at})
const byKey=scene=>Object.fromEntries(scene.parts.map(p=>[p.key,p]))
const base=byKey(pose('lift',0))
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,a+' vs '+b)
const keys=Object.keys(base)

test('R3 print links, source, settings and candidate supports match all three checked beds',()=>{
  const {beds,source_sha256,settings}=JSON.parse(read(folder+'notes/glide_r3_beds.json'))
  const sha=f=>createHash('sha256').update(readFileSync(new URL('../'+f,import.meta.url))).digest('hex')
  assert.deepEqual(beds.map(b=>b.solids),[3,4,7])
  assert.equal(settings.printer_model,'Qidi Q2C')
  assert.deepEqual(settings.filament_type,['PETG'])
  assert.equal(settings.enable_support,'0')
  assert.ok(main.includes('../images/three/r3-bed.png'))
  for(const [name,sum] of Object.entries(source_sha256))assert.equal(sha(folder+name),sum,name)
  for(const job of beds){
    assert.ok(main.includes('/blob/master/'+folder+job.name+'.step"'))
    assert.ok(main.includes(job.orca.plate_estimates[0].filament_g.toFixed(2)+' g STEP'))
    assert.equal(sha(folder+job.name+'.step'),job.step_sha256)
    assert.equal(sha(folder+job.name+'.py'),job.orca.cad.source_sha256)
    assert.equal(job.orca.cad.step_sha256,job.step_sha256)
    assert.equal(job.orca.cad.stl_sha256,job.stl_sha256)
    for(const profile of Object.values(job.orca.profiles))assert.equal(sha(profile.file),profile.sha256)
    assert.ok(job.orca.review_required && job.orca.support_probe.generated)
    assert.ok(job.max_coordinate_error_mm<=.005&&job.max_relative_volume_error<=.001)
    const probe=job.interface_commands.commands,metrics=job.command_screen
    assert.ok(metrics.plate_edge_mm>8&&metrics.plate_gap_mm>5)
    assert.equal(Object.keys(probe).length,job.solids===3?1:job.solids===4?4:6)
    assert.ok(Object.values(probe).every(x=>x>0))
    for(const k of ['rear_nut','nut_slide','front_head','front_pilot','shield_entry','least_start_overlap'])
      assert.ok(metrics[k+'_mm']>0)
    if(job.solids===7){
      for(const k of ['centred_radial','raised_radial','keeper_entry','ramp_spare','bore','slot'])
        assert.ok(metrics[k+'_mm']>0)
      assert.equal(metrics.rest_axial_space_mm,0)
      assert.equal(metrics.axial_swivel_space_mm,.2)
    }
  }
  assert.doesNotMatch(main,/href="[^"]+\.stl"|\/glide_trial\.step/)
})

test('ordinary lift, turn, fold and disc checks never drive a screw or the case',()=>{
  assert.equal(keys.length,29)
  const fixed=keys.filter(k=>!r2.includes(k))
  assert.equal(fixed.filter(k=>k.includes('_')).length,20)
  // Every integer setting in the manual controls, including backwards
  // rotation. No released screw, dislodged nut or shifted stationary part.
  for(const [page,max] of [['lift',110],['turn',360],['close',110],['mount',360]]){
    for(let n=0;n<=max;n++){
      const at=page==='close'?max-n:n
      const poseNow=pose(page,at),now=byKey(poseNow)
      for(const k of fixed){
        assert.equal(now[k].mesh,base[k].mesh,k)
        assert.deepEqual(now[k].shift,base[k].shift,k)
      }
      if([0,5,17,18,32,95,110,180,270,360].includes(at)){
        const reference=byKey(earlier.pose({page,at}))
        for(const k of r2)assert.deepEqual(now[k].mesh,reference[k].mesh,k)
      }
      // A conservative 35 mm cylinder also guards every threaded part.
      if(page==='turn'&&at===0){
        for(const key of fixed.filter(k=>k.includes('_')))
          assert.ok(now[key].mesh.points.every(([x,y])=>Math.hypot(x,y+19.2)>37.5),key)
      }
      if(page==='lift'||page==='turn'){
        for(const k of r2)assert.ok(now[k].mesh.points.every(([x,y])=>Math.hypot(x,y+19.2)<35),k)
      }
    }
  }
  close(pose('lift',18).travel,3.6)
  assert.deepEqual(pose('close',0).parts,pose('lift',0).parts)
})

test('four independent screw paths follow the thread before the rim or dummy can move',()=>{
  const front=corners.map(k=>'front_'+k)
  assert.equal(pose('remove',50).value,'1 of 4 out')
  assert.equal(pose('remove',200).value,'Screws out')
  assert.equal(pose('refit',350).value,'1 of 4 in')
  for(const [i,k] of corners.entries()){
    for(let dt=0;dt<=26;dt++){
      const t=50*i+dt
      const {x,y,angle,shift}=release(t,k)
      close(shift[2],.4*angle/360)
      close(shift[1],0)
      if(dt===26)close(2+shift[2],.6)
      const now=byKey(pose('remove',t))
      const [a,b]=base['front_'+k].mesh.points[10]
      const [u,v]=now['front_'+k].mesh.points[10]
      const theta=angle*Math.PI/180
      close(u-x,(a-x)*Math.cos(theta)-(b-y)*Math.sin(theta))
      close(v-y,(a-x)*Math.sin(theta)+(b-y)*Math.cos(theta))
      for(const id of keys.filter(key=>!front.includes(key))){
        assert.equal(now[id].mesh,base[id].mesh)
        assert.deepEqual(now[id].shift,base[id].shift)
      }
    }
    const parked=release(200,k)
    assert.ok(Math.abs(parked.y+parked.shift[1])-2>83.4)
    assert.ok(2+parked.shift[2]<-10)
  }
  const moving=byKey(pose('remove',275)),out=byKey(pose('remove',375))
  assert.ok(moving.rim.shift[0]<0&&-2.2+moving.rim.shift[2]<-10)
  close(moving.phone.shift[2],0)
  assert.ok(out.phone.shift[0]>0&&4+out.phone.shift[2]<-10)
  const kept=keys.filter(k=>![...front,'phone','rim'].includes(k))
  for(const t of [0,13,137,200,245,350,400,450,500]){
    const now=pose('remove',t)
    assert.deepEqual(now.parts,pose('refit',500-t).parts)
    if(t<400)continue
    for(const p of now.parts.filter(p=>kept.includes(p.key))){
      assert.equal(p.shift,undefined)
      const a=Math.PI*(t-400)/100
      // Every vertex stays with the unbacked tray during inversion.
      const orig=base[p.key].mesh.points
      for(const [i,[x,y,z]] of p.mesh.points.entries()){
        const [u,v,w]=orig[i]
        close(x,u*Math.cos(a)+w*Math.sin(a))
        close(y,v)
        close(z,w*Math.cos(a)-u*Math.sin(a))
        assert.ok(Math.abs(x)<91-40.3)
      }
    }
  }
})

test('the sections show separate releases and the complete use sequence rejoins the fitted pose',()=>{
  const cut=(at,corner)=>Object.fromEntries(source.section(at,corner).map(row=>[row.key,row.d]))
  const fitted=cut(0,true),open=cut(500,true)
  assert.deepEqual(Object.keys(open),['tray','shield','trap_tr'])
  for(const k of Object.keys(open))assert.ok(open[k]&&open[k]===fitted[k])
  for(const at of [0,13,26,40,245,300,350,450,500]){
    const post=cut(at,false)
    for(const k of ['tray','shield','nut_tr','back_tr'])assert.equal(post[k],cut(0,false)[k])
    if(at>=40)assert.ok(!cut(at,true).front_tr)
  }
  assert.notEqual(fitted.front_tr,cut(13,true).front_tr)
  const guide=guides(source,'remove',new URLSearchParams())[0]
  const route=sequence(guide)
  assert.deepEqual(guide.steps.map(s=>s.id),['remove','refit','lift','turn','close'])
  for(const t of route.chapters.slice(1)){
    const parts=dt=>source.pose(route.sample(t+dt).state).parts
    assert.deepEqual(parts(-.01),parts(0))
  }
  assert.deepEqual(source.pose(route.sample(route.duration).state).parts,pose('lift',0).parts)
})

test('published assembly installs all fasteners, compares a blocked shortcut and preserves the R2 staking step',()=>{
  const file=main.match(/data-assembly href="([^"]+)#play=all&amp;start=hoop"/)[1]
  assert.ok(main.includes(file+'#play=all"')&&main.includes(file+'#view=coupon-trap-tr&amp;sample=15"'))
  const data=JSON.parse(read('docs/reviews/'+file).split('id="data">')[1].split('</script>')[0])
  assert.equal(data.source,'glide_r3_guide.py')
  const [coupon,whole]=data.walkthroughs
  assert.deepEqual(coupon,['trap-tr','nut-tr','shield','back-tr','rim','front-tr'].map(k=>'coupon-'+k))
  assert.equal(whole.length,28)
  const scenes=new Map(data.scenes.map(s=>[s.name,s]))
  const check=k=>scenes.get(k).assembly
  for(const key of ['back-br','shield','mount']){
    const last=check(key).poses.length-1
    assert.ok(main.includes(file+'#view='+key+'&amp;sample='+last+'"'))
    assert.equal(check(key).poses[last].status,'passed')
  }
  for(const k of [...coupon,...whole]){
    const a=check(k)
    assert.ok(a.calculation_completed&&a.separated_start)
    assert.ok(a.poses.every(p=>p.pairs.length===a.fixed.length*a.moving.length))
    assert.equal(a.status,'passed',k)
    if(k.startsWith('back-')||k.startsWith('front-')){
      const [approach,screw]=a.moves
      assert.equal(approach.turn_deg,0)
      close(screw.turn_deg*.4/360,screw.shift_mm[2])
      close(screw.shift_mm[2],k.startsWith('back-')?-1.2:1.4)
    }
  }
  assert.deepEqual(whole.slice(0,3),['hoop','pin','keeper'])
  assert.ok(check('keeper').formed_fit.every(r=>r.status==='passed'))
  assert.match(check('keeper').forming,/Fold flat before heat staking/)
  assert.equal(check('shield').moving.length,7)
  const bad=check('coupon-trap-tr-trial')
  assert.equal(bad.status,'failed')
  assert.ok(bad.maximum_sampled_overlap.overlap_mm3>12)
  assert.equal(bad.poses.at(-1).status,'passed')
  assert.equal(scenes.get(whole.at(-1)).parts.length,29)
})
