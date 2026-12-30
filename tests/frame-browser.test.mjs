// Exercise the same archived viewers and shared controls used by Pages and
// the offline reader. Compare actual GPU inputs and decoded PNG pixels.
import test from 'node:test'
import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
import {readFile} from 'node:fs/promises'
import {launchBrowser,openReview,readPaste} from '../cad_inspection/read-sketch.mjs'

let skip=false
try { createRequire(import.meta.url).resolve('playwright') }
catch { skip='Playwright is not installed' }

const phone={viewport:{width:390,height:844},isMobile:true,hasTouch:true,deviceScaleFactor:2,
  userAgent:'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/131.0 Mobile Safari/537.36'}
const glide='reviews/pixel-glide-23c9e596ca3b.html'
const settle=tab=>tab.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
const atPoint=(preview,[x,y],{width,height})=>preview.evaluate((canvas,[u,v])=>
  Array.from(canvas.getContext('2d').getImageData(canvas.width*u,canvas.height*v,1,1).data),
  [x/width,y/height])

// Capture each real draw call, including intermediate placements that exist
// only in the walkthrough. A slider reading alone cannot verify the pose.
function rendered(){
  const parts=[],cameras=[]
  const elements=gl.drawElements
  const uniform=name=>Array.from(gl.getUniform(glProgram,u[name]))
  gl.drawElements=function(...args){
    const vao=gl.getParameter(gl.VERTEX_ARRAY_BINDING)
    parts.push([model.meshes.findIndex(m=>m.vao===vao),uniform('rotation'),uniform('shift')])
    cameras.push(['camera','center','scale','pan'].map(uniform))
    elements.apply(gl,args)
  }
  try{theater.redraw()}finally{gl.drawElements=elements}
  return {parts,cameras,size:[canvas.width,canvas.height],time:+$('timeline').value}
}

async function touchCamera(tab,selector) {
  const box=await tab.locator(selector).boundingBox()
  const x=box.x+box.width/2,y=box.y+box.height/2
  const cd=await tab.context().newCDPSession(tab)
  const touch=(type,...points)=>cd.send('Input.dispatchTouchEvent',{
    type:'touch'+type,touchPoints:points.map(([x,y],id)=>({x,y,id:id+1,radiusX:5,radiusY:5}))
  })
  await touch('Start',[x,y])
  await touch('Move',[x+34,y-19])
  await touch('End')
  await touch('Start',[x-64,y],[x+64,y])
  await touch('Move',[x-63,y+12],[x+93,y+12])
  await touch('End')
  await cd.detach()
  await settle(tab)
}

async function png(tab,sketch=false){
  const download=tab.waitForEvent('download')
  await tab.locator(sketch?'dialog #save':'#downloadImage').click()
  const file=await download
  assert.match(file.suggestedFilename(),/\.png$/)
  const bytes=await readFile(await file.path())
  assert.equal(bytes.subarray(0,8).toString('hex'),'89504e470d0a1a0a')
  await tab.locator(sketch?'dialog #png':'#copyImage').click()
  await tab.getByText('Image copied.',{exact:false}).waitFor()
  const preview=tab.locator(sketch?'#preview canvas':'#frameDialog canvas')
  const result=await preview.evaluate(async(canvas,base64)=>{
    const {width,height}=canvas
    const ctx=canvas.getContext('2d')
    const expected=ctx.getImageData(0,0,width,height).data
    const items=await navigator.clipboard.read()
    const sources=[new Blob([Uint8Array.from(atob(base64),c=>c.charCodeAt(0))],{type:'image/png'}),
      await items[0].getType('image/png')]
    for(const blob of sources){
      const bitmap=await createImageBitmap(blob)
      if(bitmap.width!==width||bitmap.height!==height)throw Error('PNG dimensions changed')
      const test=new OffscreenCanvas(width,height).getContext('2d')
      test.drawImage(bitmap,0,0)
      const actual=test.getImageData(0,0,width,height).data
      if(!actual.every((n,i)=>n===expected[i]))throw Error('PNG pixels changed')
      bitmap.close()
    }
    let ink=0,solid=0
    for(let i=0;i<expected.length;i+=4){
      if(expected[i+3]!==255)throw Error('Unexpected transparency')
      if(expected[i]>expected[i+1]+100)ink++
      if(expected[i+1]<175)solid++
    }
    return {size:[width,height],solid,ink}
  },bytes.toString('base64'))
  assert.ok(result.solid>500,'missing rendered model')
  return result
}

test('inspect a live frame and take it away',{skip},async t=>{
  const browser=await launchBrowser()
  t.after(()=>browser.close())
  async function visit(t,page,hash,opts={}){
    const tab=await browser.newPage({permissions:['clipboard-read','clipboard-write'],...opts})
    const errors=[]
    tab.on('pageerror',err=>errors.push(err.message))
    t.after(async()=>{await tab.close();assert.deepEqual(errors,[])})
    await openReview(tab,{page,hash})
    await tab.locator('#sketch').waitFor({state:'attached'})
    await settle(tab)
    return tab
  }

  await t.test('Android orbit, two-finger pan and zoom, a surface pin, sketch and exact replay',async t=>{
    const tab=await visit(t,glide,'#play=all&start=trial-hoop&t=6.125413',phone)
    const tap=id=>tab.locator('#'+id).tap()
    const raw=await tab.evaluate(rendered)
    assert.ok(raw.parts.length>1)
    const original=await tab.evaluate(()=>{
      const {time,shot,scene}=theater.freeze(w,h)
      return {time,at:shot.at,kind:shot.kind,sampled:scene.assembly.poses.some(p=>p.at===shot.at)}
    })
    assert.equal(original.time,6.125413)
    assert.equal(original.kind,'move')
    assert.equal(original.sampled,false)
    await tap('tourFree')
    assert.ok(await tab.locator('#tourFree').evaluate(button=>{
      const style=getComputedStyle(button)
      return button.innerText==='Guide view'&&style.color!==style.backgroundColor
    }))
    assert.deepEqual(await tab.evaluate(rendered),raw)
    await touchCamera(tab,'#canvas')
    const turned=await tab.evaluate(rendered)
    assert.deepEqual(turned.parts,raw.parts)
    assert.equal(turned.time,raw.time)
    for(const i of [0,2,3])assert.notDeepEqual(turned.cameras[0][i],raw.cameras[0][i])
    // Pick a real front surface in the transformed view.
    const point=await tab.evaluate(()=>{
      const {shot}=theater.freeze(w,h)
      for(const row of [.5,.55,.65,.7,.4,.35,.3,.75])for(const col of [.5,.4,.6,.35,.65]){
        const x=w*col,y=h*row
        const hit=tourSurface(shot,w,h,x,y)
        if(hit)return {x,y,w,h,part:hit.name}
      }
    })
    assert.ok(point)
    await tap('tourMark')
    await tab.locator('#canvas').tap({position:{x:point.x,y:point.y}})
    assert.match(await tab.innerText('#tourHint'),/XYZ ≈/)
    await tap('tourLink')
    await tab.getByText('Link copied',{exact:false}).waitFor()
    const link=await tab.evaluate(()=>navigator.clipboard.readText())
    assert.match(link,/#play=all&start=trial-hoop&t=6\.125413&free=.*&pin=/)
    const replay=await visit(t,glide,new URL(link).hash,phone)
    assert.deepEqual(await replay.evaluate(rendered),turned)
    assert.equal(await replay.innerText('#tourMark'),'Clear mark')
    assert.equal(await replay.getAttribute('#runTour','aria-label'),'Play')
    await tab.bringToFront()
    await tap('tourImage')
    const image=await png(tab)
    assert.deepEqual(image.size,turned.size)
    const matched=await tab.evaluate(()=>{
      const {width,height}=canvas
      const source=new Uint8Array(width*height*4)
      theater.redraw()
      gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,source)
      const notes=pen.getImageData(0,0,width,height).data
      const target=document.querySelector('#frameDialog canvas').getContext('2d')
        .getImageData(0,0,width,height).data
      let count=0
      for(let y=0;y<height;y++)for(let x=0;x<width;x++){
        // WebGL starts at the lower left. Ignore antialiasing and the pin.
        const i=(y*width+x)*4,j=((height-1-y)*width+x)*4
        if(source[j+3]!==255||notes[i+3])continue
        if(source[j]!==target[i]||source[j+1]!==target[i+1]||source[j+2]!==target[i+2])
          throw Error('A rendered model pixel changed in the PNG')
        count++
      }
      return count
    })
    assert.ok(matched>10000)
    assert.deepEqual(await atPoint(tab.locator('#frameDialog canvas'),[point.x,point.y],
      {width:point.w,height:point.h}),[179,60,19,255],'the visible surface pin is in the image')
    await tap('closeImage')
    assert.deepEqual(await tab.evaluate(rendered),turned)
    await tap('tourDraw')
    const paper=tab.locator('#paper')
    await paper.waitFor()
    const box=await paper.boundingBox()
    const k=Math.min((box.width-14)/point.w,(box.height-14)/point.h)
    await paper.tap({position:{x:box.width/2+(point.x-point.w/2)*k,y:box.height/2+(point.y-point.h/2)*k}})
    await tab.locator('dialog #copy').tap()
    await tab.getByText('Copied with sketch',{exact:false}).waitFor()
    const text=await tab.evaluate(()=>navigator.clipboard.readText())
    const saved=await readPaste(text)
    assert.equal(saved.frame.time,original.time)
    assert.equal(saved.frame.name,'trial-hoop')
    assert.ok(saved.frame.free&&saved.frame.pin)
    assert.ok(text.includes('over '+point.part+' ≈'))
    assert.ok(text.endsWith(link+'&sketch='+saved.hash.split('&sketch=')[1]))
    await tap('image')
    const marked=await png(tab,true)
    assert.ok(marked.ink>0)
    assert.deepEqual(await atPoint(tab.locator('#preview canvas'),saved.notes[0].strokes[0].points[0],
      saved.frame),[203,37,68,255],'the red ink sits over the pin on the original frame')
    await tap('withNotes')
    await tab.locator('#preview canvas').waitFor()
    assert.equal(await tab.getAttribute('#withNotes','aria-pressed'),'true')
    await tap('cancel')
    await tap('leave')
    assert.deepEqual(await tab.evaluate(rendered),turned)
    const other=await visit(t,saved.page,saved.hash,{viewport:{width:1140,height:660}})
    await other.locator('#preview canvas').waitFor()
    assert.equal(await other.getAttribute('#preview canvas','aria-label'),text.split('\nView the sketch locally')[0])
    await other.click('#back')
    await other.click('#leave')
    const snapshot=tab=>tab.evaluate(([width,height])=>theater.freeze(width,height).shot,[point.w,point.h])
    assert.deepEqual(await snapshot(other),await snapshot(tab))
    await tab.bringToFront()
    await tap('tourFree')
    assert.deepEqual(await tab.evaluate(rendered),raw)
    await tap('runTour')
    await tab.waitForFunction(t=>+$('timeline').value>t,raw.time)
    await tap('tourFree')
    const again=await tab.evaluate(rendered)
    assert.ok(again.time>raw.time)
    assert.equal(await tab.getAttribute('#runTour','aria-label'),'Play')
    await tap('resume')
    await paper.waitFor()
    await tap('leave')
    assert.deepEqual(await tab.evaluate(rendered),turned)
    await tap('inspectStep')
    assert.equal(await tab.inputValue('#buildChoice'),'trial-hoop')
    const stage=await tab.locator('#canvas').boundingBox()
    const draft=await tab.locator('#resume').boundingBox()
    assert.ok(draft&&draft.y+draft.height<=stage.y+stage.height-92,
      'the draft button leaves the manual orientation compass visible')
    await tap('playAll')
    await tab.waitForFunction(t=>theater.playing&&+$('timeline').value>t,raw.time)
  })

  await t.test('desktop drag during autoplay keeps the rendered instant and resumes the guide',async t=>{
    const tab=await visit(t,'reviews/squirrel-f158b69e4f67.html','#play=all')
    await tab.waitForFunction(()=>theater.playing)
    const box=await tab.locator('#canvas').boundingBox()
    await tab.mouse.move(box.width/2,box.y+box.height/2)
    await tab.mouse.down()
    const instant=await tab.evaluate(rendered)
    await tab.mouse.move(box.width/2+45,box.y+box.height/2+42)
    await tab.mouse.up()
    await tab.keyboard.down('Shift')
    await tab.mouse.down()
    await tab.mouse.move(box.width/2+30,box.y+box.height/2+62)
    await tab.mouse.up()
    await tab.keyboard.up('Shift')
    await tab.mouse.wheel(0,-95)
    await settle(tab)
    const changed=await tab.evaluate(rendered)
    assert.equal(changed.time,instant.time)
    assert.deepEqual(changed.parts,instant.parts)
    assert.notDeepEqual(changed.cameras,instant.cameras)
    await tab.click('#runTour')
    await tab.waitForFunction(t=>theater.playing&&+$('timeline').value>t,instant.time)
    assert.equal(await tab.isVisible('#tourTools'),false)
    await tab.click('#tourImage')
    assert.ok(await tab.evaluate(()=>theater.playing))
    await png(tab)
    await tab.click('#closeImage')
    await tab.click('#runTour')
    assert.equal(await tab.getAttribute('#runTour','aria-label'),'Play')
  })

  await t.test('the archived connector can pause on a time and download without ClipboardItem',async t=>{
    const tab=await visit(t,'reviews/connector-439eedb43b73.html','#play=all&t=8.321')
    await tab.evaluate(()=>Object.defineProperty(window,'ClipboardItem',{value:undefined}))
    await tab.click('#tourFree')
    const before=await tab.evaluate(rendered)
    assert.equal(before.time,8.321)
    await tab.click('#tourImage')
    await tab.getByText('Image copy unavailable.',{exact:false}).waitFor()
    assert.ok(await tab.isDisabled('#copyImage'))
    const download=tab.waitForEvent('download')
    await tab.click('#downloadImage')
    assert.equal(await (await download).failure(),null)
    await tab.click('#closeImage')
    assert.deepEqual(await tab.evaluate(rendered),before)
  })

  await t.test('clipboard denial keeps the frame URL selectable and its PNG downloadable',async t=>{
    const tab=await visit(t,glide,'#play=all&t=6.125413',{permissions:[]})
    await tab.click('#tourFree')
    const before=await tab.evaluate(rendered)
    await tab.click('#tourLink')
    await tab.locator('#tourURL').waitFor()
    assert.match(await tab.inputValue('#tourURL'),/#play=all&start=hoop&t=6\.125413&free=/)
    assert.ok(await tab.locator('#tourURL').evaluate(el=>el.selectionEnd-el.selectionStart===el.value.length))
    await tab.click('#tourImage')
    await tab.click('#copyImage')
    await tab.getByText('Image copy unavailable.',{exact:false}).waitFor()
    const download=tab.waitForEvent('download')
    await tab.click('#downloadImage')
    assert.equal(await (await download).failure(),null)
    await tab.click('#closeImage')
    assert.deepEqual(await tab.evaluate(rendered),before)
  })

  await t.test('recorded stills stay playable and downloadable without WebGL',async t=>{
    const tab=await browser.newPage({...phone,reducedMotion:'reduce'})
    t.after(()=>tab.close())
    await tab.addInitScript(()=>{
      const context=HTMLCanvasElement.prototype.getContext
      HTMLCanvasElement.prototype.getContext=function(...args){
        return args[0]==='webgl2'?null:context.apply(this,args)
      }
    })
    await openReview(tab,{page:glide,hash:'#play=all'})
    await tab.locator('#tourImage').waitFor()
    assert.ok(!await tab.isVisible('#tourFree'))
    assert.ok(!await tab.isVisible('#tourDraw'))
    await tab.tap('#tourStage')
    await tab.waitForFunction(()=>theater.playing&&+$('timeline').value>0)
    await tab.tap('#tourStage')
    const size=await tab.locator('#drawing').evaluate(async image=>{
      await image.decode()
      return [image.naturalWidth,image.naturalHeight]
    })
    await tab.tap('#tourImage')
    assert.deepEqual(await tab.locator('#frameDialog canvas').evaluate(c=>[c.width,c.height]),size)
    const download=tab.waitForEvent('download')
    await tab.tap('#downloadImage')
    assert.equal(await (await download).failure(),null)
  })

  await t.test('the older dental controls keep the pan through inspection, sharing and replay',async t=>{
    const page='reviews/dental-cup.html'
    const tab=await visit(t,page,'#open&goal=brush&play=use&time=3.12',phone)
    const camera=tab=>tab.locator('.stage canvas').evaluate(async c=>{
      const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
      return lastPaint(c).angle
    })
    await touchCamera(tab,'#useScreen canvas')
    const angle=await camera(tab)
    assert.equal(angle.length,5)
    await tab.tap('#inspectUse')
    await tab.locator('body:not(.in-use) .stage canvas').waitFor()
    await settle(tab)
    assert.deepEqual(await camera(tab),angle)
    await tab.tap('#share')
    await tab.getByText('View copied.',{exact:false}).waitFor()
    const text=await tab.evaluate(()=>navigator.clipboard.readText())
    const url=new URL(text.split('\n').at(-1))
    assert.match(url.hash,/&pan=/)
    const direct=await visit(t,page,url.hash,phone)
    assert.deepEqual(await camera(direct),angle)
    await tab.bringToFront()
    await tab.tap('#playUse')
    await tab.locator('#useTime').waitFor()
    await settle(tab)
    assert.deepEqual(await camera(tab),angle)
  })

  await t.test('an ordinary product guide shares the panned camera and captures actual canvas pixels',async t=>{
    const page='reviews/sunglasses-carry.html'
    const tab=await visit(t,page,'#slide&view=open&play=use&time=7.8',phone)
    const screen='#useScreen canvas'
    const painted=tab=>tab.locator(screen).evaluate(async canvas=>{
      const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
      return {angle:lastPaint(canvas).angle,width:canvas.width,height:canvas.height,
        pixels:canvas.toDataURL(),time:document.getElementById('useTime').value}
    })
    await touchCamera(tab,screen)
    const pose=await painted(tab)
    assert.equal(pose.angle.length,5)
    await tab.tap('#frameImage')
    assert.deepEqual((await png(tab)).size,[pose.width,pose.height])
    await tab.tap('#closeImage')
    assert.deepEqual(await painted(tab),pose)
    await tab.tap('#share')
    await tab.getByText('View copied.',{exact:false}).waitFor()
    const text=await tab.evaluate(()=>navigator.clipboard.readText())
    const url=new URL(text.split('\n').at(-1))
    assert.match(url.hash,/&pan=/)
    const restored=await visit(t,page,url.hash,phone)
    assert.deepEqual(await painted(restored),pose)
    await restored.tap('#inspectUse')
    await restored.locator('.product canvas').waitFor()
    await restored.tap('#playUse')
    await settle(restored)
    assert.deepEqual(await painted(restored),pose)
    await restored.tap('#useToggle')
    await restored.waitForFunction(t=>+document.getElementById('useTime').value>t,+pose.time)
    await restored.tap('#useToggle')
    await settle(restored)
    assert.equal((await painted(restored)).angle.length,3,'play returns to the guide camera')
  })
})
