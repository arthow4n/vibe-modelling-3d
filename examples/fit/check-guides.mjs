// Confirm that the display layer on old reviews only replays poses that
// already exist. This is a geometry comparison, never a new grip study.
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import {launchBrowser,openReview} from '../../cad_inspection/read-sketch.mjs'
import {playback} from '../../docs/portable-review.mjs'
import {packet} from './controls.mjs'

// Two independent loads. First operate the published guide. Then open each
// advertised pose via the old page with no guide installed. A fixed camera
// forces a fresh canvas paint instead of a named still on the old page.
async function walk(expected){
  const canvas=document.querySelector('canvas')
  const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
  const next=()=>new Promise(resolve=>requestAnimationFrame(resolve))
  async function surface(){
    await next()
    const painted=lastPaint(canvas)
    if(!canvas.checkVisibility()||!painted||!document.getElementById('poster').hidden)
      throw Error('Missing live canvas at '+location.hash)
    const bytes=window.reviewPacket(painted.parts)
    const hash=await crypto.subtle.digest('SHA-256',bytes)
    return Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')
  }
  const seek=document.getElementById('useTime')
  if(expected){
    if(seek)throw Error('Use an unmodified manual review')
    for(const [pose,hash] of expected){
      const before=lastPaint(canvas)
      location.hash=pose+'&eye=0,0.5,1'
      await new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
      const actual=await surface()
      if(lastPaint(canvas)===before||actual!==hash)
        throw Error('Guide differs from the original review at '+location.hash)
    }
    return
  }
  const shots=new Map()
  for(let i=0;i<=Math.round(+seek.max/+seek.step);i++){
    seek.value=i*+seek.step
    seek.dispatchEvent(new Event('input',{bubbles:true}))
    const [page,...fields]=location.hash.split('&')
    const params=new URLSearchParams(fields.join('&'))
    if(!params.has('time')||+params.get('time')!==seek.valueAsNumber)throw Error('Stale guide link '+location.hash)
    for(const key of ['play','time','hand','goal','action'])params.delete(key)
    const pose=page+'&'+params
    if(!shots.has(pose))shots.set(pose,await surface())
  }
  if(shots.size<2||new Set(shots.values()).size<2)throw Error('Static guide '+location.hash)
  return [...shots]
}

const browser=await launchBrowser()
const coverage={},files=new Set([
  'examples/fit/check-guides.mjs','examples/fit/controls.mjs','cad_inspection/read-sketch.mjs',
  'docs/portable-review.mjs','docs/objects/use-movie.mjs','docs/objects/mp4.mjs'
])
try{
  for(const [name,starts] of Object.entries(playback)){
    const page='reviews/'+name+'.html',errors=[]
    async function open(hash,original=false){
      const tab=await browser.newPage({viewport:{width:520,height:790},reducedMotion:'reduce'})
      tab.on('pageerror',err=>errors.push(err.message))
      tab.on('request',req=>{
        const {pathname}=new URL(req.url())
        if(/\.(?:html|mjs|json|css)$/.test(pathname))files.add('docs'+pathname)
      })
      await tab.addInitScript({content:'window.reviewPacket = '+packet.toString()})
      await openReview(tab,{page,hash},undefined,{original})
      await tab.waitForSelector(original?'#sketch:visible':'#useTime:visible')
      return tab
    }
    for(const start of starts){
      const guide=start+'&play=use'
      const tab=await open(guide)
      const shots=await tab.evaluate(walk)
      await tab.close()
      // Start on the matching product. Dental packing fetches the two
      // cases independently, so a change of family can outlast a paint.
      const manual=await open(start,true)
      if(name==='dental-packing')await manual.waitForSelector(
        '#select-'+start.slice(1).split('&')[0]+'[aria-current="page"]')
      await manual.evaluate(walk,shots)
      await manual.close()
      if(errors.length)throw Error(errors.join('\n'))
      const digest=createHash('sha256').update(JSON.stringify(shots)).digest('hex')
      coverage[name+guide]={poses:shots.length,digest}
      console.log(name+guide,shots.length,'matching poses')
    }
  }
} finally { await browser.close() }
const paths=[...files].sort()
const ids=execFileSync('git',['hash-object','--stdin-paths'],{input:paths.join('\n')+'\n',encoding:'utf8'}).trim().split('\n')
const blobs=Object.fromEntries(paths.map((file,i)=>[file,ids[i]]))
const output='docs/guide-playback.json'
const value=JSON.stringify({coverage,blobs},null,2)+'\n'
if(process.argv[2]==='--write')writeFileSync(output,value)
else if(readFileSync(output,'utf8')!==value)throw Error('Changed playback results '+output)
console.log(process.argv[2]==='--write'?'Wrote':'Verified',output)
