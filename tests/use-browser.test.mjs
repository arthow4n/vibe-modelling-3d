// Exercise the real players through the same local-only route the agent
// uses to recover a shared sketch. No live web server or Pages deploy.
import test from 'node:test'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {readFile} from 'node:fs/promises'
import {launchBrowser,openReview,readPaste} from '../cad_inspection/read-sketch.mjs'

let skip=false
try { createRequire(import.meta.url).resolve('playwright') }
catch { skip='Playwright is not installed' }

const phone={viewport:{width:390,height:844},isMobile:true,hasTouch:true}
const settle=tab=>tab.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))

test('product walkthroughs',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,name,hash,opts={}){
    const tab=await browser.newPage({reducedMotion:'reduce',permissions:['clipboard-read','clipboard-write'],...opts})
    const errors=[]
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page:'reviews/'+name+'.html',hash})
    await tab.locator('#sketch').waitFor()
    return tab
  }

  await t.test('both recorded sunglasses links preserve the opening, camera and support hand',async t=>{
    // The two comparison links in model/sunglasses_wrap/notes/comparison.md.
    for(const [kind,at,eye,reading] of [
      ['slide',45,[-.56828,.49758,1.16228],'36.2 mm open'],
      ['wrap',46,[-.26429,.26287,.6],'47° front bend']
    ]){
      const hash='#'+kind+'&view=open&at='+at+'&eye='+encodeURIComponent(eye.join(','))
      const tab=await visit(t,'sunglasses-carry',hash,phone)
      await settle(tab)
      const painted=()=>tab.evaluate(async()=>{
        const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
        const {angle,parts}=lastPaint(document.querySelector('canvas'))
        return {angle,names:parts.map(p=>p.name)}
      })
      const {angle,names}=await painted()
      assert.deepEqual(angle,eye)
      assert.ok(names.includes('Support')&&names.includes('Right hand'))
      assert.equal(await tab.inputValue('#stroke'),String(at))
      assert.equal(await tab.innerText('#amount'),reading)
      await tab.tap('#share')
      await tab.getByText('View copied.',{exact:false}).waitFor()
      const text=await tab.evaluate(()=>navigator.clipboard.readText())
      assert.equal(new URL(text.split('\n').at(-1)).hash,hash)
      await tab.tap('#arms')
      await settle(tab)
      const arms=(await painted()).names.filter(n=>/^(Left|Right) arm$/.test(n))
      assert.deepEqual(arms.sort(),['Left arm','Right arm'])
    }
  })

  await t.test('both ends of a sunglasses handoff stay on the same surface through Inspect and sharing',async t=>{
    for(const [kind,take,back] of [['wrap',-30,120],['slide',-11,118]]){
      const tab=await visit(t,'sunglasses-carry','#'+kind+'&play=use',phone)
      const pose=async()=>{
        await settle(tab)
        return tab.evaluate(async()=>{
          const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
          const {angle,parts}=lastPaint(document.querySelector('canvas'))
          return {angle:angle.map(v=>+v.toFixed(5)),parts:parts.map(({name,mesh,shift})=>[name,shift,mesh.points[0],mesh.points.at(-1)])}
        })
      }
      for(const [view,time,at,value] of [['take','14.97',take,'To the rim'],['return','27.23',back,'To the cover']]){
        await tab.locator('#useTime').fill(time)
        const guided=await pose()
        assert.equal(await tab.innerText('#useReading'),value)
        await tab.tap('#mark')
        await tab.locator('#useScreen canvas').tap()
        await tab.locator('#pin').waitFor()
        await tab.tap('#share')
        await tab.getByText('View copied.',{exact:false}).waitFor()
        const text=await tab.evaluate(()=>navigator.clipboard.readText())
        const hash=new URL(text.split('\n').at(-1)).hash
        assert.ok(hash.startsWith('#'+kind+'&view='+view+'&at='+at+'&play=use&time='+time+'&eye='))
        assert.match(hash,/&mark=/)
        await tab.reload()
        await tab.locator('#useScreen #pin').waitFor()
        assert.deepEqual(await pose(),guided)
        await tab.tap('#inspectUse')
        await tab.locator('#stroke').waitFor()
        assert.equal(await tab.inputValue('#stroke'),String(at))
        assert.equal(await tab.innerText('#amount'),value)
        assert.deepEqual(await pose(),guided)
        await tab.tap('#playUse')
        await tab.locator('#useScreen #pin').waitFor()
        assert.equal(await tab.inputValue('#useTime'),time)
        await tab.tap('#mark')
      }
    }
  })

  await t.test('a camera link shared before the reach was added still opens on its saved pose',async t=>{
    const hash='#wrap&view=take&at=0&play=use&time=14&eye=-0.26429%2C0.26287%2C0.6'
    const tab=await visit(t,'sunglasses-carry',hash)
    assert.equal(await tab.innerText('#useReading'),'Reach')
    await tab.click('#inspectUse')
    await tab.locator('#stroke').waitFor()
    assert.equal(await tab.inputValue('#stroke'),'0')
    assert.match(tab.url(),/eye=-0.26429%2C0.26287%2C0.6/)
  })

  await t.test('a tap during a queued turn uses the new camera for both inspection and the guide',async t=>{
    for(const [kind,at,eye,time] of [
      ['slide',45,'-0.56828%2C0.49758%2C1.16228',3.99],
      ['wrap',46,'-0.26429%2C0.26287%2C0.6',6.99]
    ])for(const guide of ['', '&play=use&time='+time]){
      const hash='#'+kind+'&view=open&at='+at+'&eye='+eye+guide
      const tab=await visit(t,'sunglasses-carry',hash,phone)
      const canvas=tab.locator('canvas:visible').first()
      await canvas.press('ArrowRight')
      await settle(tab)
      await tab.tap('#mark')
      await canvas.tap()
      const expected=await tab.innerText('#message')
      assert.match(expected,/Marked /)
      await tab.tap('#mark')
      await canvas.press('ArrowLeft')
      await settle(tab)
      await tab.tap('#mark')
      // Queue the identical turn just before the pick handler, in the same event.
      await canvas.evaluate(el=>el.addEventListener('pointerup',()=>{
        el.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}))
      },{capture:true,once:true}))
      await canvas.tap()
      assert.equal(await tab.innerText('#message'),expected)
    }
  })

  await t.test('a slow playback tick shows the pose on the slider immediately',async t=>{
    for(const [name,hash,run,slider] of [
      ['sunglasses-carry','#slide&view=open&at=45','run','stroke'],
      ['squirrel-lookout','#lift','play','move'],
      ['squirrel-flick','#flick','play','move'],
      ['squirrel','#swing','play','move']
    ]){
      const tab=await visit(t,name,hash,phone)
      await settle(tab)
      const result=await tab.evaluate(async({run,slider})=>{
        const play=document.getElementById(run),range=document.getElementById(slider)
        const canvas=document.querySelector('canvas'),start=range.value
        const before=canvas.toDataURL()
        // Delay just the first tick. Observe the canvas in the very same
        // frame, before a second animation callback can mask a stale pose.
        const request=window.requestAnimationFrame.bind(window)
        window.requestAnimationFrame=callback=>request(now=>callback(now+800))
        try{play.click()}finally{window.requestAnimationFrame=request}
        await new Promise(request)
        const at=range.value,during=canvas.toDataURL()
        play.click()
        range.dispatchEvent(new Event('input',{bubbles:true}))
        await new Promise(request)
        return {advanced:at!==start,changed:during!==before,matches:during===canvas.toDataURL()}
      },{run,slider})
      assert.deepEqual(result,{advanced:true,changed:true,matches:true},name)
    }
  })

  await t.test('Flick keeps the hook, free links and seated key on the painted meshes',async t=>{
    const tab=await visit(t,'squirrel-flick','#flick',phone)
    const parts=async()=>{
      await settle(tab)
      return tab.evaluate(async()=>{
        const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
        return lastPaint(document.querySelector('canvas')).parts.map(({name,mesh,shift})=>
          [name,mesh.points[0],mesh.points.at(-1),shift])
      })
    }
    const start=await parts()
    assert.deepEqual(start.map(p=>p[0]),['Body','Stem','Lower','Middle','Tip'])
    await tab.locator('#ticks').getByText('Hook').tap()
    const hook=await parts()
    assert.deepEqual(hook.slice(0,2),start.slice(0,2))
    for(let i=2;i<5;i++)assert.notDeepEqual(hook[i],start[i])
    await tab.tap('nav [href="#bend"]')
    assert.deepEqual(await parts(),start)
    for(const [id,n,index] of [['tip',131,4],['middle',82,3],['lower',9,2]]){
      const before=await parts()
      await tab.locator('#'+id).fill(String(n))
      const after=await parts()
      assert.deepEqual(after.slice(0,index),before.slice(0,index))
      for(let i=index;i<5;i++)assert.notDeepEqual(after[i],before[i])
    }
    assert.deepEqual(await parts(),hook)
    await tab.tap('nav [href="#flick"]')
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    await tab.locator('#useTime').fill('7')
    assert.deepEqual(await parts(),hook)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.deepEqual(await parts(),hook)
    await tab.tap('nav [href="#remove"]')
    for(const [at,x] of [[1,0],[1.5,12],[2,24]]){
      await tab.locator('#move').fill(String(at))
      const lifted=await parts()
      assert.deepEqual(lifted[0],start[0])
      for(let i=1;i<5;i++)assert.deepEqual(lifted[i],[...start[i].slice(0,3),[x,0,4.2]])
    }
    await tab.locator('a[href="#off"]').first().tap()
    assert.deepEqual(await parts(),start.slice(0,1))
    await tab.tap('#putBack')
    await tab.locator('#ticks').getByText('Seated').tap()
    assert.deepEqual(await parts(),start)
  })

  await t.test('a lifted squirrel tail keeps its exact slot and view on inspection',async t=>{
    const tab=await visit(t,'squirrel','#swing',phone)
    const parts=async()=>{
      await settle(tab)
      return tab.evaluate(async()=>{
        const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
        return lastPaint(document.querySelector('canvas')).parts.map(({name,mesh,shift})=>
          [name,mesh.points[0],mesh.points.at(-1),shift])
      })
    }
    const start=await parts()
    assert.deepEqual(start.map(p=>p[0]),['Body','Tail'])
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.match(await tab.getAttribute('#useAssembly','href'),/squirrel-.*#play=all/)
    assert.equal(await tab.innerText('#useToggle'),'Play')
    await tab.tap('#useChapters button[value="remove"]')
    await tab.locator('#useTime').fill('14.7')
    const lifted=await parts()
    const pose=new URLSearchParams(tab.url().split('#remove&')[1])
    assert.equal(pose.get('detail'),'1')
    const at=Number(pose.get('at'))
    assert.ok(at>1&&at<2)
    assert.deepEqual(lifted[0],start[0])
    assert.notDeepEqual(lifted[1][1],start[1][1])
    assert.ok(Math.abs(lifted[1][3][2]-7.6-2.6*(at-1))<1e-8)
    await tab.tap('#inspectUse')
    await tab.locator('#move').waitFor()
    assert.equal(await tab.inputValue('#move'),String(at))
    assert.equal(await tab.getAttribute('#detail','aria-pressed'),'true')
    assert.deepEqual(await parts(),lifted)
    await tab.tap('#reviewVideo')
    await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
    if(await tab.isVisible('#movieError'))assert.match(await tab.innerText('#movieError'),/cannot create MP4/)
    else assert.equal(await tab.inputValue('#movieScope'),'remove')
    await tab.tap('#closeVideo')
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.equal(await tab.inputValue('#useTime'),'14.7')
    assert.deepEqual(await parts(),lifted)
    await tab.tap('#useChapters button[value="refit"]')
    const free=await parts()
    assert.equal(free[1][3][2],35.6)
    await tab.locator('#useTime').fill(await tab.getAttribute('#useTime','max'))
    assert.deepEqual(await parts(),start)
  })

  await t.test('Glide R3 leaves the back together and reopens the same empty tray from its guide',async t=>{
    const tab=await visit(t,'glide-r3','#remove',phone)
    const part=k=>tab.locator('[data-key="'+k+'"]')
    const rear=await part('back_tr').getAttribute('d')
    const front=await part('front_tr').getAttribute('d')
    const nut=await part('trap_tr').getAttribute('d')
    await tab.tap('#detail')
    await tab.locator('#move').fill('13')
    assert.notEqual(await part('front_tr').getAttribute('d'),front)
    await tab.tap('#ticks button[value="400"]')
    assert.equal(await part('back_tr').getAttribute('d'),rear)
    assert.equal(await part('trap_tr').getAttribute('d'),nut)
    assert.equal(await part('front_tr').count(),0)
    assert.equal(await part('phone').count(),0)
    assert.equal(await part('rim').count(),0)
    await tab.tap('nav [href="#refit"]')
    await tab.tap('#ticks button[value="500"]')
    assert.equal(await part('front_tr').getAttribute('d'),front)
    await tab.tap('nav [href="#turn"]')
    await tab.locator('#move').fill('360')
    assert.match(await tab.innerText('#cue'),/screw heads/)
    assert.ok(!await tab.isVisible('#sections'))
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.match(await tab.getAttribute('#useAssembly','href'),/pixel-glide-r3-.*#play=all&start=hoop/)
    await tab.locator('#useTime').fill('29')
    assert.equal(await tab.innerText('#useReading'),'Back alone')
    await tab.tap('#inspectUse')
    await tab.locator('#controls').waitFor()
    assert.equal(await tab.inputValue('#move'),'0')
    assert.equal(await part('trap_tr').getAttribute('d'),nut)
    assert.equal(await part('front_tr').count(),0)
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),phone.viewport.width)
    await tab.setViewportSize({width:320,height:710})
    await settle(tab)
    assert.ok(await tab.locator('figcaption').evaluateAll(rows=>rows.every(el=>el.scrollWidth<=el.clientWidth)))
  })

  await t.test('Glide R2 compares the pin stops, shows both staking states and links to the backed trial',async t=>{
    const tab=await visit(t,'glide-r2','#walk',phone)
    const reading=id=>tab.innerText('#'+id+'Caption')
    assert.match(await reading('axis'),/Left cheek empty/)
    assert.match(await reading('post'),/0\.25 mm · Both cheeks engaged/)
    const shaft=()=>tab.getAttribute('#posts path:nth-child(3)','d')
    const right=await shaft()
    await tab.locator('#move').fill('1')
    assert.match(await reading('axis'),/Both cheeks engaged/)
    assert.equal(await shaft(),right)
    await tab.locator('#move').fill('-5')
    assert.match(await reading('axis'),/Right cheek empty/)
    assert.match(await reading('post'),/-0\.25 mm/)
    assert.notEqual(await shaft(),right)
    await tab.tap('nav [href="#fit"]')
    await tab.tap('#ticks button[value="3"]')
    assert.match(await reading('post'),/Straight posts/)
    const key=()=>tab.getAttribute('#posts path:last-child','d')
    const raw=await key()
    await tab.tap('#ticks button[value="4"]')
    assert.match(await reading('post'),/Both keeper heads/)
    assert.notEqual(await key(),raw)
    await tab.tap('nav [href="#lift"]')
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.match(await tab.getAttribute('#useAssembly','href'),/pixel-glide-r2-.*#play=all&start=trial-hoop/)
    await tab.locator('#useTime').fill('26')
    assert.equal(await tab.innerText('#useReading'),'0° · 0.00 mm slide')
    await tab.tap('#inspectUse')
    await tab.locator('#controls').waitFor()
    assert.equal(await tab.inputValue('#move'),'0')
    assert.equal(await tab.evaluate(()=>document.body.scrollWidth),phone.viewport.width)
    await tab.setViewportSize({width:320,height:710})
    await settle(tab)
    const captions=tab.locator('#examples figcaption')
    assert.equal(await captions.count(),3)
    assert.ok(await captions.evaluateAll(rows=>rows.every(el=>el.scrollWidth<=el.clientWidth)))
  })

  await t.test('the chosen Pixel case, a marked moment and numbered feedback survive the trip to chat',async t=>{
    const tab=await visit(t,'pixel-three','#compare',phone)
    const tap=id=>tab.locator('#'+id).tap()
    await tap('playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.equal(await tab.innerText('#useName'),'Pixel 11 Pro XL · Glide')
    assert.match(await tab.getAttribute('#useAssembly','href'),/pixel-glide-.*#play=all/)
    assert.equal(await tab.innerText('#useToggle'),'Play')
    await tab.locator('#useTime').fill('24.75')
    await tap('plus')
    await settle(tab)
    await tap('mark')
    await tab.locator('#useScreen canvas').tap()
    await tab.locator('#pin').waitFor()
    await tap('share')
    await tab.getByText('View copied.',{exact:false}).waitFor()
    const paste=await tab.evaluate(()=>navigator.clipboard.readText())
    assert.match(paste,/Turn for a photo/)
    const hash=new URL(paste.split('\n').at(-1)).hash
    assert.match(hash,/^#hold&v=glide&path=right.*&play=use&time=24.75&eye=.*&mark=/)
    const fresh=await visit(t,'pixel-three',hash,{reducedMotion:'no-preference'})
    await fresh.locator('#pin').waitFor()
    assert.equal(await fresh.inputValue('#useTime'),'24.75')
    assert.equal(await fresh.innerText('#useToggle'),'Play')
    await fresh.click('#inspectUse')
    await fresh.locator('#motion').waitFor()
    assert.equal(await fresh.inputValue('#path'),'right')
    assert.equal(await fresh.inputValue('#motion'),new URLSearchParams(hash.slice(6)).get('at'))
    await fresh.locator('#pin').waitFor()
    await fresh.click('#playUse')
    await fresh.locator('#usePlayer #pin').waitFor()
    assert.equal(await fresh.inputValue('#useTime'),'24.75')
    await tab.bringToFront()
    await tap('sketch')
    await tab.locator('#paper').waitFor()
    for(const [x,text] of [[145,'Keep this support.'],[215,'Check the ring.']]){
      if(x===215)await tap('new')
      await tab.touchscreen.tap(x,320)
      await tap('explain')
      await tab.locator('dialog #words').fill(text)
      await tab.locator('dialog #edit [type=submit]').tap()
    }
    await tap('copy')
    await tab.getByText('Copied with sketch',{exact:false}).waitFor()
    const text=await tab.evaluate(()=>navigator.clipboard.readText())
    const saved=await readPaste(text)
    assert.equal(saved.notes.length,2)
    assert.ok(saved.frame.mark)
    assert.match(saved.hash,/play=use&time=24.75/)
    const reader=await browser.newPage()
    t.after(()=>reader.close())
    await openReview(reader,saved)
    const preview=reader.locator('#preview canvas')
    await preview.waitFor()
    assert.equal(await preview.getAttribute('aria-label'),text.split('\nView the sketch locally')[0])
  })

  await t.test('a left-hand turn survives playback and the shared pickup stop keeps its selected step',async t=>{
    const tab=await visit(t,'pixel-three','#hold&v=glide&path=left&at=10',phone)
    async function checkScope(id,title){
      await tab.tap('#reviewVideo')
      await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
      if(await tab.isVisible('#createVideo')){
        assert.equal(await tab.inputValue('#movieScope'),id)
        assert.match(await tab.innerText('#movieScope option:checked'),title)
      }else assert.match(await tab.innerText('#movieError'),/cannot create MP4/)
      await tab.tap('#closeVideo')
    }
    await checkScope('hold',/left hand/)
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.match(tab.url(),/path=pull.*hand=left/)
    await tab.tap('#useChapters [value=hold]')
    assert.match(await tab.innerText('#useHeading'),/left hand/)
    await tab.tap('#inspectUse')
    await tab.locator('#path').waitFor()
    assert.equal(await tab.inputValue('#path'),'left')
    await tab.tap('#playUse')
    await tab.tap('#usePrev')
    await tab.tap('#inspectUse')
    await tab.locator('#path').waitFor()
    assert.equal(await tab.inputValue('#path'),'pull')
    await checkScope('brace',/Take the edges/)
  })

  await t.test('a single step replays on request and the toothpaste path returns to the same pose',async t=>{
    const tab=await visit(t,'dental-packing','#pods&do=short&play=use',phone)
    assert.equal(await tab.inputValue('#useGoal'),'paste')
    assert.equal(await tab.innerText('#useHeading'),'Unscrew the short lid')
    await tab.tap('#useNext')
    assert.equal(await tab.innerText('#useHeading'),'Take the tube')
    await tab.selectOption('#useRate','8')
    await tab.tap('#useSingle')
    await tab.waitForFunction(()=>document.querySelector('#useToggle').textContent==='Replay')
    assert.equal(await tab.innerText('#useReading'),'Lift 124 mm')
    assert.equal(await tab.innerText('#useSingle'),'Play all')
    await tab.tap('#inspectUse')
    await tab.locator('#travel').waitFor()
    assert.equal(await tab.inputValue('#travel'),'124')
    assert.match(tab.url(),/#pods&do=paste&at=124/)
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.equal(await tab.innerText('#useToggle'),'Replay')
    await tab.selectOption('#useGoal','brush')
    await tab.waitForFunction(()=>document.querySelector('#useHeading').textContent==='Unscrew the tall lid')
    assert.equal(await tab.locator('#useChapters li').count(),2)
    await tab.tap('#useBack')
    await tab.locator('#travel').waitFor()
    await tab.locator('#select-wrap').tap()
    await tab.waitForFunction(()=>document.querySelector('#caseName').textContent.includes('Front-opening'))
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.equal(await tab.locator('#useChapters li').count(),5)
    assert.match(await tab.getAttribute('#useAssembly','href'),/dental-wrap-.*#play=all/)

    const direct=await visit(t,'dental-packing','#pods&play=use&action=short',phone)
    assert.equal(await direct.inputValue('#useGoal'),'paste')
    assert.equal(await direct.innerText('#useHeading'),'Unscrew the short lid')
    assert.equal(await direct.innerText('#useSingle'),'Play all')
  })

  await t.test('without an encoder the stand can still be opened, scrubbed and inspected',async t=>{
    const tab=await visit(t,'dental-cup','#open&back=1',phone)
    await tab.evaluate(()=>Object.defineProperty(window,'VideoEncoder',{value:undefined}))
    await tab.tap('#playUse')
    await tab.tap('#useVideo')
    assert.match(await tab.innerText('#movieError'),/cannot create MP4/)
    assert.equal(await tab.isVisible('#createVideo'),false)
    await tab.tap('#closeVideo')
    await tab.selectOption('#useGoal','paste')
    await tab.locator('#useTime').fill('7.8')
    await tab.tap('#inspectUse')
    await tab.locator('#stroke').waitFor()
    assert.ok(+await tab.inputValue('#stroke')>=12)
    await tab.tap('#playUse')
    await tab.locator('#usePlayer').waitFor()
    assert.equal(await tab.inputValue('#useGoal'),'paste')
    assert.equal(await tab.inputValue('#useTime'),'7.8')
  })

  await t.test('a new self-contained guide uses its own scene for the page and MP4',async t=>{
    // Reuse Harbour's fitted meshes under an ID absent from both switches.
    const tab=await visit(t,'pixel-harbour','#close&play=use&action=close&time=2')
    const snapshot=async()=>{
      await tab.locator('#useTime').waitFor()
      await settle(tab)
      return tab.evaluate(()=>[location.hash,document.querySelector('#useName').textContent,
        document.querySelector('canvas').toDataURL()])
    }
    const original=await snapshot()
    const ui=await readFile(new URL('../docs/objects/pixel-harbour-ui.mjs',import.meta.url),'utf8')
    const script=body=>route=>route.fulfill({contentType:'text/javascript',body})
    await tab.route('**/objects/pixel-harbour-ui.mjs',script(ui
      .replace("import {harbour} from './pixel-harbour.mjs'","import {load} from './study.mjs'")
      .replace('source=harbour(data)','source=await load()')))
    await tab.route('**/objects/study.mjs',script(`
      import {standalone} from './use-video.mjs'
      import {harbour} from './pixel-harbour.mjs'
      export const load=standalone(import.meta.url,async()=>{
        const data=await (await fetch(new URL('./pixel-harbour.json',import.meta.url))).json()
        return {...harbour(data),id:'study'}
      })`))
    await tab.reload()
    assert.deepEqual(await snapshot(),original)
    await tab.click('#useVideo')
    await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
    if(await tab.isVisible('#movieError')){
      assert.match(await tab.innerText('#movieError'),/cannot create MP4/)
      t.skip('No WebCodecs H.264 encoder')
      return
    }
    assert.equal(await tab.inputValue('#movieScope'),'close')
    await tab.selectOption('#movieSpeed','4')
    const worker=tab.waitForEvent('worker')
    await tab.click('#createVideo')
    assert.match((await worker).url(),/\/objects\/study\.mjs$/)
    await tab.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:90000})
    assert.equal(await tab.isVisible('#movieError'),false,await tab.textContent('#movieError'))
    await tab.waitForFunction(()=>document.querySelector('#videoPreview').readyState>=2)
    assert.equal(await tab.locator('#videoPreview').evaluate(v=>v.duration),1)
  })

  await t.test('a selected normal action downloads as a moving silent MP4 without disturbing the live pose',async t=>{
    const tab=await visit(t,'sunglasses-carry','#slide&view=take&at=57')
    await tab.click('#reviewVideo')
    await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
    if(await tab.locator('#movieError').isVisible()){
      assert.match(await tab.innerText('#movieError'),/cannot create MP4/)
      t.skip('No WebCodecs H.264 encoder')
      return
    }
    assert.equal(await tab.isChecked('#canvasOnly'),false)
    assert.equal(await tab.inputValue('#movieScope'),'take')
    await tab.selectOption('#movieSpeed','4')
    await tab.selectOption('#movieShape','landscape')
    await tab.click('#createVideo')
    await tab.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:0})
    assert.equal(await tab.isVisible('#movieError'),false,await tab.textContent('#movieError'))
    const [download]=await Promise.all([tab.waitForEvent('download'),tab.click('#saveVideo')])
    assert.equal(download.suggestedFilename(),'sunglasses-sliding-roof-lift-out-the-glasses.mp4')
    const bytes=await readFile(await download.path())
    assert.equal(bytes.toString('ascii',4,8),'ftyp')
    assert.ok(bytes.includes('avc1')&&bytes.includes('vide')&&!bytes.includes('soun'))
    const result=await tab.locator('#videoPreview').evaluate(async video=>{
      if(!video.readyState)await new Promise(r=>video.onloadedmetadata=r)
      const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true})
      async function frame(t){
        await new Promise(resolve=>{video.onseeked=resolve;video.currentTime=t})
        // Only the product area. The captions and progress bar cannot
        // supply motion if the exported model is a still.
        c.drawImage(video,0,88,732,632,0,0,128,112)
        return c.getImageData(0,0,128,112).data
      }
      const a=await frame(.1),b=await frame(video.duration-.1)
      const changed=a.reduce((n,x,i)=>n+(Math.abs(x-b[i])>30),0)
      return [video.videoWidth,video.videoHeight,video.duration,changed]
    })
    assert.deepEqual(result.slice(0,3),[1280,720,1.75])
    assert.ok(result[3]>500)
    // Decode the same action without the guide. Text in the title strip
    // produces dark pixels even after H.264 compression.
    async function titlePixels(){
      return tab.locator('#videoPreview').evaluate(async video=>{
        if(!video.readyState)await new Promise(r=>video.onloadedmetadata=r)
        await new Promise(resolve=>{video.onseeked=resolve;video.currentTime=.1})
        const c=document.createElement('canvas').getContext('2d')
        c.drawImage(video,0,0,1280,80,0,0,300,80)
        return [...c.getImageData(0,0,300,80).data].filter(x=>x<140).length
      })
    }
    assert.ok(await titlePixels()>100)
    await tab.click('#newVideo')
    await tab.selectOption('#movieSpeed','4')
    await tab.check('#canvasOnly')
    assert.doesNotMatch(await tab.innerText('#movieDetails'),/Captions/)
    await tab.click('#createVideo')
    await tab.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:0})
    assert.equal(await tab.isVisible('#movieError'),false,await tab.textContent('#movieError'))
    assert.equal(await titlePixels(),0)
    assert.deepEqual(await tab.locator('#videoPreview').evaluate(v=>[v.videoWidth,v.videoHeight,v.duration]),
      result.slice(0,3))
    await tab.click('#closeVideo')
    assert.equal(await tab.inputValue('#stroke'),'57')
    await tab.click('#playUse')
    await tab.locator('#usePlayer').waitFor()
    await tab.click('#useVideo')
    await tab.click('#newVideo')
    await tab.locator('#createVideo').waitFor()
    assert.equal(await tab.inputValue('#movieScope'),'')
    await tab.click('#closeVideo')
    await tab.click('#useBack')
    await tab.click('#cases [href="#printed"]')
    await tab.locator('#useTools').waitFor({state:'hidden'})
  })
})
