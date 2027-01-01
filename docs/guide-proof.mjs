// Supplement checkActions without changing the verifier shared by print studies.
// Keep the full staged blob union for that check. Derive each route's inputs
// independently of the report, including on the sparse Pages runner.
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {posix as path} from 'node:path'
import {pathToFileURL} from 'node:url'
import {isDeepStrictEqual} from 'node:util'
import {modules,stagedFiles} from './interaction-proof.mjs'
import {playback,withUse} from './portable-review.mjs'

export const output='docs/guide-playback.json'
export const settings={viewport:{width:520,height:790},reducedMotion:'reduce',serviceWorkers:'block'}
const hash=value=>createHash('sha256').update(JSON.stringify(value)).digest('hex')

export function guideRoutes(read) {
  const shared=modules('examples/fit/check-guides.mjs',read)
  // The registry dispatches to many unrelated models. Each legacy branch
  // loads the original page's scene modules and the meshes listed below.
  // The browser must reject every request outside this graph on either load.
  const registry='docs/objects/use-model.mjs'
  shared.add(registry)
  modules('docs/objects/use-movie.mjs',read,shared)
  return Object.entries(playback).flatMap(([name,starts])=>{
    const page='reviews/'+name+'.html',file='docs/'+page
    const raw=read(file)
    function resources(html,known=[]){
      const inputs=modules(file,f=>f===file?html:read(f),new Set(known))
      // Include lazy images even when the browser does not request them.
      for(const [,url] of html.matchAll(/(?:src|href)="(\.\.\/[\w./-]+\.(?:css|webp|svg|jpg|png))"/g))
        inputs.add(path.join('docs/reviews',url))
      return [...inputs]
    }
    const guided=resources(withUse(raw,file),[registry]),manual=resources(raw)
    return starts.map(start=>{
      const id=name==='dental-packing'?'dental-'+start.slice(1).split('&')[0]:name
      const meshes=(name==='pixel-three'?[id,'pixel-pocket','three-reaches']:[id])
        .map(mesh=>'docs/objects/'+mesh+'.json')
      const files=[...new Set([...shared,...guided,...manual,...meshes])].sort()
      return {key:name+start+'&play=use',page,start,files,
        guided:[...guided,...meshes],manual:[...manual,...meshes]}
    })
  })
}

export const inputFiles=routes=>[...new Set(routes.flatMap(route=>route.files))].sort()

export function receipt(route,browser,blobs,{poses,digest}) {
  const inputs=route.files.map(file=>[file,blobs[file]])
  return {poses,digest,receipt:hash([route.key,poses,digest,browser,inputs])}
}

// The original 15 route names, counts and ordered painted pose digests at
// 39189ef9. Changing a control or its coverage needs review, even on --write.
const frozen='bc99867895c711ee1ff1610bd92cba3a0aeebf0dc843b68702c93dab945037ae'
export function checkReport(routes,report,index) {
  const {browser,coverage,blobs}=report
  if(!isDeepStrictEqual(report,{coverage,browser,blobs}))
    throw Error('Expected coverage, browser and blobs in '+output)
  const {chromium,playwright,node}=browser??{}
  if(!isDeepStrictEqual(browser,{chromium,playwright,node,settings})||
     ![chromium,playwright,node].every(v=>typeof v==='string')||
     !/^\d+\.\d+\.\d+\.\d+$/.test(chromium)||
     !/^\d+\.\d+\.\d+$/.test(playwright)||!/^v\d+\.\d+\.\d+$/.test(node))
    throw Error('Missing guide browser versions or changed playback settings')
  const files=inputFiles(routes)
  if(!isDeepStrictEqual(Object.keys(blobs),files))throw Error('Incomplete guide dependencies')
  for(const file of files)
    if(!/^[a-f0-9]{40}$/.test(blobs[file])||index&&index.get(file)!==blobs[file])
      throw Error('Stale guide comparison for '+file)
  const shots={}
  for(const route of routes){
    const row=coverage[route.key]
    if(!row||!isDeepStrictEqual(row,receipt(route,browser,blobs,row)))
      throw Error('Missing or inconsistent receipt for '+route.key)
    shots[route.key]={poses:row.poses,digest:row.digest}
  }
  if(Object.keys(coverage).length!==routes.length||hash(shots)!==frozen)
    throw Error('Changed legacy guide coverage or painted geometry')
}

export function changedRoutes(routes,report,browser,blobs){
  checkReport(routes,report)
  return routes.filter(route=>{
    const row=report.coverage[route.key]
    return row.receipt!==receipt(route,browser,blobs,row).receipt
  })
}

if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
  const cache=new Map()
  function staged(file){
    if(!cache.has(file))cache.set(file,execFileSync('git',['show',':'+file],{encoding:'utf8'}))
    return cache.get(file)
  }
  const routes=guideRoutes(staged)
  checkReport(routes,JSON.parse(staged(output)),stagedFiles())
  console.log('Verified staged receipts for',routes.length,'legacy guides')
}
