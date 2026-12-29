// Stop on first touch. Do not steer a swivel or yield a fingertip to
// improve the result. A positive first impulse need not complete a lift.
import {pathToFileURL} from 'node:url'
import {unit,subtract} from '../../docs/objects/solids.mjs'
import {add,mul} from '../../docs/objects/myohand.mjs'
import {types} from '../../docs/objects/three-model.mjs'
import {surface,target,work,numbers} from './contact.mjs'
import {approach} from './sweep.mjs'
import {designs} from './objects.mjs'

// Two fixed strokes. Follow the flat back and descend into the lowered
// lane before lifting. The arch approach clears the 0.15 mm entrance rim.
// Include the fixed back itself. Do not pass through a high shoulder.
export function stroke(type,{offset=0,gap=0,bend=8,level=false}={}){
  const pts=type==='span'?[[-84,3.56],[-40,3.56],[-31,.41],[-16,.41]]:
    [[-84,3.41],[-62,3.41],[-54,.41],[-41,.41]]
  const path=pts.map(([y,z])=>[1.66+offset,y,level?pts[0][1]:z+gap])
  const base={bend}
  const look=path.slice(1).map((end,i)=>{
    const from=path[i],delta=subtract(end,from),dir=unit(delta)
    const [x,y,z]=from
    return {from,dir,n:Math.hypot(...delta),first:approach(surface({...base,x,y,z}),dir)}
  })
  const {fixed,local,item}=designs[type]
  // Earlier surfaces can be behind a new segment (e.g. USB rim
  // before the low well). Only count advances from a clear start.
  const forward=(first,mesh)=>first(mesh,undefined,-1e-6)
  const fixedHits=look.map(({first})=>['shell','shield',...(fixed.rest?['rest']:[])]
    .map(key=>({key,...forward(first,fixed[key])})))
  return (angle,shift={})=>{
    const params={angle,...shift}
    const moving=Object.keys(local).map(k=>item(k,params))
    for(const [i,{from,dir,n,first}] of look.entries()){
      const hits=fixedHits[i].concat(moving.map(({key,mesh})=>({key,...forward(first,mesh)})))
      const hit=hits.filter(h=>h.travel>=-1e-6&&h.travel<=n).sort((a,b)=>a.travel-b.travel)[0]
      if(!hit)continue
      const [x,y,z]=add(from,mul(dir,hit.travel-.0005))
      const state={...params,...base,x,y,z}
      if(type==='span')state.second=Math.cos(angle*Math.PI/180)<0
      const result=hit.key===target(type)?work(type,state,hit):{}
      return {state,hit,...result,step:i,path}
    }
    return {state:params,hit:{key:'none'},path}
  }
}

export function print(type){
  const angles=Array.from({length:36},(_,k)=>k*10)
  const find=stroke(type)
  const summary=(name,list)=>{
    const pass=list.filter(r=>r.drive>0)
    const first=list.map(r=>r.drive>0?'+':r.drive<=0?'−':
      ({hub:'h',shell:'e',shield:'s',rest:'p',none:'.'})[r.hit.key]||'x')
    console.log(type,name,first.join(''),pass.length)
  }
  summary('centred',angles.map(a=>find(a)))
  for(const a of [0,22,-22,45,90,135,180,270]){
    const {hit,state,drive,twist}=find(a)
    console.log(a,hit.key,hit.point?numbers(hit.point):'-',
      drive===undefined?'':numbers([drive,twist]),'z',state.z?.toFixed(2))
  }
  for(const gap of [.6,1.2,1.5,2,2.6]){
    const check=stroke(type,{gap})
    const {drive,hit}=check(0)
    console.log(type,'raised',gap,hit.key,drive?.toFixed(2))
    if(gap===.6||gap===1.2)summary('up '+gap,angles.map(a=>check(a)))
  }
  for(const offset of [-5,5]){
    const check=stroke(type,{offset})
    summary('offset '+offset,angles.map(a=>check(a)))
  }
  for(const bend of [5,11,15]){
    const {drive,hit}=stroke(type,{bend})(0)
    console.log(type,'posture',bend,hit.key,drive?.toFixed(2))
  }
  if(type==='span'){
    for(const roll of [45,90,135,180,270]){
      const {hit,drive}=find(0,{roll})
      console.log(type,'sleeve',roll,hit.key,drive?.toFixed(3))
    }
  }
}

if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  for(const k of process.argv.slice(2).length?process.argv.slice(2):types)print(k)
}
