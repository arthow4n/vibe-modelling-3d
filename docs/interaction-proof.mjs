// The Pages checkout is sparse. Inspect staged blobs, including models and
// evidence, without checking them out, running model code or installing Python.
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {posix as path} from 'node:path'

const hand = /^docs\/objects\/(?:myohand|myoarm|palm|webxr-hand)\.mjs$/
const proof = /^docs\/checks\/[^/]+\.json$/
const legacy = {
  // Existing proposals, frozen at 39a4c57. These entries make no claim
  // about hand quality. Remove an entry on migration. Never add a new one.
  'dental-cup':'8e8f671335d8c8dc3712ae7f8111e72c30e91cbc1a75d3180be6f5ccf106eb50',
  'dental-packing':'3f026900ebe6c2e49217caa0503f0de6866978c6db8744b0440296f9009917cd',
  'pixel-grip':'6aafa9816f0b90b36ddeecdcd7e99d5d1e25ff6ea4b7efaf41eb76c338cd5b7d',
  'pixel-pocket':'1f5c6860d4bef67c339dd19d54d6f17d153878a3c79cdf51e3cbcc53ba687d14',
  'pixel-three':'ba92c7e651823f67fe3a66b2a0f4d36cc0ad8c3d95ee7cc0902ee13a9955d690',
  'sink-kit':'6ac66f97c4e8351610343da74975a3480cb3387cc0ffe15ded2de5465477800f',
  'sunglasses-carry':'daadeb36b4fef24a8264c51426e56936d41492bec413f6346c748a9b6b252fcb',
  'sunglasses-shell':'128e5e2539f99d9273f2654173bce5f3b13ba1119a378bc66881fdf705067a63',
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
    if(/^(?:[a-z]+:|\/)/i.test(url))continue
    modules(path.join(path.dirname(file),url),read,found)
  }
  return found
}

// Private pose and mechanism sources in the old pages. Shared display
// helpers and UI copy are outside this one-time migration boundary.
export function legacyKey(files,index) {
  const parts=[...files].filter(f=>!hand.test(f)&&f.endsWith('.mjs')&&
    !/(?:-ui|\/orbit|\/view-link|\/solids|\/sections)\.mjs$/.test(f))
  const ids=parts.sort().map(f=>[f,index.get(f)])
  return createHash('sha256').update(JSON.stringify(ids)).digest('hex')
}

export function inputs({page,adapter,assets,records},read,{sparse=false}={}) {
  const paths=modules(page,read)
  // The generator expands both offline graphs. In CI only their blob IDs
  // are available. An import edit changes an already recorded ID.
  for(const entry of [adapter,'examples/fit/review.mjs']){
    if(sparse)paths.add(entry)
    else modules(entry,read,paths)
  }
  for(const name of ['arm.py','check.py','comparison.py','coordination.py','coordination.json'])
    paths.add('examples/fit/'+name)
  for(const file of [...assets,...records]){
    if(!/^(?:model|docs|examples)\//.test(file)||path.normalize(file)!==file)
      throw Error('Expected repository input '+file)
    paths.add(file)
  }
  return [...paths].sort()
}

export function checkActions(reviews) {
  const index=stagedFiles(),reports=new Map()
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
      if(legacy[path.basename(page,'.html')]===legacyKey(files,index))continue
      throw Error(page+' needs an interaction check. See examples/fit/motion.md')
    }
    const {adapter,results,blobs,records}=report
    const rerun='Run ./execute.py examples/fit/check.py '+adapter+' --write and stage the results'
    if(!records?.some(f=>f.endsWith('.md'))||!records.some(f=>f.endsWith('.webp'))||
       !Object.keys(results).length||!Object.values(results).every(r=>
         r.moves>0&&r.poses>r.moves&&r.native?.poses>=r.poses&&r.native.bodyGap>=0&&r.views?.length))
      throw Error('Incomplete interaction evidence for '+page+'. '+rerun)
    const required=inputs(report,staged,{sparse:true})
    for(const f of new Set([...required,...Object.keys(blobs)])){
      if(!index.has(f)||index.get(f)!==blobs?.[f])
        throw Error('Stale interaction evidence for '+f+'. '+rerun)
    }
  }
}
