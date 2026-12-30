// Run from the repository root. Supply a directory to keep the visual
// checks and downloaded clips. No server, publishing or network access.
import {mkdir,readFile} from 'node:fs/promises'
import assert from 'node:assert/strict'
import {join} from 'node:path'
import {launchBrowser,openReview,readPaste} from '../../cad_inspection/read-sketch.mjs'

const destination=process.argv[2]||'.execution/lookout-browser'
await mkdir(destination,{recursive:true})
const name='reviews/squirrel-lookout.html'
const product=await readFile('docs/'+name,'utf8')
const assembly='reviews/'+product.match(/data-assembly href="([^"]+)#/)[1]
const browser=await launchBrowser()
const phone={viewport:{width:390,height:844},hasTouch:true,isMobile:true}
const errors=[]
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
  assert.ok(saved.frame.mark||saved.frame.pin)
  await snap(tab,label+'-draw')
  const fresh=await open(saved.page,saved.hash,true,saved.paste)
  await fresh.locator('#paper').waitFor()
  await snap(fresh,label+'-restored')
  await fresh.close()
  console.log(label,saved.page,words.length,'characters, compact hash',saved.hash.length)
}
async function use(){
  const tab=await open(name,'#lift')
  await tab.locator('#sketch').waitFor()
  await snap(tab,'home')
  await tab.locator('#ticks').getByText('Release').tap()
  await tab.tap('[data-look=root]')
  await tab.tap('#plain')
  assert.equal(await tab.innerText('#sectionLabel'),'Flats aligned')
  assert.equal(await tab.inputValue('#move'),'12')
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
  await tab.locator('#ticks').getByText('Seated').tap()
  assert.equal(await tab.inputValue('#move'),'1')
  await tab.tap('#playUse')
  await tab.locator('#usePlayer').waitFor()
  await tab.locator('#useTime').fill('10')
  await settle(tab)
  await snap(tab,'use')
  await tab.tap('#mark')
  const canvas=tab.locator('#useScreen canvas').first()
  const box=await canvas.boundingBox()
  await canvas.tap({position:{x:box.width*.72,y:box.height*.65}})
  await tab.locator('#pin').waitFor()
  await tab.tap('#share')
  await tab.getByText('View copied.',{exact:false}).waitFor()
  const paste=await tab.evaluate(()=>navigator.clipboard.readText())
  const hash=new URL(paste.split('\n').at(-1)).hash
  assert.match(hash,/play=use.*time=10.*mark=/)
  const fresh=await open(name,hash,true)
  await fresh.locator('#pin').waitFor()
  assert.equal(+await fresh.inputValue('#useTime'),10)
  await fresh.click('#inspectUse')
  await fresh.locator('#motion').waitFor()
  assert.equal(+await fresh.inputValue('#move'),1)
  await fresh.locator('#pin').waitFor()
  await snap(fresh,'inspected')
  await fresh.close()
  await tab.bringToFront()
  await feedback(tab,'sketch','use')
  await tab.close()
}
async function build(){
  const inspect=await open(assembly,'#view=seat&sample=10')
  await inspect.locator('#scrub').waitFor()
  assert.equal(await inspect.evaluate(()=>scene.assembly.poses.indexOf(currentCheck())),10)
  await snap(inspect,'inspect')
  await inspect.tap('#cut')
  await inspect.selectOption('#axis','Y')
  await inspect.locator('#plane').fill('458')
  await snap(inspect,'section')
  await inspect.close()
  const tab=await open(assembly,'#play=all&start=practice&t=6.125')
  await tab.locator('#tourFree').waitFor()
  await tab.tap('#tourFree')
  await snap(tab,'practice')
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
  await snap(restored,'practice-restored')
  await restored.close()
  await tab.bringToFront()
  await feedback(tab,'tourDraw','build')
  await tab.close()
}
async function video(){
  const tab=await open(name,'#lift',true)
  await movie(tab,'reviewVideo','lift','lift','landscape')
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
    if(process.argv.length>3&&!process.argv.slice(3).includes(test.name))continue
    await test()
    assert.deepEqual(errors,[])
    console.log('Passed',test.name)
  }
}finally{await browser.close()}
