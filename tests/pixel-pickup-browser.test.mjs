import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import test from 'node:test'
import {launchBrowser,openReview,readPaste} from '../cad_inspection/read-sketch.mjs'
import {fixture} from '../docs/objects/pixel-pickup.mjs'
import {sequence} from '../docs/objects/use-sequence.mjs'

let skip=false
try { createRequire(import.meta.url).resolve('playwright') }
catch { skip='Needs Playwright and Chromium' }
const page='reviews/pixel-pickup.html'
const phone={viewport:{width:390,height:844},isMobile:true,hasTouch:true,
  permissions:['clipboard-read','clipboard-write'],reducedMotion:'reduce'}
const settle=tab=>tab.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
const model=fixture(JSON.parse(readFileSync('docs/objects/pixel-pickup.json')))
const plan=sequence(model.guide)

// Use the actual depth-tested draw list. A changed label or a moved slider
// without a new paint is not a successful inspection.
function summary({parts}){
  return parts.map(({key,mesh:{points}})=>{
    const coords=[0,1,2].map(i=>points.map(p=>p[i]))
    return [key,...coords.flatMap(row=>[Math.min(...row),Math.max(...row),row[0],row.at(-1)]).map(v=>+v.toFixed(5))]
  })
}
async function painted(tab){
  await settle(tab)
  return summary(await tab.evaluate(async()=>{
    const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
    return lastPaint(document.querySelector('canvas'))
  }))
}

test('Pickup study at mobile width',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,hash,opts=phone){
    const tab=await browser.newPage(opts),errors=[]
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page,hash})
    await tab.locator('#sketch').waitFor({state:'attached'})
    await settle(tab)
    return tab
  }

  await t.test('every experiment, contact event and numerical warning',async t=>{
    const tab=await visit(t,'#flat')
    assert.match(await tab.innerText('#cue'),/closes/)
    assert.match(await tab.textContent('#labels'),/Closing push/)
    await tab.tap('#annotate')
    assert.equal(await tab.textContent('#labels'),'')
    await tab.tap('#annotate')
    for(const [name,item] of Object.entries(model.data.trials)){
      await tab.selectOption('#trial',name)
      await tab.waitForFunction(page=>location.hash.split('&')[0]==='#'+page,name)
      const ticks=tab.locator('#ticks button')
      const count=await ticks.count()
      for(let i=0;i<count;i++){
        const button=ticks.nth(i),at=+await button.getAttribute('value')
        await button.tap()
        assert.deepEqual(await painted(tab),summary(model.pose({page:name,at})))
        assert.equal(await tab.inputValue('#move'),String(at))
        assert.ok(item.frames[at])
      }
      if(name==='diagonal')assert.match(await tab.innerText('#cue'),/Inconclusive/)
      assert.equal(await tab.evaluate(()=>document.body.scrollWidth),390)
    }
    await tab.selectOption('#trial','slip')
    await tab.locator('#ticks button').filter({hasText:'Lost'}).tap()
    assert.match(await tab.innerText('#position'),/1.799/)
    assert.match(await tab.textContent('#labels'),/Lost · 0.00 N/)
    assert.match(await tab.textContent('#diagram'),/ClearLost/)
    assert.match(await tab.getAttribute('#diagram','aria-label'),/1.5852.*1.799/)
    assert.match(await tab.innerText('#numbers'),/0.00 N/)
    assert.equal(await tab.locator('#diagram rect').count(),model.data.trials.slip.result.interruptions.length)
    await tab.getByRole('button',{name:'Force back',exact:true}).tap()
    assert.ok((await painted(tab)).some(row=>row[0]==='contact'))
    assert.match(await tab.innerText('#position'),/1.7992/)
    await tab.getByRole('button',{name:'1.85 s',exact:true}).tap()
    assert.match(await tab.innerText('#numbers'),/6.83 N/)
    await tab.getByRole('button',{name:'Last loss',exact:true}).tap()
    assert.match(await tab.innerText('#position'),/1.9180/)
    assert.ok(!(await painted(tab)).some(row=>row[0]==='contact'))
    await tab.getByRole('button',{name:'Lost',exact:true}).tap()
    await tab.tap('#diagram')
    assert.doesNotMatch(await tab.innerText('#position'),/1.799/)
    await tab.selectOption('#trial','diagonal')
    await tab.getByRole('button',{name:'Lost',exact:true}).tap()
    assert.match(await tab.innerText('#chartReading'),/overlap by 0.034 mm/)
    await tab.getByRole('button',{name:'Gap',exact:true}).tap()
    assert.match(await tab.innerText('#chartReading'),/gap 4.238 mm/)
    await tab.getByRole('button',{name:'Downforce',exact:true}).tap()
    assert.match(await tab.innerText('#numbers'),/-3.07 N/)
    assert.match(await tab.textContent('#labels'),/Hoop -3.07 N/)
  })

  await t.test('angle, diagonal, displaced rectangles, skew and opposite loads',async t=>{
    const tab=await visit(t,'#map')
    await tab.selectOption('#tilt','15')
    await tab.selectOption('#diagonal','-15')
    await tab.selectOption('#route','outside')
    await tab.locator('#move').fill('135')
    const last=await painted(tab)
    assert.deepEqual(last,summary(model.pose({page:'map',at:135,tilt:15,diagonal:-15,route:'outside'})))
    await tab.reload()
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),last)
    await tab.tap('nav a[href="#bank"]')
    await tab.selectOption('#base','-15')
    await tab.selectOption('#x','5')
    await tab.selectOption('#y','-5')
    await tab.selectOption('#skew','5')
    await tab.tap('#above')
    await tab.locator('#move').fill('117')
    assert.deepEqual(await painted(tab),summary(model.pose({page:'bank',at:117,size:1,base:-15,x:5,y:-5,skew:5,above:1})))
    await tab.selectOption('#size','3')
    assert.ok(await tab.isDisabled('#skew'))
    assert.equal(await tab.inputValue('#skew'),'0')
    await tab.selectOption('#x','0')
    await tab.tap('#above')
    assert.match(await tab.innerText('#numbers'),/5.50 mm/)
    for(const {page,expected} of [{page:'full',expected:'0.690'},{page:'disc',expected:'0.573'},{page:'shift',expected:'0.955'}]){
      await tab.selectOption('#trial',page)
      for(const at of [0,1]){
        await tab.tap('#ticks button[value="'+at+'"]')
        assert.deepEqual(await painted(tab),summary(model.pose({page,at})))
        if(at===+(page==='full')){
          assert.ok((await tab.innerText('#numbers')).includes(expected))
          assert.ok((await tab.textContent('#labels')).includes(expected))
        }
      }
    }
    await tab.tap('a[href="#bench"]')
    assert.match(await tab.textContent('#answer'),/15.90 mm rise/)
    assert.match(await tab.textContent('#principle'),/arm vanishes/)
    await tab.selectOption('#tailYaw','0')
    await tab.selectOption('#plunge','3')
    assert.match(await tab.textContent('#answer'),/23.15 mm rise/)
    await tab.selectOption('#tailYaw','3')
    assert.match(await tab.textContent('#principle'),/no opening leverage/)
    await tab.selectOption('#tailYaw','1')
    await tab.selectOption('#plunge','4')
    assert.match(await tab.textContent('#principle'),/22.9[0-9] N per gram/)
    for(const family of ['rocker','strap','toggle']){
      await tab.selectOption('#mechanisms',family)
      const first=await tab.textContent('#answer')
      await tab.selectOption('#parameter','4')
      assert.notEqual(await tab.textContent('#answer'),first)
      if(family==='rocker'){
        await tab.selectOption('#gap','1')
        assert.match(await tab.textContent('#answer'),/5.2%/)
      }
    }
    await tab.setViewportSize({width:320,height:760})
    await settle(tab)
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),320)
  })

  await t.test('guide and manual inspection match on every chapter',async t=>{
    const tab=await visit(t,'#flat')
    await tab.tap('#playUse')
    await tab.locator('#useTime').waitFor()
    let start=0
    for(const [,length] of plan.steps.flatMap(step=>step.cues)){
      const seconds=+(start+.90*length).toFixed(2)
      start+=length
      await tab.locator('#useTime').fill(String(seconds))
      const shot=plan.sample(seconds)
      assert.equal(await tab.innerText('#useHeading'),shot.step.title)
      assert.deepEqual(await painted(tab),summary(model.pose(shot.state)))
    }
    const last=await painted(tab)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await painted(tab),last)
    assert.equal(await tab.inputValue('#trial'),'shift')
    assert.equal(await tab.getAttribute('#detail','aria-pressed'),'true')
  })

  await t.test('numbered notes and a marked pose survive the chat round trip',async t=>{
    const tab=await visit(t,'#flat&at=67&play=use&action=flat&time=4.2')
    const tap=id=>tab.locator('#'+id).tap()
    await tap('mark')
    await tab.locator('#useScreen canvas').tap()
    await tab.locator('#pin').waitFor()
    await tap('share')
    await tab.getByText('View copied.',{exact:false}).waitFor()
    const paste=await tab.evaluate(()=>navigator.clipboard.readText())
    const hash=new URL(paste.split('\n').at(-1)).hash
    assert.match(hash,/^#flat.*play=use.*time=4.2.*mark=/)
    const fresh=await visit(t,hash)
    await fresh.locator('#pin').waitFor()
    const before=await painted(fresh)
    await fresh.tap('#inspectUse')
    await fresh.locator('#move').waitFor()
    assert.deepEqual(await painted(fresh),before)
    await fresh.locator('#pin').waitFor()
    await tab.bringToFront()
    await tap('sketch')
    await tab.locator('#paper').waitFor()
    const repeated=await tab.evaluate(()=>{
      const ids=Array.from(document.querySelectorAll('[id]'),element=>element.id)
      return ids.filter((id,i)=>ids.indexOf(id)!==i)
    })
    assert.deepEqual(repeated,[])
    for(const [x,text] of [[145,'First contact'],[215,'Hinge direction']]){
      if(x===215)await tap('new')
      await tab.touchscreen.tap(x,320)
      await tap('explain')
      await tab.locator('dialog #words').fill(text)
      await tab.locator('dialog #edit [type=submit]').tap()
    }
    await tap('copy')
    await tab.getByText('Copied with sketch',{exact:false}).waitFor()
    const saved=await readPaste(await tab.evaluate(()=>navigator.clipboard.readText()))
    assert.equal(saved.page,page)
    assert.deepEqual(saved.notes.map(n=>n.text),['First contact','Hinge direction'])
    assert.ok(saved.frame.mark)
    const reader=await browser.newPage()
    t.after(()=>reader.close())
    await openReview(reader,saved)
    await reader.locator('#preview canvas').waitFor()
  })

  await t.test('local blank sheet keeps observation separate from controlled setup',async t=>{
    const tab=await visit(t,'#test')
    const [file]=await Promise.all([tab.waitForEvent('download'),tab.tap('#sheet')])
    assert.equal(file.suggestedFilename(),'pixel-pickup-blank.csv')
    const [head,...rows]=readFileSync(await file.path(),'utf8').trimEnd().split(/\r?\n/).map(line=>line.split(','))
    assert.equal(rows.length,18)
    for(const row of rows){
      assert.equal(row.length,head.length)
      assert.ok(row.slice(4).every(cell=>cell===''))
    }
    assert.ok(rows.slice(0,6).every(row=>row[0]==='natural'&&row[3]===''))
    assert.deepEqual(new Set(rows.slice(6).map(row=>row[2]+row[3])),
      new Set(['left','right','straight'].flatMap(s=>[0,90,180,270].map(yaw=>s+yaw))))
  })

  await t.test('captioned MP4 of the loss of contact',async t=>{
    const tab=await visit(t,'#slip')
    await tab.tap('#reviewVideo')
    await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
    if(await tab.locator('#movieError').isVisible()){
      assert.match(await tab.innerText('#movieError'),/cannot create MP4/)
      t.skip('No WebCodecs H.264 encoder')
      return
    }
    assert.equal(await tab.inputValue('#movieScope'),'slip')
    assert.equal(await tab.isChecked('#canvasOnly'),false)
    await tab.selectOption('#movieSpeed','2')
    await tab.selectOption('#movieShape','landscape')
    await tab.tap('#createVideo')
    await tab.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:0})
    assert.equal(await tab.isVisible('#movieError'),false,await tab.textContent('#movieError'))
    const [download]=await Promise.all([tab.waitForEvent('download'),tab.tap('#saveVideo')])
    assert.equal(readFileSync(await download.path()).toString('ascii',4,8),'ftyp')
    const [width,height,duration]=await tab.locator('#videoPreview').evaluate(async v=>{
      if(!v.readyState)await new Promise(r=>v.onloadedmetadata=r)
      return [v.videoWidth,v.videoHeight,v.duration]
    })
    assert.deepEqual([width,height],[1280,720])
    assert.ok(Math.abs(duration-sequence(model.guide,'slip').duration/2)<.05)
  })
})
