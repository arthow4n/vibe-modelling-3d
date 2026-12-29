import assert from 'node:assert/strict'
import {stroke} from './starts.mjs'
import {work} from './contact.mjs'
import {sequence} from './motion.mjs'
import {redirect} from './redirect.mjs'

const point=({x,y,z})=>[x,y,z]
function before(result,density){
  const {step,path,state}=result
  const p=path.slice(0,step+1).concat([point(state)])
  const rows=[]
  for(let i=1;i<p.length;i++){
    const [a,b]=[p[i-1],p[i]]
    const n=Math.ceil((b[1]-a[1])/3)*density
    for(let j=0;j<n;j++){
      const [x,y,z]=a.map((v,k)=>v+(b[k]-v)*j/n)
      rows.push({state:{...state,x,y,z}})
    }
  }
  return rows
}

// Hold the dial if drag exceeds the torque. This branch instead asks
// how far a hand can steer it if resistance is low. Every change of
// swivel angle must have a driving contact on the carrier.
function steer(density){
  const find=stroke('span')
  const first=find(30)
  const rows=before(first,density)
  const stops=[[30,0],[17,6],[15,4],[13.4,4],[12.65,4],[12.61,2]]
  function touch(a){
    const row=find(a)
    const {hit,state}=row
    const {twist}=work('span',state,hit)
    assert(hit.key==='hub'&&twist<0,'would rotate without a push at '+a)
    if(rows.length)assert(state.y>rows.at(-1).state.y,'would reverse on approach')
    rows.push({state,hit,twist,steering:true})
  }
  touch(30)
  for(let i=1;i<stops.length;i++){
    const [a,n]=stops[i],b=stops[i-1][0]
    for(let j=1;j<=n*density;j++)touch(b+(a-b)*j/(n*density))
  }
  // Locate the last touch and the closest unobstructed angle. The
  // bisection interval is under 0.00001° (much less than mesh accuracy).
  let lo=12.60,hi=12.61
  assert(find(lo).hit.key==='roller')
  for(let k=0;k<11;k++){
    const a=(lo+hi)/2
    if(find(a).hit.key==='hub')hi=a
    else lo=a
  }
  if(hi<12.61)for(let k=1;k<=density;k++)touch(12.61+(hi-12.61)*k/density)
  const moved=sequence('span',{angle:lo,fan:.8},density).filter(r=>r.hit)
  const last=rows.at(-1).state
  for(let j=1;j<6*density;j++){
    const y=last.y+(moved[0].state.y-last.y)*j/(6*density)
    rows.push({state:{...last,angle:lo,y}})
  }
  return rows.concat(moved)
}

export function scenarios(type){
  const both={straight:{},diagonal:{head:22,gap:.30},other:{head:-22,gap:.30},
    skew:{angle:22},opposite:{angle:-22},ajar:{start:12},
    high:{gap:type==='bow'?3:1.5,stalled:true},
    crosswise:{angle:90,stalled:true},reverse:{angle:180,stalled:true}}
  if(type!=='span')return {...both,sweep:{angle:180,recover:true}}
  return {straight:{},diagonal:{head:22,angle:22},skew:{steer:true},ajar:{start:4},
    high:both.high,crosswise:both.crosswise,reverse:{angle:180}}
}

export function trace(type,opts,density=1){
  if(opts.stalled||opts.recover){
    const {angle=0}=opts
    const row=stroke(type,opts)(angle)
    assert(row.hit.point&&!(row.drive>0),'expected a blocked approach')
    const rows=before(row,density)
    if(opts.recover){
      rows.push({...row,search:true})
      return redirect(type,rows,density)
    }
    return rows.concat([row])
  }
  return opts.steer?steer(density):sequence(type,opts,density)
}
