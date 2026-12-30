// Run from the repository root. --write records only checked poses.
// --verify compares selected traces with the ones the viewer actually uses.
// The UI selects those poses individually. It never interpolates a hand
// through the bow or advances a mechanism on an independent animation.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {camLimit,rad,turn,types} from '../../docs/objects/three-model.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {check} from './audit.mjs'
import {surface,target,work} from './contact.mjs'
import {scenarios,trace} from './traces.mjs'

function validate(type,name,opts,density){
  const rows=trace(type,opts,density)
  const at=rows.findIndex(r=>r.hit&&!r.steering&&!r.search)
  let worst=0,least=Infinity,minTurn=Infinity,forward=Infinity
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
    const anatomy=name==='sweep'||name==='rub'||['straight','skew','low','long','pull'].includes(name)&&(i===0||i>=at)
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
        // The finger must load the assumed stop, not pull away from it.
        // On Span a positive longitudinal component favours the near
        // feet over the far pair under an opposing load at the apex.
        if(type!=='bow'){
          const {angle=0,head=0}=state
          const sign=type==='span'&&Math.cos((angle-head)*rad)<0?-1:1
          const push=sign*turn(hit.force,-angle)[1]
          assert(push>0,label+' reverse thrust')
          forward=Math.min(forward,push)
        }
        if(type==='glide'&&Math.abs(state.fold-camLimit)<.00001)
          assert(work(type,state,hit).direct>0,label+' stuck at the slide stop')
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
    'first, least drive',num(rows[at].drive),num(least),'min steering moment',num(minTurn),'least forward thrust',num(forward))
  return {at,poses}
}
const args=process.argv.slice(2)
const write=args.includes('--write')
const file=new URL('../../docs/objects/three-reaches.json',import.meta.url)
const saved=args.includes('--verify')?JSON.parse(fs.readFileSync(file)) : null
const r3File=new URL('../../docs/objects/glide-r3-pull.json',import.meta.url)
const recordR3=args.includes('--write-r3')
if(recordR3)assert(args.includes('--r3')&&!saved&&!args.includes('--quick')&&!write)
if(saved&&args.includes('--r3'))saved.glide.pull=JSON.parse(fs.readFileSync(r3File))
if(saved)assert(!write&&!args.includes('--quick'),'verify the full-resolution replay without writing')
const serial=data=>JSON.stringify(data,(key,x)=>typeof x==='number'?+x.toFixed(8):x)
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
      if(saved)assert.deepEqual(JSON.parse(serial(data)),saved[type][name],type+' '+name+' changed in playback')
      result[type][name]=data
    }catch(e){
      console.error(type,name,e.stack)
      process.exitCode=1
    }
  }
}
if(!process.exitCode&&write){
  assert(!args.includes('--quick')&&!picks.length,'write the entire checked set')
  fs.writeFileSync(file,serial(result)+'\n')
}
if(!process.exitCode&&recordR3){
  const next=JSON.parse(serial(result.glide.pull))
  const original=JSON.parse(fs.readFileSync(file)).glide.pull
  for(const [i,p] of next.poses.entries()){
    if(i<=69)continue
    original.poses[i].thumb=p.thumb
    if(i===80){
      const thumb=p.pads.find(c=>c.finger==='thumb')
      assert.equal(thumb.point[0],-40.30)
      Object.assign(original.poses[i].pads.find(c=>c.finger==='thumb'),thumb)
    }
  }
  assert.deepEqual(next,original,'Only the late thumb approach should change')
  fs.writeFileSync(r3File,serial(next)+'\n')
}
