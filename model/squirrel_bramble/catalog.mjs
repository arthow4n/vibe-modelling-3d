// Exercise the actual Pages tree, including the links injected at build time.
// node model/squirrel_bramble/catalog.mjs path/to/built/docs .execution/entry
import assert from 'node:assert/strict'
import {mkdir} from 'node:fs/promises'
import {join,resolve,sep} from 'node:path'
import {launchBrowser} from '../../cad_inspection/read-sketch.mjs'

const root=resolve(process.argv[2]||'docs'),out=process.argv[3]||'.execution/entry'
const host='https://workshop.invalid/vibe-modelling-3d/'
await mkdir(out,{recursive:true})
const browser=await launchBrowser()
try{
  for(const width of [390,1220]){
    const page=await browser.newPage({viewport:{width,height:844},reducedMotion:'reduce'})
    const errors=[]
    page.on('pageerror',err=>errors.push(err.message))
    await page.route('**/*',async route=>{
      const url=route.request().url()
      if(!url.startsWith(host))return route.abort()
      const path=resolve(root,url.slice(host.length).split(/[?#]/)[0]||'index.html')
      assert.ok(path.startsWith(root+sep))
      try{
        await route.fulfill({path,...(path.endsWith('.mjs')?{contentType:'text/javascript'}:{})})
      }catch(err){
        errors.push(err.message)
        await route.abort()
      }
    })
    async function snap(name,selector){
      const section=page.locator(selector)
      await section.scrollIntoViewIfNeeded()
      await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name+' overflow')
      await section.screenshot({path:join(out,name+'-'+width+'.png')})
    }
    await page.goto(host)
    const row=page.locator('#squirrel_bramble')
    assert.match(await row.innerText(),/DENY/)
    const hero=page.locator('#review-squirrel-bramble a.hero')
    await hero.click()
    await page.locator('#controls:visible').waitFor()
    assert.ok(page.url().endsWith('squirrel-bramble.html#flick'))
    assert.match(await page.locator('.intro').innerText(),/Do not print/)
    await page.locator('nav [href="#bend"]').click()
    await page.locator('#tip').fill('96')
    assert.match(page.url(),/bends=0%2C0%2C96/)
    await page.locator('.intro [href="#compare"]').click()
    await page.locator('#direction').selectOption('profile')
    await page.locator('#reference').selectOption('lookout')
    await page.locator('#compare img').evaluateAll(imgs=>Promise.all(imgs.map(img=>img.decode())))
    for(const [id,value] of [['before','100'],['after','0'],['split','50']]){
      await page.locator('#'+id).click()
      assert.equal(await page.inputValue('#reveal'),value)
    }
    assert.equal(await page.getAttribute('#old','src'),'../images/bramble/lookout-profile.webp')
    assert.equal(await page.getAttribute('#new','src'),'../images/bramble/bramble-profile.webp')
    await snap('compare','#compare')
    await page.locator('#compare a[href*="look=face"]').click()
    await page.locator('[data-look="face"][aria-pressed=true]').waitFor()
    assert.ok(await page.isChecked('#plain'))
    await snap('face','.scene')
    await page.locator('header a[href="#print"]').click()
    assert.match(await page.locator('#print').innerText(),/DENY/)
    await page.locator('header a[href*="squirrel_bramble"]').click()
    await row.locator('a[href$="#compare"]').click()
    await page.locator('#controls:visible').waitFor()
    assert.ok(page.url().endsWith('#compare'))
    assert.ok(await page.locator('#compare').evaluate(e=>e.getBoundingClientRect().top<innerHeight))
    await page.locator('[href*="sample=15"]').first().click()
    await page.locator('#scrub:visible').waitFor()
    assert.equal(await page.evaluate(()=>scene.assembly.poses.indexOf(currentCheck())),15)
    await page.locator('#reviewReturn').click()
    await page.locator('[data-assembly]').click()
    await page.locator('#tourFree:visible').waitFor()
    await page.locator('.tourLinks a[href*="play=use"]').click()
    await page.locator('#useTime:visible').waitFor()
    assert.ok(page.url().includes('squirrel-bramble.html#'))
    assert.deepEqual(errors,[])
    console.log(width,'catalog → Bramble → bend, compare, face, decision → record → comparison → seat → assembly → use')
    await page.close()
  }
}finally{await browser.close()}
