// Run the model's adapter offline. It gets an action factory, never the
// report. The same sample supplies the scene checks, renders and native replay.
import {readFileSync} from 'node:fs'
import {posix as path} from 'node:path'
import {pathToFileURL} from 'node:url'
import {inputs} from '../../docs/interaction-proof.mjs'
import {study} from './scene.mjs'
import {windows} from './trace.mjs'
import {snapshot} from './comparison.mjs'
import {bindControls,browserFrames} from './controls.mjs'

const source=file=>readFileSync(file,'utf8')

// The paired row is evidence for a reviewer. Software can check its identity
// and freshness, not whether the photograph supports the author's inference.
export function compare({record,source:url,rights,views},read=source){
  if(!/^(?:model\/[^/]+|examples\/fit)\/.+\.md$/.test(record)||
     !url?.startsWith('https://')||!rights||!views.length)
    throw Error('Name the comparison record, original recording and rights')
  const md=read(record)
  if(!md.includes(url)||!md.includes(rights))throw Error(record+' lacks source or rights')
  const files=new Set([record])
  for(const {image,reference,frame} of views){
    const paired=md.split('\n').some(line=>line.includes(']('+image+')')&&
      line.includes(']('+reference+')')&&line.includes(frame))
    if(!paired||!frame||!reference||reference===image||!image.endsWith('.webp'))
      throw Error('Pair '+image+' with the recording and frame in '+record)
    for(const f of [image,reference]){
      if(f.startsWith('https://'))continue
      if(!/^[a-zA-Z0-9._/-]+$/.test(f)||f.includes('..')||f.startsWith('/'))
        throw Error('Use local filenames or an original https link')
      files.add(path.join(path.dirname(record),f))
    }
  }
  return files
}

// Use the order actually played. A page with separate sliders cannot
// claim a connected task until the browser can play that sequence.
export function decisions(tasks,controls,sequences,results,read=source){
  const route=new Map(Object.entries(controls).map(([k,c])=>[c.route,k]))
  const groups=sequences.map(run=>run.map(r=>route.get(r)))
  const played=new Set(groups.flat())
  for(const label of route.values())if(!played.has(label))groups.push([label])
  const all=groups.flat()
  if(all.includes(undefined)||all.length!==route.size||tasks?.length!==groups.length)
    throw Error('Compare each public task in its observed order')
  return groups.map(actions=>{
    const same=t=>JSON.stringify(t.actions)===JSON.stringify(actions)
    const {record,chosen,alternative}=tasks.find(same)??{}
    if(!record||!chosen||!alternative||chosen===alternative||
        !actions.every(k=>results[k].views?.some(v=>v.record===record)))
      throw Error('Compare two strategies alongside the recordings for '+actions.join(', '))
    const lines=read(record).split('\n')
    if(![chosen,alternative].every(name=>lines.some(s=>s.startsWith('| '+name+' |'))))
      throw Error('Describe both strategies in '+record)
    for(let i=1;i<actions.length;i++){
      const a=actions[i-1],b=actions[i]
      const from=results[a],to=results[b]
      if(from.side!==to.side)continue
      const {release}=from.holds?.at(-1)??from,{acquire}=to.holds?.[0]??to
      const {end}=controls[a],{start}=controls[b]
      if(release<end&&start<acquire&&
          !from.views.some(v=>v.at>release&&v.at<end)&&!to.views.some(v=>v.at>start&&v.at<acquire))
        throw Error('Compare the free hand between '+a+' and '+b)
    }
    return {actions,record,chosen,alternative}
  })
}

export function evaluate({page,assets,comparisons,exercise,step,tasks},adapter,read=source,publicView){
  if(!/^docs\/reviews\/[\w-]+\.html$/.test(page)||!Array.isArray(assets)||
     !comparisons.length||!(step?.degrees>0&&step.mm>0))
    throw Error('Name the review, data, comparisons and maximum sample increments')
  const records=new Set(),captures=new Map()
  for(const group of comparisons){
    for(const f of compare(group,read))records.add(f)
    for(const view of group.views){
      const {label,image,at,reference,frame}=view
      const file=path.join(path.dirname(group.record),image)
      if(!Number.isInteger(at)||captures.has(file)||!label)throw Error('Check capture '+file)
      captures.set(file,{label,at,view,link:{record:group.record,at,file,reference,frame}})
    }
  }
  const controls=publicView&&bindControls(publicView.routes)
  const report={page,adapter,assets:[...new Set([...assets,...(publicView?.assets??[])])].sort(),
    records:[...records].sort(),step}
  const files=inputs(report,read)
  const run=study(step),pictures={}
  function action(spec){
    if(publicView&&!spec.frame)throw Error(spec.label+' needs a continuous pose function')
    const checkPaint=controls?.action(spec)
    const views=[...captures.values()].filter(c=>c.label===spec.label)
    for(const [i,span] of windows(spec).entries()){
      if(!views.some(c=>c.at>=span.acquire&&c.at<=span.release))
        throw Error(spec.label+' needs a recorded comparison under load at '+span.acquire+'–'+span.release)
      if(i&&!views.some(c=>c.at===span.start))
        throw Error(spec.label+' needs a recorded comparison between grips at '+span.start)
    }
    const tick=run.action(spec)
    return sample=>{
      checkPaint?.(sample)
      const checked=tick(sample)
      for(const {at,view,link} of views)if(sample.at===at)
        pictures[link.file]=snapshot(sample.parts,view)
      return checked
    }
  }
  exercise(action)
  if(controls)report.controls=controls.finish()
  const {results,limbs}=run.finish()
  for(const [file,{label,link}] of captures){
    if(!pictures[file])throw Error('Missing comparison pose '+file)
    results[label].views??=[]
    results[label].views.push(link)
  }
  if(controls)report.tasks=decisions(tasks,report.controls,publicView.sequences,results,read)
  return {report:{...report,results},limbs,files,pictures}
}

if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
  const adapter=process.argv[2]
  if(!/^model\/[\w-]+\/action\.mjs$/.test(adapter))throw Error('Specify model/name/action.mjs')
  const {review}=await import(pathToFileURL(adapter))
  const controls=await browserFrames(review.page)
  process.stdout.write(JSON.stringify(evaluate(review,adapter,source,controls)))
}
