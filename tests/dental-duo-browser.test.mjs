// Exercise the published controls, including transitions to the rigid assembly.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import test from 'node:test'
import {launchBrowser,openReview,readPaste} from '../cad_inspection/read-sketch.mjs'
import {withSketch} from '../docs/portable-review.mjs'

let skip=false
try { createRequire(import.meta.url).resolve('playwright') }
catch { skip='Playwright is not installed' }
const page='reviews/dental-duo.html'
const phone={viewport:{width:390,height:844},isMobile:true,hasTouch:true,
  permissions:['clipboard-read','clipboard-write'],reducedMotion:'reduce'}
const settle=tab=>tab.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))

async function pose(tab){
  await settle(tab)
  return tab.evaluate(async()=>{
    const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
    const {parts}=lastPaint(document.querySelector('canvas'))
    return parts.map(({name,mesh,shift})=>{
      const low=[Infinity,Infinity,Infinity],high=low.map(()=>-Infinity)
      for(const p of mesh.points)for(let i=0;i<3;i++){
        const a=p[i]+(shift?.[i]??0)
        low[i]=Math.min(low[i],a)
        high[i]=Math.max(high[i],a)
      }
      return {name,low,high,size:high.map((x,i)=>+(x-low[i]).toFixed(2))}
    })
  })
}

test('Two travel cases',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,file,hash){
    const tab=await browser.newPage(phone),errors=[]
    tab.setDefaultTimeout(75000)
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page:file,hash})
    await tab.locator('#sketch').waitFor({state:'attached'})
    await tab.route('**/reviews/*.html',route=>{
      const name=new URL(route.request().url()).pathname
      assert.match(name,/^\/reviews\/dental-(duo|(?:cove|rail)-[a-f0-9]{12})\.html$/)
      const body=withSketch(readFileSync('docs'+name,'utf8'),file=>readFileSync(file,'utf8'))
      return route.fulfill({contentType:'text/html',body})
    })
    return tab
  }

  await t.test('compare with the same camera and swap the two tube boxes',async t=>{
    const tab=await visit(t,page,'#compare')
    const packed=await pose(tab)
    const kit=prefix=>packed.filter(p=>p.name.startsWith(prefix+' '))
    for(const prefix of ['Cove','Rail']){
      const [handle,head]=['handle','head'].map(id=>kit(prefix).find(p=>p.name===prefix+' '+id))
      assert.equal(head.high[0]-handle.low[0],255)
    }
    await tab.tap('button[data-look=side]')
    await tab.tap('#colour')
    assert.match(tab.url(),/look=side&plain=1/)
    await tab.tap('button[data-look=end]')
    await tab.selectOption('#kit','short')
    const first=await pose(tab)
    for(const prefix of ['Cove','Rail']){
      assert.deepEqual(first.find(p=>p.name===prefix+' short').size,[160,55,40])
      // Public vertices are quantised to hundredths and approximate a circle.
      const shaft=first.find(p=>p.name===prefix+' shaft').size
      assert.equal(shaft[0],165)
      assert(shaft.slice(1).every(span=>Math.abs(span-30)<.011))
      assert(first.find(p=>p.name===prefix+' spacer'))
    }
    await tab.selectOption('#kit','large')
    const larger=await pose(tab)
    assert(!larger.some(p=>p.name.endsWith(' spacer')))
    assert.deepEqual(larger.filter(p=>p.name.endsWith(' large')).map(p=>p.size),[[200,60,44],[200,60,44]])
    assert.match(tab.url(),/at=68&look=top&plain=1&gauge=large/)
    await tab.reload()
    await tab.locator('#kit').waitFor()
    assert.deepEqual(await pose(tab),larger)
    await tab.tap('nav a[href*="#rail"]')
    await tab.locator('body[data-case=rail]').waitFor()
    assert.equal(await tab.inputValue('#kit'),'large')
    await tab.tap('#stops button[value="0"]')
    assert.equal(await tab.inputValue('#kit'),'')
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),390)
  })

  for(const [which,part] of [['cove','left'],['rail','slide']]){
    await t.test(which+' opens, empties and closes, with a matching inspection pose',async t=>{
      const tab=await visit(t,page,'#compare')
      await tab.tap('#choose a[href^="#'+which+'"]')
      await tab.locator('#useTime').waitFor()
      assert.match(await tab.getAttribute('#useAssembly','href'),new RegExp('dental-'+which+'-.+html#play=all'))
      const start=await pose(tab)
      await tab.locator('#useTime').fill('7.8')
      const opening=await pose(tab)
      const lid=opening.find(p=>p.name==='lid')
      if(which==='rail')assert.equal(lid.low[0],-162)
      else assert(lid.high[2]>60)
      await tab.tap('#inspectUse')
      await tab.locator('#move').waitFor()
      assert.equal(await tab.inputValue('#move'),'24')
      assert.deepEqual(await pose(tab),opening)
      await tab.tap('#playUse')
      await tab.locator('#useTime').waitFor()
      assert.equal(await tab.inputValue('#useTime'),'7.8')
      await tab.locator('#useTime').press('End')
      assert.deepEqual(await pose(tab),start)
      await tab.tap('#inspectUse')
      await tab.locator('#move').waitFor()
      await tab.tap('#stops button[value="132"]')
      const empty=await pose(tab)
      // All four items must land on the same counter, with room between
      // the brush, paste and tray. Bound the total space shown in the record.
      const [handle,paste,tray,parkedLid]=['handle','paste','tray','lid'].map(id=>empty.find(p=>p.name===id))
      for(const item of [handle,paste,tray,parkedLid])assert(Math.abs(item.low[2])<.02)
      assert(handle.high[1]<paste.low[1]&&paste.high[1]<tray.low[1])
      const depth=Math.max(...empty.map(p=>p.high[1]))-Math.min(...empty.map(p=>p.low[1]))
      assert.equal(Math.ceil(depth),which==='cove'?341:348)
      await tab.tap('#useTools a[href*="view='+part+'"]')
      await tab.locator('#playAll').waitFor()
      assert.equal(await tab.evaluate(()=>scene.name),part)
    })

    await t.test(which+' assembly mark and two numbered notes survive copying',async t=>{
      const tab=await visit(t,page,'#'+which)
      const file='reviews/'+(await tab.getAttribute('[data-assembly]:visible','href')).split('#')[0]
      await tab.tap('[data-assembly]:visible')
      await tab.locator('#timeline').waitFor()
      await tab.locator('#timeline').fill('2.1')
      await tab.tap('#tourFree')
      const point=await tab.evaluate(()=>{
        const {shot}=theater.freeze(w,h)
        for(let y=.22;y<.85;y+=.03)for(let x=.15;x<.85;x+=.03){
          const hit=tourSurface(shot,w,h,x*w,y*h)
          if(hit)return {x:x*w,y:y*h}
        }
      })
      assert.ok(point)
      await tab.tap('#tourMark')
      await tab.locator('#canvas').tap({position:point})
      assert.match(await tab.innerText('#tourHint'),/XYZ/i)
      await tab.tap('#tourDraw')
      await tab.locator('#paper').waitFor()
      for(const [x,text] of [[145,'First edge'],[215,'Second edge']]){
        if(x===215)await tab.tap('#new')
        await tab.touchscreen.tap(x,320)
        await tab.tap('#explain')
        await tab.locator('dialog #words').fill(text)
        await tab.locator('dialog #edit [type=submit]').tap()
      }
      await tab.tap('dialog #copy')
      await tab.getByText('Copied with sketch',{exact:false}).waitFor()
      const saved=await readPaste(await tab.evaluate(()=>navigator.clipboard.readText()))
      assert.equal(saved.page,file)
      assert.ok(saved.frame.free&&saved.frame.pin)
      assert.deepEqual(saved.notes.map(n=>n.text),['First edge','Second edge'])
      const reader=await visit(t,file,saved.hash)
      await reader.locator('#preview canvas').waitFor()
    })
  }
})
