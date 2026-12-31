// The assembled use view and both loose-part routes share the standard players.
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
const product='reviews/pixel-key.html'

test('Key inspection',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,page,hash){
    const tab=await browser.newPage(phone),errors=[]
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page,hash})
    await tab.locator('#sketch').waitFor({state:'attached'})
    await settle(tab)
    // Follow real cross-page links, including from the rejected entry.
    await tab.route('**/reviews/*.html',route=>{
      const name=new URL(route.request().url()).pathname
      assert.match(name,/^\/reviews\/pixel-(arc|key)(-[a-f0-9]{12})?\.html$/)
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
  await t.test('exact folded Arc link to first contact, tip and stationary support',async t=>{
    const eye='1.6032645196995892%2C-0.009467315990053259%2C1'
    const tab=await visit(t,'reviews/pixel-arc.html','#close&at=0&eye='+eye)
    await tab.tap('.intro a[href^="pixel-key"]')
    await tab.locator('#balance').waitFor()
    assert.match(await tab.innerText('.status'),/Study only · Release denied/)
    assert.match(await tab.innerText('.guide .note'),/Rejected study/)
    assert(tab.url().endsWith('#failure&at=0&eye='+eye))
    assert.equal(await tab.innerText('#balance'),'25.5 mm outside')
    const first=(await painted(tab)).at(-1)
    assert.equal(first.name,'65 × 100 mm bank')
    assert.deepEqual(first.box,[[-32.5,32.5],[-50,50],[7.5,16.5]])
    await tab.tap('#ticks button[value="100"]')
    assert.match(await tab.innerText('#cue'),/3.35 mm/)
    assert((await painted(tab)).at(-1).box[2][0]<5.1)
    await tab.tap('#other')
    await tab.locator('#size').waitFor()
    const seated=(await painted(tab)).at(-1)
    assert.deepEqual(seated.box,[[-32.5,32.5],[-50,50],[7.6,16.6]])
    assert.match(await tab.innerText('#balance'),/mm spare/)
    assert((await tab.getAttribute('#map polygon','points')).length>30)
    await tab.tap('#above')
    assert.equal((await painted(tab)).at(-1).box[2][0],25.6)
    await tab.tap('#above')
    await tab.tap('#detail')
    await tab.selectOption('#base','-15')
    await tab.selectOption('#x','5')
    await tab.selectOption('#y','-5')
    await tab.selectOption('#skew','5')
    await tab.locator('#move').fill('151')
    const shifted=await painted(tab)
    await tab.tap('#share')
    await tab.getByText('Copied', {exact:false}).first().waitFor()
    const copy=await tab.evaluate(()=>navigator.clipboard.readText())
    for(const entry of ['#bank','base=-15','x=5','y=-5','skew=5','at=151','eye='])
      assert(copy.includes(entry),copy)
    await tab.reload()
    await tab.locator('#size').waitFor()
    assert.deepEqual(await painted(tab),shifted)
    for(const size of [40,56,60,70]){
      await tab.selectOption('#size',String(size))
      assert.equal(await tab.isDisabled('#base'),size<=56)
      const selected=(await painted(tab)).at(-1)
      assert(selected.name.includes(size))
      assert.equal(selected.box[2][0],7.6)
      assert.match(await tab.innerText('#balance'),/mm spare/)
    }
    await tab.setViewportSize({width:320,height:710})
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),320)
  })

  await t.test('both sections, turning and normal use to manual inspection and back',async t=>{
    const tab=await visit(t,product,'#lift')
    assert.match(await tab.innerText('#shiftResult'),/0.680 mm.*exceeds/)
    const down=await tab.getAttribute('#underside','d')
    await tab.tap('#usbLoad')
    assert.match(await tab.innerText('#shiftResult'),/0.364 mm.*USB edge/)
    assert.notEqual(await tab.getAttribute('#underside','d'),down)
    await tab.tap('#camLoad')
    assert.equal(await tab.getAttribute('#underside','d'),down)
    const pivot=tab.locator('#hinge [data-part=ring]')
    const flat=await pivot.getAttribute('d')
    assert(flat.length>45)
    assert((await tab.getAttribute('#flange [data-part=rotor]','d')).length>40)
    const cam=tab.locator('#bar [data-part=ring]')
    const before=await cam.getAttribute('d')
    const button=tab.locator('#bar [data-part=key]')
    const flatKey=await button.getAttribute('d')
    assert(flatKey.length>15)
    await tab.tap('#ticks button[value="94"]')
    assert.notEqual(await cam.getAttribute('d'),before)
    assert.notEqual(await button.getAttribute('d'),flatKey)
    const key=(await painted(tab)).find(p=>p.name==='Guided button')
    assert(Math.abs(key.box[2][1]-(6.2-1.20*(.5-Math.sin(-64*Math.PI/180))))<1e-5)
    assert.notEqual(await pivot.getAttribute('d'),flat)
    await tab.tap('#colour')
    await tab.tap('#detail')
    await tab.reload()
    await tab.locator('#move').waitFor()
    assert.equal(await tab.inputValue('#move'),'94')
    assert.equal(await tab.getAttribute('#detail','aria-pressed'),'true')
    assert(await tab.isChecked('#colour'))
    await tab.tap('nav a[href="#carry"]')
    await tab.tap('#ticks button[value="180"]')
    assert.match(await tab.innerText('#position'),/180 mm trial/)
    assert.equal((await painted(tab)).at(-1).name,'Pocket backing')
    assert(await tab.isHidden('#sections'))
    await tab.tap('nav a[href="#turn"]')
    await tab.tap('#ticks button[value="360"]')
    assert.equal(await tab.innerText('#position'),'360° supported turn')
    await tab.tap('#playUse')
    await tab.locator('#useTime').fill('23')
    const held=await painted(tab)
    assert.equal(held.length,7)
    assert.match(await tab.innerText('#useReading'),/° supported turn/)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),held)
    await tab.tap('#playUse')
    await tab.locator('#useTime').waitFor()
    assert.equal(await tab.inputValue('#useTime'),'23')
    await tab.locator('#useTime').fill(await tab.getAttribute('#useTime','max'))
    const last=await painted(tab)
    assert.equal(last.length,8)
    assert.equal(last.at(-1).box[2][0],7.6)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),last)
    await tab.tap('nav a[href="#close"]')
    await tab.tap('#ticks button[value="0"]')
    assert.equal(await pivot.getAttribute('d'),flat)
    await tab.tap('#showFace')
    await tab.locator('#size').waitFor()
    assert.deepEqual(await painted(tab),last)
  })

  await t.test('physical scale ridge, opposing loads and reversed opening',async t=>{
    const tab=await visit(t,product,'#rock')
    assert.match(await tab.innerText('#cue'),/exceeds/)
    const bank=(await painted(tab)).at(-1)
    assert(Math.abs(bank.box[2][0]-(7.6-45*Math.sin(Math.atan(.2/29.4))))<1e-6)
    await tab.tap('#ticks button[value="0"]')
    assert.match(await tab.innerText('#position'),/0.364 mm/)
    assert(Math.abs((await painted(tab)).at(-1).box[2][0]-7.4)<1e-6)
    await tab.tap('nav a[href="#jam"]')
    assert.match(await tab.innerText('#cue'),/middle finger/)
    assert.equal(await tab.inputValue('#move'),'25')
    const reverse=await painted(tab)
    assert.equal(reverse.length,7)
    assert((await tab.getAttribute('a[href$="handling.md"]','href')).includes('pixel_key/notes/'))
    await tab.tap('nav a[href="#lift"]')
    await tab.tap('#ticks button[value="25"]')
    const straight=await painted(tab)
    const moving=straight.filter((p,i)=>JSON.stringify(p)!==JSON.stringify(reverse[i]))
    assert.equal(moving.length,3)
    await tab.reload()
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),straight)
  })

  await t.test('the two printed pivot ends can be marked and annotated at the feed step',async t=>{
    const links=await visit(t,product,'#lift')
    const href=await links.getAttribute('[data-assembly]','href')
    const [file]=href.split('#')
    const page='reviews/'+file
    const tab=await visit(t,page,'#play=all&t=16.4')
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

    await links.tap('[data-assembly]')
    await links.locator('#timeline').waitFor()
    await links.locator('#timeline').fill('16.4')
    await links.tap('#inspectStep')
    await links.locator('#playAll').waitFor()
    assert.equal(await links.evaluate(()=>scene.name),'hoop')
    assert.equal(await links.innerText('#playAll'),'Resume all')
    await links.tap('#playAll')
    await links.locator('#timeline').waitFor()
    assert(await links.evaluate(()=>theater.active&&+$('timeline').value>=16.4))
    await links.locator('#timeline').press('End')
    await links.tap('#inspectStep')
    await links.locator('#playAll').waitFor()
    assert.equal(await links.evaluate(()=>scene.name),'port')
  })
})
