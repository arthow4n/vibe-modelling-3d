// Run from the repository root. Supply a directory to keep the visual
// checks and downloaded clips. No server, publishing or network access.
import {execFileSync} from 'node:child_process'
import {mkdir,readFile,writeFile} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {join} from 'node:path'
import {launchBrowser,openReview,readPaste} from '../../cad_inspection/read-sketch.mjs'

const destination=process.argv[2]||'.execution/flex-browser'
await mkdir(destination,{recursive:true})
const bramble=process.argv[3]==='bramble'
const crouch=process.argv[3]==='flick-flex'
const name=bramble?'reviews/squirrel-bramble.html':crouch?'reviews/squirrel-flick-flex.html':'reviews/squirrel-lookout-flex.html'
const product=await readFile('docs/'+name,'utf8')
const assembly='reviews/'+product.match(/data-assembly href="([^"]+)#/)[1]
const browser=await launchBrowser()
const phone={viewport:{width:390,height:844},hasTouch:true,isMobile:true}
const errors=[]
const measured={browser:browser.version(),phone:phone.viewport,assembly,movies:{},feedback:{},pairs:[],passed:[]}
async function open(page,hash,desktop=false,paste){
  const tab=await browser.newPage({permissions:['clipboard-read','clipboard-write'],
    reducedMotion:'reduce',...(desktop?{viewport:{width:1220,height:855}}:phone)})
  tab.on('pageerror',err=>errors.push(err))
  await openReview(tab,{page,hash,paste})
  return tab
}
const settle=tab=>tab.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
async function snap(tab,file){
  await settle(tab)
  assert.ok(await tab.evaluate(()=>document.body.scrollWidth<=innerWidth))
  await tab.screenshot({path:join(destination,file+'.png')})
}
async function movie(tab,id,file,scope,shape){
  await tab.click('#'+id)
  if(await tab.isVisible('#newVideo'))await tab.click('#newVideo')
  await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
  assert.equal(await tab.isVisible('#movieError'),false,await tab.textContent('#movieError'))
  assert.equal(await tab.isChecked('#canvasOnly'),false)
  if(scope!==null)await tab.selectOption('#movieScope',scope)
  await tab.selectOption('#movieSpeed','4')
  await tab.selectOption('#movieShape',shape)
  await tab.click('#createVideo')
  await tab.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:0})
  assert.equal(await tab.isVisible('#movieError'),false,await tab.textContent('#movieError'))
  const [download]=await Promise.all([tab.waitForEvent('download'),tab.click('#saveVideo')])
  const path=join(destination,file+'.mp4')
  await download.saveAs(path)
  const data=await readFile(path)
  assert.ok(data.includes('avc1')&&data.includes('vide')&&!data.includes('soun'))
  const {streams}=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries',
    'stream=codec_type,codec_name,duration,width,height,nb_frames','-of','json',path]))
  assert.equal(streams.length,1)
  const [stream]=streams
  assert.equal(stream.codec_name,'h264')
  assert.ok(+stream.nb_frames>1)
  assert.deepEqual([stream.width,stream.height],shape==='portrait'?[720,1280]:[1280,720])
  execFileSync('ffmpeg',['-xerror','-v','error','-i',path,'-f','null','-'])
  measured.movies[file]={...stream,bytes:data.length}
  console.log(file,download.suggestedFilename(),data.length)
  await tab.click('#closeVideo')
}
async function feedback(tab,id,label){
  await tab.tap('#'+id)
  await tab.locator('#paper').waitFor()
  const paragraph='Check this edge after the brim comes off. 保留這邊。\n'
  const words=Array.from({length:140},(_,i)=>paragraph+
    Array.from({length:6},(_,j)=>(i*6+j)**2).join(' ')+' ').join('')
  const notes=[words,'Keep the round hip.']
  for(const [i,note] of notes.entries()){
    if(i)await tab.tap('dialog #new')
    await tab.touchscreen.tap(155+60*i,319+51*i)
    await tab.tap('dialog #explain')
    await tab.keyboard.insertText(note)
    await tab.tap('#edit [type=submit]')
  }
  await tab.tap('dialog #copy')
  await tab.getByText('Copied with sketch',{exact:false}).waitFor()
  const message=await tab.evaluate(()=>navigator.clipboard.readText())
  const saved=await readPaste(message)
  assert.deepEqual(saved.notes.map(n=>n.text),notes)
  assert.deepEqual(saved.notes.map(n=>n.strokes.length),[1,1])
  assert.ok(saved.hash.length<1000)
  assert.ok(saved.frame.mark||saved.frame.pin||saved.frame.marks?.length)
  if(label==='seat'){
    assert.equal(saved.frame.name,'seat')
    assert.equal(saved.frame.marks.length,1)
    assert.ok(saved.frame.clip)
    assert.match(saved.hash,/sample=15/)
  }
  await snap(tab,label+'-draw')
  const fresh=await open(saved.page,saved.hash,true,saved.paste)
  await fresh.locator('#paper').waitFor()
  await snap(fresh,label+'-restored')
  await fresh.close()
  measured.feedback[label]={notes:saved.notes.length,characters:words.length,hash:saved.hash.length}
  console.log(label,saved.page,words.length,'characters, compact hash',saved.hash.length)
}
async function use(){
  const seated=await open(name,'#refit&look=portrait&at=3&play=use&time=32.1')
  await seated.locator('#sketch').waitFor()
  await snap(seated,'seated')
  measured.entry=await seated.evaluate(()=>({model:document.body.dataset.model||'lookout-flex',
    position:document.querySelector('#position').value,at:document.querySelector('#move').value}))
  assert.equal(measured.entry.position,'Seated')
  assert.equal(+measured.entry.at,3)
  await seated.close()
  const tab=await open(name,'#flick')
  await tab.locator('#sketch').waitFor()
  await snap(tab,'home')
  await tab.tap('#play')
  await tab.waitForFunction(()=>+document.getElementById('move').value>0)
  await tab.tap('#play')
  assert.equal(await tab.innerText('#play'),'Resume')
  await tab.locator('#move').fill('0')
  await tab.tap('[data-look=back]')
  await tab.tap('#plain')
  await snap(tab,'back')
  await tab.tap('#plain')
  await tab.tap('[data-look=portrait]')
  const jump=async (hash,id)=>{await tab.tap('nav a[href="#'+hash+'"]');await tab.locator('#'+id).waitFor()}
  const ticks=label=>tab.locator('#ticks').getByText(label,{exact:true}).tap()
  await ticks('Hook')
  assert.equal(await tab.innerText('#turns'),'9° / 82° / 131°')
  assert.match(await tab.getAttribute('#followImage','src'),/1078\.jpg$/)
  await tab.tap('[data-look=side]')
  await snap(tab,'hook')
  await tab.tap('#follow a[href="#evidence"]')
  await tab.tap('#watch')
  await tab.waitForFunction(()=>+document.getElementById('frames').value>0)
  await tab.tap('[data-time="7"]')
  for(let n=0;n<17;n++){
    await tab.locator('#frames').fill(String(n))
    const [field,cad]=await tab.evaluate(async()=>{
      return Promise.all(['field','sample'].map(async id=>{
        const img=document.getElementById(id)
        await img.decode()
        return [img.currentSrc.split('/').pop(),img.naturalWidth]
      }))
    })
    assert.deepEqual(field,['field-'+(1070+n)+'.jpg',286])
    assert.deepEqual(cad,['cad-'+(1070+n)+'.webp',572])
    measured.pairs.push(1070+n)
  }
  await tab.tap('[data-time="8"]')
  await snap(tab,'pair')
  await tab.locator('#print').scrollIntoViewIfNeeded()
  await tab.locator('#print img').evaluateAll(imgs=>Promise.all(imgs.map(img=>img.decode())))
  const beds=await tab.locator('#print a[href$=".step"]').evaluateAll(links=>links.map(a=>a.href))
  const folder='squirrel_lookout_flex/'
  const body=bramble?'squirrel_bramble/body':folder+(crouch?'flick_body':'body')
  assert.deepEqual(beds,[folder+'tail',body].map(bed=>
    'https://github.com/arthow4n/vibe-modelling-3d/blob/master/model/'+bed+'.step'))
  await snap(tab,'print')
  await tab.tap('#inspectPair')
  await tab.waitForFunction(()=>location.hash==='#flick&at=8&look=side')
  for(const [i,n,label] of [[0,1,'Seated'],[1,2,'Slot aligned'],[2,2.12,'Along the flats']]){
    const diagram=tab.locator('.fit a').nth(i)
    await diagram.scrollIntoViewIfNeeded()
    await diagram.locator('img').evaluate(img=>img.decode())
    await diagram.tap()
    await tab.waitForFunction(n=>location.hash==='#remove&at='+n+'&look=root',n)
    await tab.locator('#window').waitFor()
    assert.equal(+await tab.inputValue('#move'),n)
    assert.equal(await tab.innerText('#sectionLabel'),label)
  }
  await jump('bend','joints')
  for(const [id,n] of [['lower',22],['middle',67],['tip',130]])await tab.locator('#'+id).fill(String(n))
  await snap(tab,'bend')
  assert.equal(await tab.evaluate(()=>location.hash),'#bend&bends=22%2C67%2C130')
  await jump('remove','window')
  await ticks('Align')
  await tab.tap('[data-look=root]')
  await tab.tap('#plain')
  assert.equal(await tab.innerText('#sectionLabel'),'Slot aligned')
  assert.equal(await tab.inputValue('#move'),'2')
  await tab.locator('.product').evaluate(section=>section.scrollIntoView())
  await snap(tab,'single')
  await tab.tap('#frameImage')
  await tab.locator('#frameDialog canvas').waitFor()
  const [image]=await Promise.all([tab.waitForEvent('download'),tab.tap('#downloadImage')])
  await image.saveAs(join(destination,'marked-view.png'))
  await tab.tap('#closeImage')
  await tab.locator('a[href="#off"]').first().tap()
  await tab.locator('#putBack').waitFor()
  assert.equal(await tab.innerText('#position'),'Tail off')
  await snap(tab,'off')
  await tab.tap('#putBack')
  await tab.locator('#ticks').getByText('Seat',{exact:true}).tap()
  assert.equal(await tab.inputValue('#move'),'2')
  await tab.tap('#playUse')
  await tab.locator('#usePlayer').waitFor()
  await tab.tap('#useToggle')
  await tab.waitForFunction(()=>+document.getElementById('useTime').value>0)
  await tab.tap('#useToggle')
  await tab.tap('#useNext')
  await tab.getByText('Open, rock and lift',{exact:true}).first().waitFor()
  await tab.tap('#useNext')
  await tab.getByText('Slide in and seat',{exact:true}).first().waitFor()
  assert.equal(await tab.isDisabled('#useNext'),true)
  await tab.tap('#usePrev')
  await tab.locator('#useTime').fill('7')
  await settle(tab)
  await snap(tab,'use')
  await tab.tap('#mark')
  const canvas=tab.locator('#useScreen canvas').first()
  const point=await canvas.evaluate(canvas=>{
    const {width:w,height:h}=canvas
    const ctx=canvas.getContext('2d')
    for(const a of [.74,.8,.67,.5,.4])for(const b of [.52,.62,.48,.73,.77,.81,.9]){
      const x=Math.floor(w*a),y=Math.floor(h*b)
      if(ctx.getImageData(x,y,1,1).data[3]===255)
        return {x:a*canvas.clientWidth,y:b*canvas.clientHeight}
    }
  })
  assert.ok(point)
  await canvas.tap({position:point})
  await tab.locator('#pin').waitFor()
  await tab.tap('#share')
  await tab.getByText('View copied.',{exact:false}).waitFor()
  const paste=await tab.evaluate(()=>navigator.clipboard.readText())
  const hash=new URL(paste.split('\n').at(-1)).hash
  assert.match(hash,/play=use.*time=7.*mark=/)
  const fresh=await open(name,hash,true)
  await fresh.locator('#pin').waitFor()
  assert.equal(+await fresh.inputValue('#useTime'),7)
  await fresh.click('#inspectUse')
  await fresh.locator('#motion').waitFor()
  assert.equal(+await fresh.inputValue('#move'),8)
  await fresh.locator('#pin').waitFor()
  await snap(fresh,'inspected')
  await fresh.close()
  await tab.bringToFront()
  await feedback(tab,'sketch','use')
  await tab.close()
}
async function build(){
  const inspect=await open(assembly,'#view=seat&sample=15')
  await inspect.locator('#scrub').waitFor()
  assert.equal(await inspect.evaluate(()=>scene.assembly.poses.indexOf(currentCheck())),15)
  await snap(inspect,'inspect')
  await inspect.tap('#cut')
  await inspect.selectOption('#axis','Y')
  await inspect.locator('#plane').fill('458')
  await snap(inspect,'section')
  const seat=await inspect.evaluate(()=>{
    for(const row of [.5,.55,.65,.7,.4,.35,.3,.75])for(const col of [.5,.4,.6,.35,.65]){
      const x=w*col,y=h*row
      if(surfaceAt({w,h,pan,scale,axes,center,items,hidden,clip},x,y))return {x,y}
    }
  })
  assert.ok(seat)
  await inspect.tap('#measure')
  await inspect.locator('#canvas').tap({position:seat})
  await inspect.getByText(/XYZ ≈/).first().waitFor()
  await feedback(inspect,'sketch','seat')
  await inspect.close()
  const tab=await open(assembly,'#play=all&t=6.125')
  await tab.locator('#tourFree').waitFor()
  await tab.tap('#tourFree')
  await snap(tab,'build')
  const point=await tab.evaluate(()=>{
    const {shot}=theater.freeze(w,h)
    for(const row of [.5,.55,.65,.7,.4,.35,.3,.75])for(const col of [.5,.4,.6,.35,.65]){
      const x=w*col,y=h*row
      if(tourSurface(shot,w,h,x,y))return {x,y}
    }
  })
  assert.ok(point)
  await tab.tap('#tourMark')
  await tab.locator('#canvas').tap({position:point})
  await tab.getByText(/XYZ ≈/).first().waitFor()
  await tab.tap('#tourLink')
  await tab.getByText('Link copied',{exact:false}).waitFor()
  const link=await tab.evaluate(()=>navigator.clipboard.readText())
  const restored=await open(assembly,new URL(link).hash,true)
  await restored.getByText('Clear mark',{exact:true}).first().waitFor()
  await snap(restored,'build-restored')
  await restored.close()
  await tab.bringToFront()
  await feedback(tab,'tourDraw','build')
  await tab.close()
}
async function video(){
  const tab=await open(name,'#flick',true)
  await snap(tab,'desktop')
  await movie(tab,'reviewVideo','remove','remove','landscape')
  await movie(tab,'reviewVideo','whole','','portrait')
  await tab.close()
}
async function tour(){
  const tab=await open(assembly,'#play=all',true)
  await tab.locator('#tourVideo').waitFor()
  await snap(tab,'tour')
  await movie(tab,'tourVideo','assembly',null,'landscape')
  await tab.close()
}

try{
  for(const test of [use,build,video,tour]){
    const selected=process.argv.slice(bramble||crouch?4:3)
    if(selected.length&&!selected.includes(test.name))continue
    await test()
    assert.deepEqual(errors,[])
    measured.passed.push(test.name)
    console.log('Passed',test.name)
  }
}finally{await browser.close()}
if(measured.passed.length===4)await writeFile(join(destination,'playback.json'),JSON.stringify(measured,null,2)+'\n')
