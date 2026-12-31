// Exercise the actual browser encoders. Keep the two downloads in scratch.
import assert from 'node:assert/strict'
import {readFile,writeFile} from 'node:fs/promises'
import {join} from 'node:path'
import {launchBrowser,openReview} from '../../cad_inspection/read-sketch.mjs'

const source=await readFile('docs/reviews/pixel-harbour.html','utf8')
const assembly=source.match(/pixel-harbour-[a-f0-9]{12}\.html/)[0]
const browser=await launchBrowser()
const result={}
try{
  for(const [name,file,entry,control] of [
    ['use','pixel-harbour.html','#seat&at=10','reviewVideo'],
    ['assembly',assembly,'#play=all&t=2.1','tourVideo']]){
    const tab=await browser.newPage({viewport:{width:1090,height:840},reducedMotion:'reduce'})
    const errors=[]
    tab.on('pageerror',e=>errors.push(e.message))
    await openReview(tab,{page:'reviews/'+file,hash:entry})
    await tab.click('#'+control)
    await tab.locator('#createVideo:visible,#movieError:visible').waitFor()
    assert(!await tab.isVisible('#movieError'),await tab.textContent('#movieError'))
    assert.equal(await tab.isChecked('#canvasOnly'),false)
    if(name==='use'){
      assert.equal(await tab.inputValue('#movieScope'),'seat')
      await tab.selectOption('#movieScope','')
    }
    await tab.selectOption('#movieSpeed','4')
    await tab.selectOption('#movieShape','landscape')
    await tab.click('#createVideo')
    await tab.locator('#videoReady:visible,#movieError:visible').waitFor({timeout:0})
    assert(!await tab.isVisible('#movieError'),await tab.textContent('#movieError'))
    const [download]=await Promise.all([tab.waitForEvent('download'),tab.click('#saveVideo')])
    const bytes=await readFile(await download.path())
    assert.equal(bytes.toString('ascii',4,8),'ftyp')
    assert(bytes.includes('avc1')&&bytes.includes('vide')&&!bytes.includes('soun'))
    const clip=await tab.locator('#videoPreview').evaluate(async video=>{
      if(!video.readyState)await new Promise(r=>video.onloadedmetadata=r)
      const c=document.createElement('canvas').getContext('2d',{willReadFrequently:true})
      async function frame(t){
        await new Promise(resolve=>{video.onseeked=resolve;video.currentTime=t})
        c.drawImage(video,0,88,732,632,0,0,128,112)
        return c.getImageData(0,0,128,112).data
      }
      const a=await frame(.1),b=await frame(video.duration-.1)
      const changed=a.reduce((n,x,i)=>n+(Math.abs(x-b[i])>30),0)
      return {width:video.videoWidth,height:video.videoHeight,seconds:video.duration,changed}
    })
    assert.deepEqual(errors,[])
    assert(clip.width===1280&&clip.height===720&&clip.changed>400&&clip.seconds>8)
    result[name]={file,entry,bytes:bytes.length,codec:'avc1',captions:true,silent:true,...clip}
    await download.saveAs(join(process.argv[2],name+'.mp4'))
    console.log(name,result[name])
    await tab.close()
  }
}finally{await browser.close()}
await writeFile(join(process.argv[2],'movies.json'),JSON.stringify(result,null,2)+'\n')
