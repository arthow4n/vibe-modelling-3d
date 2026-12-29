// The links on the product page must lead to the actual case and trial,
// including any deliberate collision comparisons left out of playback.
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const read=file=>readFileSync(new URL('../docs/reviews/'+file,import.meta.url),'utf8')
const product=read('pixel-three.html')
for(const name of ['bow','glide','span']){
  test(name+' walkthroughs use the released parts and identify the physical assumptions',()=>{
    const link=product.match(new RegExp('data-case="'+name+'" href="([^"]+)"'))[1]
    const trial=product.match(new RegExp('id="'+name+'Trial" href="([^"]+)"'))[1].replaceAll('&amp;','&')
    const [file]=link.split('#')
    const page=read(file)
    const data=JSON.parse(page.split('id="data">')[1].split('</script>')[0])
    assert.equal(data.source,name+'_guide.py')
    const [full,rigid]=data.walkthroughs
    assert.equal(link,file+'#play=all')
    assert.equal(trial,file+'#play=all&start='+rigid[0])
    const scenes=new Map(data.scenes.map(s=>[s.name,s]))
    const check=id=>scenes.get(id).assembly
    const grip=name==='span'?['hub','inner_l','inner','outer_l','outer','roller','axle']:['hub','ring','axle']
    if(name==='glide')grip.push('rest')
    for(const route of [full,rigid]){
      const expected=[...grip,'shield',...(route===full?['shell','guard']:['frame','dummy'])]
      assert.deepEqual(scenes.get(route.at(-1)).parts.map(p=>p.name).sort(),expected.sort())
      assert.equal(route.length,expected.length-1)
      for(const key of route){
        const a=check(key)
        assert.deepEqual(a.steps,route)
        assert.equal(a.trial_of,null)
        assert.ok(a.calculation_completed && a.separated_start)
        assert.ok(a.poses.length>2 && a.poses.every(p=>p.pairs.length===a.fixed.length*a.moving.length))
        const obstructed=key==='trim'||key==='mount'&&name!=='span'
        assert.equal(a.status,obstructed?'failed':'passed',key)
        if(obstructed)assert.ok(a.fit_note && a.poses.some(p=>p.hits.length))
      }
    }
    assert.equal(check('trim-trial').trial_of,'trim')
    assert.ok(check('trim').maximum_sampled_overlap.overlap_mm3<check('trim-trial').maximum_sampled_overlap.overlap_mm3)
    assert.equal(check('trim').poses.at(-1).status,'passed')
    assert.ok(check('pin').minimum_sampled_gap.gap_mm>=.18)
    if(name==='glide'){
      const stock=check('trial-mount-trial')
      assert.equal(stock.trial_of,'trial-mount')
      assert.equal(stock.status,'failed')
      assert.equal(stock.poses.at(-1).status,'passed')
      assert.ok(stock.poses.some(p=>p.hits.length===2))
      assert.ok(check('mount-trial').maximum_sampled_overlap.overlap_mm3<check('mount').maximum_sampled_overlap.overlap_mm3)
    }
    if(name==='span'){
      assert.equal(check('pin').formed_fit.length,6)
      assert.ok(check('pin').formed_fit.every(r=>r.status==='passed'))
      const axle=key=>scenes.get(key).parts.find(p=>p.name==='axle').mesh
      assert.notEqual(axle('pin'),axle('mount'))
      assert.equal(check('pin').formed_mesh,axle('mount'))
    }
  })
}
