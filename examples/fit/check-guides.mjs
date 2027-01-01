// Confirm that the display layer on old reviews only replays poses that
// already exist. This is a geometry comparison, never a new grip study.
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {parseArgs} from 'node:util'
import {launchBrowser,openReview} from '../../cad_inspection/read-sketch.mjs'
import {guideRoutes,inputFiles,output,settings,receipt,checkReport,changedRoutes} from '../../docs/guide-proof.mjs'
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
    if(document.hidden||!canvas.checkVisibility()||!painted||!document.getElementById('poster').hidden)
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

async function compare(browser,{key,page,start,guided,manual}){
  const errors=new Set()
  async function load(original,expected){
    // newPage creates an isolated browser context with its own caches.
    const tab=await browser.newPage(settings)
    const files=original?manual:guided
    const required=new Set(files.filter(f=>/\.(?:html|mjs|json|css)$/.test(f)))
    tab.on('pageerror',err=>errors.add(err.message))
    tab.context().on('request',req=>{
      const url=new URL(req.url())
      if(url.origin!=='https://sketch.invalid'||url.search||!files.includes('docs'+url.pathname))
        errors.add('Undeclared guide dependency '+url.pathname)
    })
    tab.context().on('response',response=>{
      if(response.ok())required.delete('docs'+new URL(response.url()).pathname)
    })
    try{
      await tab.addInitScript({content:'window.reviewPacket = '+packet.toString()})
      const hash=original?start:start+'&play=use'
      await openReview(tab,{page,hash},undefined,{original})
      await tab.waitForSelector(original?'#sketch:visible':'#useTime:visible')
      // Dental packing fetches each case independently. Wait for the
      // matching family before seeking the first manual pose.
      if(original&&page==='reviews/dental-packing.html')await tab.waitForSelector(
        '#select-'+start.slice(1).split('&')[0]+'[aria-current="page"]')
      const result=await tab.evaluate(walk,expected)
      if(required.size)throw Error('Missing playback inputs for '+key+' '+[...required].join(', '))
      return result
    }finally{await tab.close()}
  }
  const shots=await load(false)
  await load(true,shots)
  if(errors.size)throw Error(key+'\n'+[...errors].join('\n'))
  const digest=createHash('sha256').update(JSON.stringify(shots)).digest('hex')
  console.log(key,shots.length,'matching poses')
  return {poses:shots.length,digest}
}

const {values:{write,update,serial}}=parseArgs({options:{
  write:{type:'boolean'},update:{type:'boolean'},serial:{type:'boolean'}
}})
if(update&&write)throw Error('Choose --update for changed guides or --write for a full replay')
const routes=guideRoutes(file=>readFileSync(file,'utf8'))
const files=inputFiles(routes)
function snapshot(){
  const ids=execFileSync('git',['hash-object','--',...files],{encoding:'utf8'}).trim().split('\n')
  return Object.fromEntries(files.map((file,i)=>[file,ids[i]]))
}
const blobs=snapshot()
const saved=update?readFileSync(output,'utf8'):null
const previous=update?JSON.parse(saved):null
const coverage={}
const require=createRequire(new URL('../../cad_inspection/read-sketch.mjs',import.meta.url))
const playwright=require('playwright/package.json').version
const browser=await launchBrowser()
const versions={chromium:browser.version(),playwright,node:process.version,settings}
try{
  const pending=update?changedRoutes(routes,previous,versions,blobs):[...routes]
  console.log('Replaying',pending.length,'of',routes.length,'legacy guides')
  // Take opposite ends to keep the largest mesh loads apart. Results
  // retain the original registry order regardless of completion order.
  for(const {key} of routes)coverage[key]=previous?.coverage[key]
  async function worker(next){
    while(pending.length){
      const route=next()
      const result=await compare(browser,route)
      coverage[route.key]=receipt(route,versions,blobs,result)
    }
  }
  await Promise.all([worker(()=>pending.shift()),!serial&&worker(()=>pending.pop())])
} finally { await browser.close() }

const report={coverage,browser:versions,blobs}
checkReport(routes,report,new Map(Object.entries(snapshot())))
const value=JSON.stringify(report,null,2)+'\n'
if(update&&readFileSync(output,'utf8')!==saved)throw Error('Playback report changed during update')
const replace=write||update&&value!==saved
if(replace)writeFileSync(output,value)
else if(!update&&readFileSync(output,'utf8')!==value)throw Error('Changed playback results '+output)
console.log(replace?'Wrote':'Verified',output)
