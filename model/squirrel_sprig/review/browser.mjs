// Exercise the same controls available from the catalogue. No private services.
// Usage: node browser.mjs <base URL ending in /> <empty scratch directory>
import assert from 'node:assert/strict'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {join} from 'node:path'
import {createHash} from 'node:crypto'
import {launchBrowser,openReview,readPaste} from '../../../cad_inspection/read-sketch.mjs'
import {scenePixels} from '../../../docs/objects/orbit.mjs'
import {pose,steps} from './model.mjs'

const [base,out]=process.argv.slice(2)
if(!base?.endsWith('/')||!out)throw Error('Provide the URL and an output directory')
mkdirSync(out,{recursive:true})
const review=base+'reviews/squirrel-sprig.html'
const published=readFileSync(new URL('../../../docs/reviews/squirrel-sprig.html',import.meta.url),'utf8')
const model=JSON.parse(published.match(/id="cad">([^<]+)<\/script>/)[1])
globalThis.ImageData=class {constructor(data){this.data=data}}
const errors=[],paintedViews=[],feedback=[],mobile=[]
const catalog=process.argv.includes('--catalog')
const browser=await launchBrowser()
async function tab(width,height){
  const page=await browser.newPage({viewport:{width,height},hasTouch:true,acceptDownloads:true,
    permissions:['clipboard-read','clipboard-write']})
  page.on('pageerror',err=>errors.push(err.message))
  page.on('console',msg=>{if(msg.type()==='error'&&!msg.text().includes('404'))errors.push(msg.text().slice(-180))})
  return page
}
async function replay(page,guide){
  const tap=selector=>page.locator(selector).tap()
  await tap(guide?'#measure':'#mark')
  const box=await page.locator(guide?'#canvas':'.scene canvas').boundingBox()
  for(const [x,y] of guide?[[.29,.59],[.59,.77]]:[[.32,.62]]){
    await page.touchscreen.tap(box.x+x*box.width,box.y+y*box.height)
  }
  if(guide)assert.match(await page.textContent('#points'),/A · /)
  else {
    await page.locator('#pin').waitFor()
    await tap('#share')
    await page.getByText('View copied.',{exact:false}).waitFor()
    const paste=await page.evaluate(()=>navigator.clipboard.readText())
    const url=new URL(paste.split('\n').at(-1))
    assert.match(url.hash,/^#release&at=50&look=wide&colour=1&eye=.*&mark=/)
    const fresh=await tab(1220,880)
    await fresh.goto(url.href)
    await fresh.locator('#pin').waitFor()
    assert.equal(await fresh.inputValue('#stroke'),'500')
    await fresh.close()
    await page.bringToFront()
  }
  await tap('#sketch')
  await page.locator('#paper').waitFor()
  const paper=await page.locator('#paper').boundingBox()
  const labels=['Keep this curve.','Check the root.']
  for(const [i,label] of labels.entries()){
    if(i)await tap('dialog #new')
    await page.touchscreen.tap(paper.x+paper.width*(.37+.20*i),paper.y+paper.height*(.5+.18*i))
    await tap('dialog #explain')
    await page.locator('dialog #words').fill(label)
    await tap('dialog #edit [type=submit]')
  }
  await tap('dialog #copy')
  await page.getByText('Copied with sketch',{exact:false}).waitFor()
  const text=await page.evaluate(()=>navigator.clipboard.readText())
  const saved=await readPaste(text)
  assert.deepEqual(saved.notes.map(n=>n.text),labels)
  if(guide)assert.match(text,/CAD cutaway|Follow the slope/)
  else assert.ok(saved.frame.mark)
  const fresh=await tab(920,770)
  await openReview(fresh,saved)
  const preview=fresh.locator('#preview canvas')
  await preview.waitFor()
  assert.equal(await preview.getAttribute('aria-label'),text.split('\nView the sketch locally')[0])
  await fresh.screenshot({path:join(out,guide?'assembly-draw.png':'use-draw.png')})
  await fresh.close()
  await page.bringToFront()
  await tap('dialog #leave')
  feedback.push({page:saved.page,notes:saved.notes.length,marked:guide?/A · body|A · brush/.test(text):!!saved.frame.mark})
  console.log(guide?'Assembly':'Use','Mark, two Draw notes and a fresh reader')
}

async function painted(page,s,at,look,colour){
  // Read the visible surface bytes, not just the requested state or slider.
  const [w,h,observed]=await page.locator('.scene canvas').evaluate(async c=>{
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
    const p=c.getContext('2d').getImageData(0,0,c.width,c.height).data
    const sum=await crypto.subtle.digest('SHA-256',p)
    return [c.width,c.height,Array.from(new Uint8Array(sum),n=>n.toString(16).padStart(2,'0')).join('')]
  })
  paintedViews.push({step:s.id,at,look,colour,sha256:observed})
  const expected=scenePixels(pose(model,s,at,look,colour),w,h)
  assert.equal(observed,createHash('sha256').update(expected.data).digest('hex'),[s.id,at,look].join(' '))
}
async function save(page,button,name){
  const [file]=await Promise.all([page.waitForEvent('download'),page.click(button)])
  await file.saveAs(join(out,name))
}
async function movie(page,which){
  await page.click('#video')
  await page.click('#'+which+'Movie')
  await page.waitForFunction(()=>!document.querySelector('#oneMovie').disabled,null,{timeout:0})
  assert.equal(await page.innerText('#progress'),'The video is ready.')
  await save(page,'#save',which+'.mp4')
  await page.click('#dismiss')
}
async function assemblyVideo(page){
  await page.click('#manualVideo')
  assert.equal(await page.isChecked('#canvasOnly'),false)
  await page.click('#createVideo')
  await page.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:0})
  assert.equal(await page.isVisible('#movieError'),false)
  await save(page,'#saveVideo','assembly.mp4')
  await page.click('#closeVideo')
  console.log('Saved captioned assembly')
}
try {
  const page=await tab(1320,940)
  if(catalog){
    await page.goto(base)
    const featured=page.locator('a[href$="squirrel-sprig.html#listen"]').first()
    await featured.click()
    assert.equal(page.url(),review+'#listen')
  }else await page.goto(review+'#listen')
  await painted(page,steps[0],0,'three',false)
  await page.click('nav a[href="#compare"]')
  await page.locator('#right').selectOption('turning')
  for(const a of [1,2,0]){
    await page.click('[data-angle="'+a+'"]')
    assert.match(page.url(),new RegExp('#compare&left=final&right=turning&angle='+a))
    assert.ok(await page.locator('#imageA').evaluate(el=>el.naturalWidth===1500))
  }
  await page.click('nav a[href="#listen"]')
  await page.click('#contrast')
  for(const s of steps){
    await page.click('[data-step="'+s.id+'"]')
    const camera=s.slide?'wide':'three'
    await painted(page,s,1,camera,true)
    for(const n of [0,270,500,730]){
      await page.locator('#stroke').evaluate((e,n)=>{e.value=n;e.dispatchEvent(new Event('input'))},n)
      await painted(page,s,n/1000,camera,true)
    }
  }
  for(const look of ['side','face','front','back','root','three']){
    await page.click('[data-look="'+look+'"]')
    await painted(page,steps.at(-1),.73,look==='three'?'wide':look,true)
  }
  console.log('All 32 canvas states matched')
  await page.selectOption('#speed','1.25')
  await page.reload()
  assert.equal(await page.inputValue('#speed'),'1.25')
  await page.selectOption('#speed','1')
  await page.click('#play')
  await page.waitForFunction(()=>document.querySelector('[data-step="open"]').getAttribute('aria-pressed')==='true')
  await page.click('#play')
  assert.equal(await page.innerText('#play'),'Resume')
  await page.click('#play')
  assert.equal(await page.getAttribute('[data-step="open"]','aria-pressed'),'true')
  await page.click('nav a[href="#evidence"]')
  assert.equal(new URL(page.url()).hash,'#evidence')
  await page.goto(review+'#listen&play=use')
  const seen=await page.evaluate(()=>new Promise(resolve=>{
    const ids=new Set()
    function inspect(){
      ids.add(document.querySelector('[data-step][aria-pressed=true]').dataset.step)
      if(document.getElementById('play').textContent!=='Pause')resolve([...ids])
      else requestAnimationFrame(inspect)
    }
    inspect()
  }))
  assert.deepEqual(seen,steps.map(s=>s.id))
  await painted(page,steps.at(-1),1,'wide',false)
  await page.click('[data-step="release"]')
  await page.click('#single')
  await page.waitForFunction(()=>document.getElementById('single').textContent==='Play this step')
  await painted(page,steps[3],1,'wide',false)
  console.log('Playback',seen)
  if(!process.argv.includes('--quick')){
    await movie(page,'one')
    await movie(page,'all')
    console.log('Saved both use videos')
  }
  await page.goto(review+'#release&at=50&look=wide&colour=1')
  await replay(page,false)
  await page.click('#inspect')
  await page.locator('#poseResult').waitFor()
  assert.match(await page.innerText('#poseResult'),/12 of 19/)
  await replay(page,true)
  if(!process.argv.includes('--quick'))await assemblyVideo(page)
  await page.click('#playAll')
  await page.waitForFunction(()=>Number(document.querySelector('#timeline').value)>10.5)
  await page.screenshot({path:join(out,'last.png')})
  await page.click('#inspectStep')
  await page.locator('#playJoin').waitFor()
  await page.close()
  for(const [w,h] of [[390,844],[320,690]]){
    const phone=await tab(w,h)
    await phone.goto(review+'?portable#listen')
    for(const name of ['listen','compare','evidence']){
      await phone.tap('nav a[href="#'+name+'"]')
      await phone.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))
      assert.equal(await phone.evaluate(()=>document.body.scrollWidth),w)
      await phone.screenshot({path:join(out,name+w+'.png')})
    }
    await phone.tap('.brand')
    await phone.tap('[data-step="release"]')
    await painted(phone,steps[3],1,'wide',false)
    await phone.tap('#mark')
    const box=await phone.locator('.scene canvas').boundingBox()
    await phone.touchscreen.tap(box.x+.32*box.width,box.y+.62*box.height)
    await phone.locator('#pin').waitFor()
    await phone.tap('#share')
    await phone.getByText('Pose copied.',{exact:false}).waitFor()
    const copied=await phone.evaluate(()=>navigator.clipboard.readText())
    assert.match(copied,/\nsquirrel-sprig.html#release&at=100/)
    assert.ok(!copied.includes('127.0.0.1'))
    assert.match(copied,/&mark=/)
    await phone.tap('#share')
    assert.match(phone.url(),/&mark=/)
    assert.equal(await phone.evaluate(()=>navigator.clipboard.readText()),copied)
    await phone.tap(w===390?'#build':'#inspect')
    await phone.locator(w===390?'#tourHeading':'#poseResult').waitFor()
    assert.match(phone.url(),/^blob:/)
    await phone.screenshot({path:join(out,'fit'+w+'.png')})
    mobile.push({width:w,height:h,mode:w===390?'build':'inspect'})
    await phone.close()
  }
  assert.deepEqual(errors,[])
  console.log('No script errors. Portable assembly opened on both phones.')
  if(!process.argv.includes('--quick')){
    const videos={}
    for(const action of ['all','one','assembly']){
      const metadata=JSON.parse(execFileSync('ffprobe',['-v','error','-show_entries',
        'stream=codec_type,codec_name,duration,width,height,nb_frames','-of','json',join(out,action+'.mp4')]))
      assert.equal(metadata.streams.length,1)
      const [v]=metadata.streams
      assert.equal(v.codec_type,'video')
      assert.equal(v.codec_name,'h264')
      assert.ok(Number(v.duration)>3)
      videos[action]=v
    }
    const report={browser:browser.version(),catalog,html_sha256:createHash('sha256').update(published).digest('hex'),
      actions:seen,paintedViews,feedback,mobile,videos}
    writeFileSync(join(out,'playback.json'),JSON.stringify(report,null,2)+'\n')
  }
}finally{await browser.close()}
