// The Pages checkout is sparse. Inspect staged blobs, including models and
// evidence, without checking them out, running model code or installing Python.
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {posix as path} from 'node:path'
import {playback} from './portable-review.mjs'

const hand = /^docs\/objects\/(?:myohand|myoarm|palm|webxr-hand)\.mjs$/
const proof = /^docs\/checks\/[^/]+\.json$/
const legacy = {
  // Existing proposals, frozen at 39a4c57. These entries make no claim
  // about hand quality. Remove an entry on migration. Never add a new one.
  'dental-cup':'93c8e017a6da460a17025c1a92cb4676259b08f34a9f896120c854882e629277',
  'dental-packing':'9b221504df1e8845247ffade564b2b504f0d582bf192a292073656f7b21bf8f0',
  'pixel-grip':'d233dbe180f54c69078e95e3ca988df76ede46c78e4dc4fea5eeb2c4ea96d6dd',
  'pixel-pocket':'eadacca1f0380eddc74a49b257c6880e3bd72b552ccdf34428573fd6068524fc',
  'pixel-three':'980912ffc78a0cb958af959694d99309804a7259d1252bdf0df93503544d1858',
  'sink-kit':'32df1514ef7af19768c6ce8a0db3e5613ae9ac195d8cd3e6e9a84bcc5c045cc0',
  'sunglasses-shell':'7aaeab562acec37456d5a658be13cb8994e9135a7e7bf9a923c6e3aab84bf98e',
}

export function stagedFiles() {
  const lines = execFileSync('git',['ls-files','--stage','-z'],{encoding:'utf8',maxBuffer:16*1024*1024})
  return new Map(lines.split('\0').filter(Boolean).map(line=>{
    const [stage,file] = line.split('\t')
    return [file,stage.split(' ')[1]]
  }))
}

const staged = file => execFileSync('git',['show',':'+file],{encoding:'utf8',maxBuffer:32*1024*1024})

// Public reviews use local ES modules. Follow import, re-export, literal
// import() and script src. Include fetched mesh/data files in assets.
export function modules(file,read,found=new Set()) {
  if(found.has(file))return found
  found.add(file)
  const text = read(file)
  if(!text.includes('.mjs')&&!text.includes('.js'))return found
  for(const [,url] of text.matchAll(/(?:\bfrom\s*|\bimport\s*\(?\s*|<script\b[^>]*?\bsrc\s*=\s*)['"]([^'"]+\.m?js)(?:[?#][^'"]*)?['"]/g)){
    // Only literal local paths. portable-review also contains a regexp
    // matching import syntax, which is not itself a dependency.
    if(!/^[\w.][\w./-]*$/.test(url))continue
    modules(path.join(path.dirname(file),url),read,found)
  }
  return found
}

// Pin the old controls as well as their private pose and mechanism
// sources. Shared display helpers remain outside this migration boundary.
export function legacyKey(files,index) {
  const parts=[...files].filter(f=>f.endsWith('.html')||
    !hand.test(f)&&f.startsWith('docs/objects/')&&f.endsWith('.mjs')&&
    !/(?:\/orbit|\/view-link|\/solids|\/sections)\.mjs$/.test(f))
  const ids=parts.sort().map(f=>[f,index.get(f)])
  return createHash('sha256').update(JSON.stringify(ids)).digest('hex')
}

export function inputs({page,adapter,assets,records},read,{sparse=false}={}) {
  const paths=modules(page,read)
  // The captioned export has its own worker, launched with new URL().
  // Bind it to the same evidence as the public guide.
  if(paths.has('docs/objects/use-video.mjs'))modules('docs/objects/use-movie.mjs',read,paths)
  // The generator expands both offline graphs. In CI only their blob IDs
  // are available. An import edit changes an already recorded ID.
  for(const entry of [adapter,'examples/fit/review.mjs']){
    if(sparse)paths.add(entry)
    else modules(entry,read,paths)
  }
  for(const name of ['arm.py','check.py','trajectory.py','comparison.py','coordination.py','coordination.json'])
    paths.add('examples/fit/'+name)
  for(const file of [...assets,...records]){
    if(!/^(?:model|docs|examples|physical_analysis)\//.test(file)||path.normalize(file)!==file)
      throw Error('Expected repository input '+file)
    paths.add(file)
  }
  return [...paths].sort()
}

// Playback can only supplement the original frozen controls, never replace
// their fingerprint or stand in for an interaction study. Check both loads.
export function checkPlayback(name,files,index,report){
  const rerun='Run node examples/fit/check-guides.mjs --write and stage the results'
  for(const start of playback[name]){
    const c=report?.coverage?.[name+start+'&play=use']
    if(!Number.isInteger(c?.poses)||c.poses<2||!/^[a-f0-9]{64}$/.test(c.digest))
      throw Error('Missing guide comparison for '+name+start+'. '+rerun)
  }
  const required=[...files,'docs/objects/use-legacy.mjs','docs/objects/use-player.mjs',
    'docs/objects/use-model.mjs','docs/objects/use-guides.mjs','docs/objects/use-sequence.mjs',
    'docs/objects/use-video.mjs','docs/objects/use-movie.mjs','docs/objects/mp4.mjs',
    'docs/portable-review.mjs','examples/fit/check-guides.mjs','examples/fit/controls.mjs',
    'cad_inspection/read-sketch.mjs']
  for(const f of new Set([...required,...Object.keys(report.blobs)])){
    if(!index.has(f)||index.get(f)!==report.blobs[f])
      throw Error('Stale guide comparison for '+f+'. '+rerun)
  }
}

export function checkActions(reviews) {
  const index=stagedFiles(),reports=new Map()
  const guideFile='docs/guide-playback.json'
  const guides=index.has(guideFile)&&JSON.parse(staged(guideFile))
  for(const file of index.keys())if(proof.test(file)){
    const report=JSON.parse(staged(file))
    const {page,adapter}=report
    if(!reviews.has(page)||reports.has(page)||!/^model\/[^/]+\/action\.mjs$/.test(adapter)||
       file!=='docs/checks/'+path.basename(page,'.html')+'.json')
      throw Error('Unmatched interaction report '+file)
    reports.set(page,report)
  }
  for(const page of reviews){
    const files=modules(page,staged)
    const report=reports.get(page)
    if(!report){
      if(![...files].some(f=>hand.test(f)))continue
      const name=path.basename(page,'.html')
      if(legacy[name]===legacyKey(files,index)){
        if(Object.hasOwn(playback,name))checkPlayback(name,files,index,guides)
        continue
      }
      throw Error(page+' needs an interaction check. See examples/fit/motion.md')
    }
    const {adapter,results,blobs,records,controls,tasks}=report
    const rerun='Run ./execute.py examples/fit/check.py '+adapter+' --write and stage the results'
    if(!records?.some(f=>f.endsWith('.md'))||!records.some(f=>f.endsWith('.webp'))||
       !Object.keys(results).length||!Object.values(results).every(r=>
         r.moves>0&&r.poses>r.moves&&r.native?.poses>=r.poses&&r.native.bodyGap>=0&&r.views?.length))
      throw Error('Incomplete interaction evidence for '+page+'. '+rerun)
    if(!controls||Object.keys(controls).length!==Object.keys(results).length||
      new Set(Object.values(controls).map(c=>c.route)).size!==Object.keys(results).length||
      !Object.entries(results).every(([label,r])=>{
        const c=controls[label]
        const count=c?.end-c?.start+1
        return c?.route.startsWith('#')&&Number.isInteger(c.start)&&Number.isInteger(c.end)&&
          count>1&&r.refinement?.extra>=count-1&&count+r.refinement.extra===r.poses&&
          r.refinement.maxSurfaceStep<=report.step?.surface&&/^[a-f0-9]{64}$/.test(c.digest)
      }))throw Error('Missing public control coverage for '+page+'. '+rerun)
    if(staged(page).includes('id="useTools"')&&
       !Object.values(controls).every(c=>c.guide?.startsWith('#')&&c.guide.includes('&play=use')))
      throw Error('Missing guided control coverage for '+page+'. '+rerun)
    const limits=(groups,digits)=>digits?.length&&['arm','wrist',...digits].every(key=>{
      const row=groups?.[key]
      return row?.joint&&['low','high'].includes(row.stop)&&Number.isFinite(row.at)&&
        Number.isFinite(row.degrees)&&row.degrees>=0
    })
    const labels=tasks?.flatMap(t=>t.actions)
    if(!labels||labels.length!==Object.keys(results).length||new Set(labels).size!==labels.length||
       !tasks.every(t=>records.includes(t.record)&&t.chosen&&t.alternative&&t.chosen!==t.alternative&&
         t.actions.length&&t.actions.every(k=>{
           const r=results[k],n=r?.native,holds=r?.holds??[r]
           return t.posture?.[r?.side]?.wristMM>=0&&r.views.some(v=>v.record===t.record)&&
             n.loadedWrist?.length===holds.length&&holds.length&&
             holds.every((h,i)=>limits(n.loadedWrist[i].nearest,h.digits))&&
             (r.support?.actor?r.support.side!==r.side&&limits(n.supportLimits,r.support.digits)&&
               Number.isFinite(r.support.travelError)&&Number.isFinite(r.support.maxSlip)&&
               r.support.maxSlip>=0&&r.support.maxSlip<=r.support.travelError:
               Number.isFinite(r.support?.level))&&
             Object.values(n.coordination).every(s=>s.flagged===0||s.review)
         })))throw Error('Incomplete task comparison for '+page+'. '+rerun)
    const required=inputs(report,staged,{sparse:true})
    for(const f of new Set([...required,...Object.keys(blobs)])){
      if(!index.has(f)||index.get(f)!==blobs?.[f])
        throw Error('Stale interaction evidence for '+f+'. '+rerun)
    }
  }
}
