// The assembled use view and both loose-part routes share the standard players.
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
const product='reviews/pixel-arc.html'

test('Arc on a phone',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,page,hash){
    const tab=await browser.newPage(phone),errors=[]
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page,hash})
    await tab.locator('#sketch').waitFor({state:'attached'})
    await settle(tab)
    return tab
  }
  await t.test('both sections, disc interference, turn, guide inspection and replay',async t=>{
    const tab=await visit(t,product,'#lift')
    const pivot=tab.locator('#hinge [data-part=ring]')
    const flat=await pivot.getAttribute('d')
    await tab.tap('#ticks button[value="105"]')
    assert.notEqual(await pivot.getAttribute('d'),flat)
    await tab.tap('#colour')
    await tab.tap('#detail')
    await tab.reload()
    await tab.locator('#move').waitFor()
    assert.equal(await tab.inputValue('#move'),'105')
    assert.equal(await tab.getAttribute('#detail','aria-pressed'),'true')
    assert.ok(await tab.isChecked('#colour'))
    await tab.tap('nav a[href="#mount"]')
    await tab.tap('#ticks button[value="5"]')
    assert.ok(!await tab.isVisible('#sections'))
    assert.match(await tab.innerText('#cue'),/0\.05 mm/)
    await tab.tap('#ticks button[value="6"]')
    assert.match(await tab.innerText('#cue'),/red disc/)
    await tab.tap('nav a[href="#turn"]')
    await tab.tap('#ticks button[value="360"]')
    assert.equal(await tab.innerText('#position'),'360° phone turn')
    assert.ok(await tab.isVisible('#flange'))
    await tab.tap('#playUse')
    await tab.locator('#useTime').fill('12')
    const painted=async()=>{
      await settle(tab)
      return tab.evaluate(async()=>{
        const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
        const s=lastPaint(document.querySelector('canvas'))
        return s.parts.map(({name,mesh})=>[name,mesh.points[0],mesh.points.at(-1)])
      })
    }
    const held=await painted()
    assert.equal(held.length,6)
    assert.match(await tab.innerText('#useReading'),/° phone turn/)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(),held)
    await tab.tap('#playUse')
    await tab.locator('#useTime').waitFor()
    assert.equal(await tab.inputValue('#useTime'),'12')
    assert.deepEqual(await painted(),held)
    await tab.locator('#useTime').fill(await tab.getAttribute('#useTime','max'))
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.equal(await pivot.getAttribute('d'),flat)
    await tab.setViewportSize({width:320,height:710})
    await settle(tab)
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),320)
    await tab.locator('#seat summary').tap()
    await tab.locator('#seat img').evaluate(img=>img.decode())
    assert.equal(await tab.locator('#seat img').evaluate(img=>img.naturalWidth),780)
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),320)
  })

  await t.test('the two printed pivot ends can be marked and annotated at the feed step',async t=>{
    const links=await visit(t,product,'#lift')
    const href=await links.getAttribute('[data-assembly]','href')
    const [file]=href.split('#')
    const page='reviews/'+file
    const tab=await visit(t,page,'#play=all&t=11.2')
    const tap=id=>tab.locator('#'+id).tap()
    await tap('tourFree')
    const point=await tab.evaluate(()=>{
      const {shot}=theater.freeze(w,h)
      for(let y=.22;y<.85;y+=.03)for(let x=.15;x<.85;x+=.03){
        const hit=tourSurface(shot,w,h,x*w,y*h)
        if(hit?.name==='ring')return {x:x*w,y:y*h}
      }
    })
    assert.ok(point)
    await tap('tourMark')
    await tab.locator('#canvas').tap({position:point})
    assert.match(await tab.innerText('#tourHint'),/ring.*XYZ/i)
    await tap('tourDraw')
    await tab.locator('#paper').waitFor()
    for(const [x,text] of [[145,'First pivot'],[215,'Second pivot']]){
      if(x===215)await tap('new')
      await tab.touchscreen.tap(x,320)
      await tap('explain')
      await tab.locator('dialog #words').fill(text)
      await tab.locator('dialog #edit [type=submit]').tap()
    }
    await tab.locator('dialog #copy').tap()
    await tab.getByText('Copied with sketch',{exact:false}).waitFor()
    const saved=await readPaste(await tab.evaluate(()=>navigator.clipboard.readText()))
    assert.equal(saved.frame.name,'hoop')
    assert.ok(saved.frame.free&&saved.frame.pin)
    assert.deepEqual(saved.notes.map(n=>n.text),['First pivot','Second pivot'])
    const reader=await visit(t,page,saved.hash)
    await reader.locator('#preview canvas').waitFor()
    const trial=await visit(t,page,'#play=all&start=trial-wheel&t=11.2')
    await trial.tap('#inspectStep')
    await trial.locator('#playAll').waitFor()
    assert.equal(await trial.evaluate(()=>scene.name),'trial-hoop')
    assert.equal(await trial.innerText('#playAll'),'Resume all')
    await trial.tap('#playAll')
    await trial.locator('#timeline').waitFor()
    assert.ok(await trial.evaluate(()=>theater.active&&+$('timeline').value>=11.2))
  })
})
