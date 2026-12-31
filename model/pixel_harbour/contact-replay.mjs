// Run from contact.py. Only the original gesture CLI can clear a scene here.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {appendFileSync,readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {reach} from '../../docs/objects/myoarm.mjs'
import {coefficients,fixture,probe,ratios} from './contact.mjs'
import {section} from './contact-section.mjs'

const work=process.argv[2]
const output=name=>join(work,name)
const source=name=>new URL(name,import.meta.url)
const read=file=>JSON.parse(readFileSync(file))
const starts=read(source('notes/starts.json')),hands=read(source('notes/hands.json'))
const report={ratios,coefficients,controls:{},starts:[]}

function replay(id,input,photo=false){
  const path=output('input.json'),log=output('scene.json')
  writeFileSync(path,JSON.stringify(input))
  execFileSync(process.execPath,[fileURLToPath(source('gesture.mjs')),path,
    ...(photo?[work]:[]),'--log',log],{stdio:['ignore','ignore','inherit']})
  const scene=read(log)
  assert.deepEqual(scene.input,input)
  assert.equal(scene.observations.length,input.poses.length)
  const left=reach('l',input.left,[0,0,0])
  for(const [i,q] of input.poses.entries()){
    const right=reach('r',q,[0,0,0])
    appendFileSync(output('limbs.jsonl'),JSON.stringify({id,i,left,right})+'\n')
  }
  return scene.observations
}

function original(id,record){
  const rows=replay(id,record.input)
  assert.deepEqual(rows,record.observations,id)
  console.error('Reproduced',id,rows.length)
  return rows
}

// Keep the old forced turns as negative controls. Check the gaps between
// samples on a declared joint-linear interpolation, never between starts.
for(const id of ['newctl/dense','newctl/shift','controls/sweep0pocket',
                 'controls/sweep24pocket','controls/hook0pocket']){
  const record=hands[id],rows=original(id,record)
  const counts=series=>({samples:series.length,clear:series.filter(r=>!r.problem).length,
    clearWithGap:series.filter(r=>!r.problem&&r.measurements.loop.gap?.[0]>0).length})
  const result=report.controls[id]=counts(rows)
  if(id.startsWith('controls/')){
    const src=record.input,poses=[],fold=[]
    for(let i=1;i<src.poses.length;i++)for(const t of [.25,.5,.75]){
      poses.push(src.poses[i].map((v,j)=>t*v+(1-t)*src.poses[i-1][j]))
      fold.push(t*src.fold[i]+(1-t)*src.fold[i-1])
    }
    const between=replay(id+' between',{...src,poses,fold})
    result.between=counts(between)
    result.between.problems=between.map(r=>r.problem)
    result.between.gaps=between.map(r=>r.measurements.loop.gap?.[0]??null)
  }
}

for(const [id,record] of Object.entries(starts)){
  const src=record.input,poses=[],fold=[],tests=[]
  for(const row of original(id,record)){
    const i=row.sample,angle=src.fold[i]
    if(row.problem)continue
    const f=fixture(src,angle)
    const result={id,i,angle,original:row.measurements.loop,trials:[]}
    report.starts.push(result)
    for(const ratio of ratios){
      const {path,data,before,hit,fromDown}=probe(src,i,ratio,f)
      result.fromDown=fromDown
      assert.equal(Math.round(before.gap*100)/100,result.original.gap[0])
      const begin=poses.length
      poses.push(...path)
      fold.push(...path.map(()=>angle))
      const crossed=poses.length-1
      if(data.contact&&ratio===.75){
        // Deliberately impose one degree of opening with this hand held
        // still. How far inside the new ring is the same skin point?
        const moved=fixture(src,angle+1).target
        assert.ok(moved.inside(hit.u))
        data.contact.intrusion=moved.near({a:hit.u,b:hit.u,r:0},4).gap
        poses.push(path.at(-2))
        fold.push(angle+1)
      }
      result.trials.push(data)
      tests.push({begin,crossed,data})
    }
  }
  if(!poses.length)continue
  const rows=replay(id+' curl',{...src,poses,fold})
  for(const {begin,crossed,data} of tests){
    for(const row of rows.slice(begin,crossed))assert.equal(row.problem,null,id)
    const last=rows[crossed-1].measurements.loop
    assert.equal(last.gap[0],Math.round(data.skinGap*100)/100)
    assert.equal(last.middle[1],Math.round(data.rigidGap*100)/100)
    const expected={skin:/against loop skin crosses surface/,rigid:/against loop distph3_coll_r bound/,
      base:/against base distph3_coll_r bound/}
    assert.match(rows[crossed].problem,expected[data.first])
    if(data.contact?.intrusion){
      assert.match(rows[crossed+1].problem,/against loop skin crosses surface/)
    }
  }
  if(id==='rest24-0'){
    const i=src.fold.indexOf(10)
    const {crossed,data}=tests.find(t=>t.data.ratio===.75&&fold[t.crossed]===10)
    const shots=replay(id+' stills',{...src,poses:[src.poses[i],poses[crossed-1]],fold:[10,10]},true)
    assert.ok(shots.every(s=>!s.problem))
    writeFileSync(output('contact.svg'),section(fixture(src,10),src.poses[i],
      poses[crossed-1],data,shots[0].measurements.loop.gap[0]))
  }
}

writeFileSync(output('report.json'),JSON.stringify(report,(_,v)=>{
  if(typeof v!=='number')return v
  assert.ok(Number.isFinite(v))
  return +v.toFixed(8)
}))
