import assert from 'node:assert/strict'
import {stroke} from './starts.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {designs} from './objects.mjs'
import {work,surface} from './contact.mjs'
import {arch,sequence} from './motion.mjs'
import {pull} from './pull.mjs'
import {redirect,rub} from './redirect.mjs'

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
function steer(start,density){
  const sign=Math.sign(start),find=stroke('span')
  const rows=before(find(start),density)
  // Find the last shoulder touch and the first unobstructed angle.
  // Search in magnitude so that the two directions are independent.
  let lo=0,hi=20
  assert(find(lo).hit.key==='roller'&&find(sign*hi).hit.key==='hub')
  for(let k=0;k<23;k++){
    const a=(lo+hi)/2
    if(find(sign*a).hit.key==='hub')hi=a
    else lo=a
  }
  const stops=[[Math.abs(start),0],[31,10],[hi+4,10],[hi+1,4],[hi+.2,4],[hi+.02,4],[hi,3]]
  function touch(a){
    const row=find(sign*a)
    const {hit,state}=row
    const {twist}=work('span',state,hit)
    assert(hit.key==='hub'&&sign*twist<0,'would rotate without a push at '+a)
    if(rows.length)assert(state.y>rows.at(-1).state.y,'would reverse on approach')
    rows.push({state,hit,twist,steering:true})
  }
  touch(stops[0][0])
  for(let i=1;i<stops.length;i++){
    const [a,n]=stops[i],b=stops[i-1][0]
    for(let j=1;j<=n*density;j++)touch(b+(a-b)*j/(n*density))
  }
  const moved=sequence('span',{angle:sign*lo,fan:.8},density).filter(r=>r.hit)
  const last=rows.at(-1).state
  for(let j=1;j<6*density;j++){
    const y=last.y+(moved[0].state.y-last.y)*j/(6*density)
    rows.push({state:{...last,angle:sign*lo,y}})
  }
  return rows.concat(moved)
}

// Continue off centre until the adjacent finger meets a rising arm.
// The last clear pose and the first intersection bound the second touch.
function obstruction(opts,density){
  const solve=arch(opts)
  const wall=p=>designs.span.item('outer_l',p).mesh
  const touch=({state:p})=>inspectSurface(wall(p)).against(surface(p))[0]?.point
  let lo=8,hi=14
  assert(!touch(solve(lo))&&touch(solve(hi)))
  for(let i=0;i<20;i++){
    const mid=(lo+hi)/2
    if(touch(solve(mid)))hi=mid
    else lo=mid
  }
  const rows=sequence('span',opts,density).filter(r=>r.state.usb<=8)
  const n=6*density
  for(let i=1;i<=n;i++)rows.push(solve(8+(lo-8)*i/n))
  const p=rows.at(-1).state
  p.block=touch(solve(hi))
  for(const mesh of [wall(p),surface(p)]){
    const gap=inspectSurface(mesh).near({a:p.block,b:p.block,r:0},.1).gap
    assert(gap<.001,'Missing touch on the side of the link')
  }
  return rows
}

export function scenarios(type){
  const low={low:true},level={level:true,stalled:type!=='bow'}
  const both={straight:{},pull:{pull:true},low,level,diagonal:{head:22},other:{head:-22},
    skew:{angle:22},opposite:{angle:-22},ajar:{start:12},
    high:{gap:type==='bow'?3.4:type==='glide'?2:1.5,stalled:true},
    crosswise:{angle:90,stalled:true},reverse:{angle:180,stalled:true}}
  const skim={gap:.6}
  if(type!=='span')return {...both,sweep:{angle:180,recover:true},skim,offset:{offset:5}}
  return {straight:{hook:true},pull:{hook:true,pull:true},low,level,diagonal:{head:22,angle:22},skew:{steer:50},opposite:{steer:-50},
    skim,offset:{offset:2.5,realign:true},drift:{offset:2.5,stop:true},ajar:{start:4},
    high:both.high,crosswise:both.crosswise,rub:{angle:90,recover:true,hook:true},reverse:{angle:180,hook:true},long:{long:true,hook:true}}
}

export function trace(type,opts,density=1){
  if(opts.pull)return pull(type,sequence(type,opts,density),density)
  if(opts.stop)return obstruction(opts,density)
  if(opts.stalled||opts.recover){
    const {angle=0}=opts
    const row=stroke(type,opts)(angle)
    assert(row.hit.point&&!(row.drive>0),'expected a blocked approach')
    const rows=before(row,density)
    if(opts.recover){
      rows.push({...row,search:true})
      return type==='span'?rub(rows,density):redirect(type,rows,density)
    }
    return rows.concat([row])
  }
  return opts.steer?steer(opts.steer,density):sequence(type,opts,density)
}
