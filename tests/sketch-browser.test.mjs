// Optional browser tests use the same local-only route as the chat reader.
// Run with Node 22+, Playwright and either bundled or system Chromium.
import test from 'node:test'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {launchBrowser,openReview,readPaste} from '../cad_inspection/read-sketch.mjs'

let skip=false
try { createRequire(import.meta.url).resolve('playwright') }
catch { skip='Playwright is not installed' }

test('a finger sketch can travel through the clipboard into a clean context',{skip}, async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  const phone=await browser.newContext({
    viewport:{width:432,height:884},isMobile:true,hasTouch:true,deviceScaleFactor:2.75,
    permissions:['clipboard-read','clipboard-write']
  })
  async function visit(page,hash='') {
    const tab=await phone.newPage()
    await openReview(tab,{page,hash})
    const cd=await phone.newCDPSession(tab)
    const touch=(type,...points)=>cd.send('Input.dispatchTouchEvent',{
      type:'touch'+type,touchPoints:points.map(([x,y,id=1])=>({x,y,id,radiusX:6,radiusY:6}))
    })
    async function stroke(a,b) {
      await touch('Start',a)
      await touch('Move',b)
      await touch('End')
    }
    const tap=id=>tab.locator('dialog #'+id).tap()
    async function write(text) {
      await tap('explain')
      await tab.locator('dialog #words').fill(text)
      await tab.locator('dialog #edit [type=submit]').tap()
    }
    async function copy() {
      await tap('copy')
      await tab.getByText('Copied with sketch',{exact:false}).waitFor()
      return tab.evaluate(()=>navigator.clipboard.readText())
    }
    return {tab,touch,tap,stroke,write,copy}
  }

  await t.test('pinch rolls back tentative ink, cancellation, erasing, undo, redo and reload',async()=>{
    const {tab,touch,stroke,tap,copy,write}=await visit('sketch.html')
    await tab.locator('#paper').waitFor()
    await touch('Start',[95,310])
    await touch('Move',[112,320])
    await touch('Start',[112,320],[252,320,2])
    await touch('Move',[70,334],[288,333,2])
    await touch('End')
    await tab.locator('#fit').waitFor()
    assert.ok(await tab.locator('#copy').isDisabled())
    await tap('fit')
    await touch('Start',[60,230])
    await touch('Move',[82,240])
    await touch('Cancel')
    assert.ok(await tab.locator('#copy').isDisabled())
    await stroke([80,350],[320,350])
    await tap('erase')
    await stroke([180,240],[180,400])
    assert.ok(await tab.locator('#copy').isDisabled())
    await tap('undo')
    await tap('redo')
    await tap('undo')
    await write('Fixed jaw <b>left</b>')
    await tap('new')
    await tap('arrow')
    await stroke([230,160],[220,285])
    await write('Push down here')
    const original=await copy()
    const {notes}=await readPaste(original)
    assert.equal(notes.length,2)
    assert.deepEqual(notes.map(n=>n.strokes[0].tool),['pen','arrow'])
    await tab.reload()
    await tab.locator('#paper').waitFor()
    assert.equal(await copy(),original)
    await tap('explain')
    await tap('remove')
    await tap('undo')
    assert.equal(await copy(),original)
    await tab.close()
  })

  await t.test('ring, original marker, text paste, PNG paste and an independent desktop replay',async()=>{
    const {tab,tap,write,stroke,copy}=await visit('reviews/pixel-grip.html','#remove&detail=1&plain=1')
    await tab.locator('#sketch').waitFor()
    const scene=await tab.locator('.scene').boundingBox()
    await tab.touchscreen.tap(scene.x+.61*scene.width,scene.y+.295*scene.height)
    await tab.getByText('Marked loop',{exact:false}).waitFor()
    await tab.locator('#sketch').tap()
    await tab.locator('#paper').waitFor()
    await tab.touchscreen.tap(263,330)
    await write('Keep the loop.')
    await tap('new')
    await tap('arrow')
    await stroke([215,493],[292,469])
    await write('Sweep right, then stop.')
    const copied=await copy()
    assert.match(copied,/Marked loop/)
    assert.match(copied,/Dot .*over loop/)
    assert.match(copied,/Tail .*release dial/)
    const chat=await phone.newPage()
    await chat.setContent('<textarea></textarea><div contenteditable></div>')
    await chat.locator('textarea').focus()
    await chat.keyboard.press('Control+V')
    const text=await chat.locator('textarea').inputValue()
    assert.equal(text,copied)
    await tab.bringToFront()
    await tap('image')
    await tap('png')
    await tab.getByText('Image copied.',{exact:false}).waitFor()
    await chat.bringToFront()
    await chat.locator('div').focus()
    await chat.keyboard.press('Control+V')
    const img=chat.locator('div img')
    await img.waitFor()
    assert.ok((await img.evaluate(el=>el.naturalWidth))>=1080)
    await chat.close()
    const fresh=await browser.newPage({viewport:{width:1100,height:768}})
    await openReview(fresh,await readPaste(text))
    await fresh.locator('#preview canvas').waitFor()
    assert.equal(await fresh.locator('#preview canvas').getAttribute('aria-label'),text.split('\nView the sketch locally')[0])
    await fresh.close()
    await tab.close()
  })

  await t.test('the portable cutaway keeps the precise lift and measurement across viewports',async()=>{
    const {tab,tap,copy}=await visit('reviews/dental-lock.html','#view=seated&at=0.5')
    await tab.locator('#sketch').waitFor()
    await tab.locator('#measure').tap()
    await tab.touchscreen.tap(185,185)
    await tab.touchscreen.tap(245,195)
    const original=await tab.locator('#points').textContent()
    assert.match(original,/B · /)
    await tab.locator('#sketch').tap()
    await tab.locator('#paper').waitFor()
    await tab.touchscreen.tap(215,360)
    const text=await copy()
    assert.match(text,/Trial lift · 0\.5 mm/)
    assert.match(text,/CAD cutaway/)
    assert.match(text,/AB ≈ .* mm/)
    await tap('leave')
    assert.equal(await tab.locator('#points').textContent(),original)
    const fresh=await browser.newPage()
    await openReview(fresh,await readPaste(text))
    await fresh.locator('#preview canvas').waitFor()
    assert.equal(await fresh.locator('#preview canvas').getAttribute('aria-label'),text.split('\nView the sketch locally')[0])
    await fresh.close()
    await tab.close()
  })
})
