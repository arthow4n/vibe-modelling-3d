// The assembled use view and the loose-part route share the standard players.
import {readFileSync} from 'node:fs'
import {withSketch} from '../docs/portable-review.mjs'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import test from 'node:test'
import {launchBrowser,openReview,readPaste} from '../cad_inspection/read-sketch.mjs'

let skip=false
try { createRequire(import.meta.url).resolve('playwright') }
catch { skip='Playwright is not installed' }

const phone={viewport:{width:390,height:844},isMobile:true,hasTouch:true,
  permissions:['clipboard-read','clipboard-write'],reducedMotion:'reduce'}
const settle=tab=>tab.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
const product='reviews/pixel-harbour.html'

test('Harbour inspection',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,page,hash){
    const tab=await browser.newPage(phone),errors=[]
    tab.setDefaultTimeout(75000)
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page,hash})
    await tab.locator('#sketch').waitFor({state:'attached'})
    await settle(tab)
    // Follow the public assembly links and restore notes against the same page.
    await tab.route('**/reviews/*.html',route=>{
      const name=new URL(route.request().url()).pathname
      assert.match(name,/^\/reviews\/pixel-harbour(-[a-f0-9]{12})?\.html$/)
      const body=withSketch(readFileSync('docs'+name,'utf8'),file=>readFileSync(file,'utf8'))
      return route.fulfill({contentType:'text/html',body})
    })
    return tab
  }

  const painted=async tab=>{
    await settle(tab)
    return tab.evaluate(async()=>{
      const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
      const s=lastPaint(document.querySelector('canvas'))
      return s.parts.map(({name,mesh})=>{
        const coords=[0,1,2].map(j=>mesh.points.map(p=>p[j]))
        return {name,box:coords.map(c=>[Math.min(...c),Math.max(...c)]),
          first:mesh.points[0],last:mesh.points.at(-1)}
      })
    })
  }
  await t.test('complete faces, shifted supports, gauge removal and high spot',async t=>{
    const tab=await visit(t,product,'#bank')
    assert.equal(await tab.innerText('#balance'),'24.00 mm spare')
    const first=await painted(tab)
    assert.equal(first.length,6)
    assert.equal(first.at(-1).name,'65 × 100 mm bank')
    assert.deepEqual(first.at(-1).box.slice(0,2),[[-32.5,32.5],[-50,50]])
    assert.equal(first.at(-1).box[2][0],7)
    await tab.selectOption('#base','-15')
    assert.deepEqual((await painted(tab)).at(-1).box[1],[-65,35])
    await tab.selectOption('#size','40')
    await tab.selectOption('#y','-5')
    await tab.tap('#ticks button[value="180"]')
    const other=await painted(tab)
    assert.notDeepEqual(first[1],other[1])
    assert.deepEqual(first[0],other[0])
    assert.equal(other.at(-1).name,'Ø40 mm disc')
    assert.equal(await tab.innerText('#balance'),'2.00 mm spare')
    await tab.tap('#above')
    assert.equal((await painted(tab)).at(-1).box[2][0],25)
    await tab.reload()
    await tab.locator('#move').waitFor()
    assert.equal(await tab.inputValue('#y'),'-5')
    assert.equal(await tab.inputValue('#base'),'-15')
    assert.equal(await tab.inputValue('#move'),'180')
    assert.equal(await tab.getAttribute('#above','aria-pressed'),'true')
    await tab.tap('nav a[href="#rock"]')
    const one=(await painted(tab)).at(-1)
    assert.match(await tab.innerText('#position'),/USB.*0.573/)
    await tab.tap('#ticks button[value="1"]')
    const two=(await painted(tab)).at(-1)
    assert.match(await tab.innerText('#position'),/Camera.*0.573/)
    assert.notDeepEqual(one,two)
    for(const disc of [one,two])assert(Math.abs(disc.box[2][0]-6.80)<.002)
    await tab.tap('nav a[href="#seat"]')
    await tab.tap('#ticks button[value="24"]')
    assert.deepEqual(await painted(tab),first)
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),390)
  })

  await t.test('both ends, replay into inspection and mechanism studies',async t=>{
    const tab=await visit(t,product,'#lift')
    const folded=await painted(tab)
    await tab.tap('#ticks button[value="90"]')
    const open=await painted(tab)
    assert(open[1].box[2][1]>31&&open[1].box[2][1]<32)
    assert.deepEqual(folded.filter((_,i)=>i!==1),open.filter((_,i)=>i!==1))
    await tab.tap('nav a[href="#room"]')
    const probe=(await painted(tab)).at(-1)
    assert.equal(probe.name,'Ø22 mm test rod')
    assert.match(await tab.innerText('#cue'),/Clear at this position/)
    assert(Math.abs(probe.box[2][0]-7.15)<.02)
    await tab.tap('#ticks button[value="10"]')
    assert.match(await tab.innerText('#cue'),/back 41.23 mm³/)
    await tab.tap('nav a[href="#turn"]')
    assert.deepEqual(await painted(tab),open)
    await tab.tap('#ticks button[value="90"]')
    const across=await painted(tab)
    assert.notDeepEqual(open[1],across[1])
    await tab.tap('nav a[href="#close"]')
    await tab.tap('#ticks button[value="0"]')
    assert.deepEqual(await painted(tab),folded)
    await tab.tap('#playUse')
    await tab.locator('#useTime').fill('14')
    const seen=await painted(tab)
    assert.equal(seen.length,5)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),seen)
    await tab.tap('#playUse')
    await tab.locator('#useTime').waitFor()
    await tab.locator('#useTime').fill(await tab.getAttribute('#useTime','max'))
    const last=await painted(tab)
    assert.equal(last.at(-1).name,'Ø40 mm disc')
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),last)
    for(const design of ['edge','slide','floor','gate','return']){
      await tab.selectOption('#principle',design)
      const before=await tab.innerHTML('#testRig')
      await tab.locator('#phase').fill(await tab.getAttribute('#phase','max'))
      assert.notEqual(await tab.innerHTML('#testRig'),before)
      assert.equal(await tab.innerText('#stage'),'100%')
    }
    await tab.tap('a[href*="view=rim"]')
    await tab.locator('#playAll').waitFor()
    assert.equal(await tab.evaluate(()=>scene.name),'rim')
    assert.match(await tab.innerText('body'),/469.9 mm³ overlap/)
  })
  await t.test('mark the moving loop, share two notes and resume at the same step',async t=>{
    const links=await visit(t,product,'#lift')
    const href=await links.getAttribute('[data-assembly]','href')
    const [file]=href.split('#')
    const page='reviews/'+file
    const tab=await visit(t,page,'#play=all&t=2.1')
    const tap=id=>tab.locator('#'+id).tap()
    await tap('tourFree')
    const point=await tab.evaluate(()=>{
      const {shot}=theater.freeze(w,h)
      for(let y=.22;y<.85;y+=.03)for(let x=.15;x<.85;x+=.03){
        const hit=tourSurface(shot,w,h,x*w,y*h)
        if(hit?.name==='loop')return {x:x*w,y:y*h}
      }
    })
    assert.ok(point)
    await tap('tourMark')
    await tab.locator('#canvas').tap({position:point})
    assert.match(await tab.innerText('#tourHint'),/loop.*XYZ/i)
    await tap('tourDraw')
    await tab.locator('#paper').waitFor()
    for(const [x,text] of [[145,'First shoulder'],[215,'Second shoulder']]){
      if(x===215)await tap('new')
      await tab.touchscreen.tap(x,320)
      await tap('explain')
      await tab.locator('dialog #words').fill(text)
      await tab.locator('dialog #edit [type=submit]').tap()
    }
    await tab.locator('dialog #copy').tap()
    await tab.getByText('Copied with sketch',{exact:false}).waitFor()
    const saved=await readPaste(await tab.evaluate(()=>navigator.clipboard.readText()))
    assert.equal(saved.frame.name,'loop')
    assert.ok(saved.frame.free&&saved.frame.pin)
    assert.deepEqual(saved.notes.map(n=>n.text),['First shoulder','Second shoulder'])
    const reader=await visit(t,page,saved.hash)
    await reader.locator('#preview canvas').waitFor()

    await links.tap('[data-assembly]')
    await links.locator('#timeline').waitFor()
    await links.locator('#timeline').fill('2.1')
    await links.tap('#inspectStep')
    await links.locator('#playAll').waitFor()
    assert.equal(await links.evaluate(()=>scene.name),'loop')
    assert.equal(await links.innerText('#playAll'),'Resume all')
    await links.tap('#playAll')
    await links.locator('#timeline').waitFor()
    assert(await links.evaluate(()=>theater.active&&+$('timeline').value>=2.1))
    await links.locator('#timeline').press('End')
    await links.tap('#inspectStep')
    await links.locator('#playAll').waitFor()
    assert.equal(await links.evaluate(()=>scene.name),'rim')
  })
})
