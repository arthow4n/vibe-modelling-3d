// Run from the repository root. --write records only checked poses.
// The UI selects those poses individually. It never interpolates a hand
// through the bow or advances a mechanism on an independent animation.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {types} from '../../docs/objects/three-model.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {check} from './audit.mjs'
import {surface,target} from './contact.mjs'
import {scenarios,trace} from './traces.mjs'

function validate(type,name,opts,density){
  const rows=trace(type,opts,density)
  const at=rows.findIndex(r=>r.hit&&!r.steering&&!r.search)
  let worst=0,least=Infinity,minTurn=Infinity
  const poses=rows.map(({state,hit,drive,twist,steering,search},i)=>{
    const label=type+' '+name+' '+i
    if(i){
      const prev=rows[i-1]
      const a=prev.state
      if(a.angle!==state.angle&&Math.abs(a.angle-state.angle)>.00001)
        assert(hit&&prev.hit&&steering&&prev.steering&&twist*(state.angle-a.angle)>0,
          label+' unforced swivel')
      for(const k of ['usb','camera','fold']){
        const delta=(state[k]??0)-(a[k]??0)
        if(delta)assert(hit&&prev.hit&&drive*delta>0&&prev.drive*delta>0,
          label+' motion without a driving contact')
      }
    }
    const h=reaching(state)
    const key=hit&&(hit.key??target(type))
    // Check the joint-dependent skin on each distinct posture.
    // Other headings reproduce the same skeleton rotated as a whole.
    const anatomy=name==='sweep'||['straight','skew','low','long','pull'].includes(name)&&(i===0||i>=at)
    if(!opts.long&&name!=='sweep'){
      const bottom=Math.min(...surface(state).points.map(p=>p[2]))
      assert(bottom>=-10,label+' beyond the plane of the screen lip at '+bottom)
    }
    const gap=check(type,state,h,label,{name:key,hit,anatomy})
    if(hit){
      worst=Math.max(worst,gap)
      if(search)assert(i<at)
      else if(steering)minTurn=Math.min(minTurn,Math.abs(twist))
      else if(!opts.stalled){
        assert(i>=at)
        if(!opts.hook||!state.curl){
          assert(drive>0,label+' insufficient opening moment')
          least=Math.min(least,drive)
        }
      }
    }else if(i>at)assert.fail(label+' lost support')
    return hit?{...state,contact:key,point:hit.point,force:hit.force,drive,twist,steering}:{...state}
  })
  const num=x=>Number.isFinite(x)?+x.toFixed(5):'-'
  console.log(type,name,rows.length,'positions, first',at,'max gap',num(worst),
    'first, least drive',num(rows[at].drive),num(least),'min steering moment',num(minTurn))
  return {at,poses}
}
const args=process.argv.slice(2)
const write=args.includes('--write')
const picks=args.filter(k=>!k.startsWith('--'))
const result={}
for(const type of picks.length?[picks[0]]:types){
  result[type]={}
  for(const [name,opts] of Object.entries(scenarios(type))){
    if(picks.length>1&&!picks.includes(name))continue
    try{
      const data=validate(type,name,opts,args.includes('--quick')?1:2)
      if(!args.includes('--quick')){
        assert(data.at%2===0&&data.poses.length%2===1)
        data.at/=2
        data.poses=data.poses.filter((_,i)=>!(i%2))
      }
      result[type][name]=data
    }catch(e){
      console.error(type,name,e.stack)
      process.exitCode=1
    }
  }
}
if(!process.exitCode&&write){
  assert(!args.includes('--quick')&&!picks.length,'write the entire checked set')
  fs.writeFileSync(new URL('../../docs/objects/three-reaches.json',import.meta.url),
    JSON.stringify(result,(key,x)=>typeof x==='number'?+x.toFixed(8):x)+'\n')
}
