// Separate from pickup. Compare the earlier reading posture against
// Arc with the same WebXR skin and the independent MyoSim envelopes.
// The phone is supported, the wrist is a boundary and no grip is loaded.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {add} from '../../docs/objects/myohand.mjs'
import {raster} from '../../docs/objects/orbit.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {frame,lenses} from '../../docs/objects/pixel-lens.mjs'
import {subtract} from '../../docs/objects/solids.mjs'
import {grip} from '../../docs/objects/three-hold.mjs'
import {turn,centre} from '../../docs/objects/three-model.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {intact} from '../pixel_three/audit.mjs'
import {review,data,digit} from './engage.mjs'

const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const scene=review.pose({page:'lift',at:105}).parts.map(p=>({...p,
  index:inspectSurface(p.mesh),moving:['rotor','ring'].includes(p.key)}))
const ref=[0,data.bearing,0]
const yaw=(p,a)=>add(ref,turn(subtract(p,ref),a))

function field(mesh){
  // The earlier camera study's crop, 1.5 mm behind the nominal face.
  for(const lens of Object.values(lenses))
    assert.equal(frame(mesh,{...lens,z:2.5}).paths.length,0)
}

function still(file,parts,eye){
  const w=590,h=590
  const pixels=raster(parts,2*w,2*h,eye,{target:[0,-15,2],span:230})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','90',
    'model/pixel_arc/notes/'+file+'.webp'],{input:pixels})
}

function inspect(left,at,adjust=true){
  // Keep the original right / reflected left forearm and use the same
  // changing thumb angle. Try moving the hand out by 2 mm at its wrist.
  const tweak=adjust?{4:.01,7:-.012}:{}
  const {state:{angle},handPose:h}=grip('glide',at/32,left,tweak)
  const offset=adjust?turn([left?2:-2,-.4,-.05],left?at:-at):[0,0,0]
  const toPart=p=>add(ref,add(subtract(p,centre('glide')),offset))
  const outer=forearm(h,144)
  intact(h,outer,'Reading '+h.side+' '+at,true)
  const skin=map(outer,toPart)
  const surface=inspectSurface(skin)
  const items=[]
  const hits=[]
  let least=1
  for(const {key,index,moving,mesh,color} of scene){
    const inverse=p=>moving?yaw(toPart(p),-angle):toPart(p)
    const dir=p=>moving?turn(p,-angle):p
    const placed=moving?map(mesh,p=>yaw(p,angle)):mesh
    items.push({mesh:placed,color})
    const hand=moving?map(outer,inverse):skin
    if(index.against(hand).length)hits.push(key)
    assert(!index.inside(hand.points[0])&&!surface.inside(placed.points[0]))
    for(const s of h.shapes){
      const shape=s.a?{...s,a:inverse(s.a),b:inverse(s.b)}:
        {...s,c:inverse(s.c),R:s.R.map(dir)}
      least=Math.min(least,index.bound(shape,1))
    }
  }
  if(!adjust)return {least,hits}
  assert.deepEqual(hits,[])
  assert(least>0,'Anatomy hits material')
  field(skin)
  const tip=toPart(h.shapes[5].b)
  const screen=-8.5-tip[2]-h.shapes[5].r
  const result={least,screen,tip}
  if(at===0||at===32){
    const bow=items[scene.findIndex(p=>p.key==='ring')]
    const gap=inspectSurface(bow.mesh).closest(digit(skin,'middle'),6)?.gap
    assert(gap>0&&gap<6)
    Object.assign(result,{gap})
    if(process.argv.includes('--images')&&(!left&&at===0||left&&at===32)){
      items.push({mesh:skin,color:'#c79274'})
      still(left?'front':'reading',items,left?[.51,-.25,-1]:[.7,-.26,1])
    }
  }
  return result
}

const rejected=inspect(false,32,false)
assert(rejected.least<0&&rejected.hits.includes('sleeve'))
const cases={}
for(const left of [false,true]){
  const rows=Array.from({length:33},(_,i)=>inspect(left,i))
  cases[left?'left':'right']={
    least:Math.min(...rows.map(p=>p.least)),
    screen:Math.min(...rows.map(p=>p.screen)),
    ends:[rows[0],rows.at(-1)]
  }
}
// Each triangle of each print against both crops. Include all the
// normal manual lift settings at ten-degree swivel intervals.
for(const p of scene){
  if(p.key==='rotor')for(let t=0;t<360;t+=10)field(map(p.mesh,q=>yaw(q,t)))
  if(!p.moving&&p.key!=='dummy')field(p.mesh)
}
for(let a=0;a<=130;a++){
  const mesh=review.raised(a)
  for(let t=0;t<360;t+=10)field(map(mesh,p=>yaw(p,t)))
}
console.log(JSON.stringify({rejected,cases},null,2))
