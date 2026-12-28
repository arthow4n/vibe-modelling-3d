// Independent triangle checks. All pickup contacts must be on the visible skin.
// Assumed postures in free space. A gap does not predict comfort or grip.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {unpack,subtract,dot,unit} from '../../docs/objects/solids.mjs'
import {forearm,flesh,landmarks} from '../../docs/objects/palm.mjs'
import {lenses,frame} from '../../docs/objects/pixel-lens.mjs'
import {drivenFold,solve,travel} from './motion.mjs'
import {map,pickup,hinge,pivot,reading,locate,reach} from '../../docs/objects/pocket-use.mjs'
import {inspectSurface,selfClear,encloses,crossings} from '../../examples/fit/hand-clearance.mjs'
import {paths} from '../../docs/objects/pocket-motion.mjs'
import {join} from '../../examples/fit/contact.mjs'

const file=new URL('../../docs/objects/pixel-pocket.json',import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file)))
const body=['shell','guard','phone','sheet'].map(n=>map(meshes[n],locate({},n)))
const objects={phone:inspectSurface(join(body))}
for(const name of ['disk','band','pin','rocker','foot'])objects[name]=inspectSurface(meshes[name])

// Use the full posed skin for retrieval. The original, separate capsule
// comparison is retained for the static reading and camera poses only.
function local(move){
  const origin=move([0,0,0])
  const axes=[[1,0,0],[0,1,0],[0,0,1]].map(v=>subtract(move(v),origin))
  const direction=v=>axes.map(a=>dot(a,v))
  const point=v=>direction(subtract(v,origin))
  const shape=s=>s.c?{...s,c:point(s.c),R:s.R.map(direction)}:{...s,a:point(s.a),b:point(s.b)}
  return {point,shape}
}
function check(label,state,anatomy=true,compare=false){
  const h=state.grip, surface=forearm(h,144)
  if(anatomy){
    assert(Math.min(...selfClear(h))>=0,label+' self contact')
    assert(!crossings(surface).length,label+' self crossing')
    const skin=flesh(h)
    for(const l of landmarks(h))assert(encloses(skin,l.point),label+' exposed '+l.name)
  }
  let gap=Infinity
  for(const [name,index] of Object.entries(objects)){
    const {point,shape}=local(locate(state,name))
    const hits=index.against(map(surface,point))
    assert(!hits.length,label+' crosses '+name+' near '+hits[0]?.point)
    if(compare)for(const s of h.shapes){
      const clearance=index.bound(shape(s),.5)
      assert(clearance>=0,label+' · '+name+' · '+s.name+' · '+clearance)
      gap=Math.min(gap,clearance)
    }
  }
  return gap
}

// Search hand edges against CAD triangles. Edge/edge and edge/face
// minima are independent of the projected contact search in motion.mjs.
// Resolve a unit force along the shortest separation into N mm of torque.
function contact(state,name){
  const skin=flesh(state.grip)
  const {point}=local(locate(state,name))
  const v=skin.points.map(point)
  const part=objects[name]
  let best={gap:.02}
  for(const tri of skin.faces){
    for(let i=0;i<3;i++){
      const j=tri[i],k=tri[(i+1)%3]
      if(k<j)continue // Every adjacent triangle supplies the other direction.
      if(v[j][1]>36&&v[k][1]>36)continue
      const hit=part.near({a:v[j],b:v[k],r:0},best.gap)
      if(hit.gap<best.gap)best=hit
    }
  }
  // The closest CAD vertex can lie inside a hand triangle, especially
  // on the rounded leading edge as the hand takes over from the plate.
  const hand=inspectSurface({points:v,faces:skin.faces})
  for(const a of meshes[name].points){
    const hit=hand.near({a,b:a,r:0},best.gap)
    if(hit.gap<best.gap)best={u:hit.v,v:a,gap:hit.gap}
  }
  assert(best.v,name+' lacks a contact within 0.02 mm')
  const rocker=name==='rocker'
  const [,y,z]=subtract(best.v,rocker?pivot:hinge)
  const [,u,w]=unit(subtract(best.v,best.u))
  return {gap:best.gap,arm:(rocker?-1:1)*(y*w-z*u),at:best.v}
}
const short=x=>+x.toFixed(5)
function validate(label,path,touch,makePose,raised=false,anatomy=false){
  let worst=0, input=Infinity, output=Infinity
  let both=0
  for(const [i,row] of path.entries()){
    const pose=makePose(row)
    check(label+' step '+i,pose,anatomy)
    const plate=pose.plateX!==null
    const ring=pose.bandX!==null
    if(row[0]>touch){
      assert.equal(pose.press,0)
      assert.equal(pose.fold,raised?28:0)
      continue
    }
    assert(plate||ring,'unsupported lift at '+i)
    if(plate&&ring)both++
    if(plate){
      const {gap,arm,at}=contact(pose,'rocker')
      worst=Math.max(worst,gap)
      if(i&&path[i-1][2]>pose.press+.0001){
        assert(ring&&arm<0,'plate returned without fingertip pressure across the fulcrum')
      }
      if(!ring){
        if(i===15&&path.length===38)console.log('Frame 16',label,'gap, arm, point',short(gap),short(arm),at.map(short))
        input=Math.min(input,arm)
        assert(arm>0)
      }
    }
    if(ring){
      const {gap,arm}=contact(pose,'band')
      worst=Math.max(worst,gap)
      output=Math.min(output,arm)
      assert(arm>0)
    }
  }
  assert(both>0&&Number.isFinite(input)&&Number.isFinite(output))
  assert(worst<.001)
  console.log(label,path.length,'frames, hand on both',both,
    'largest gap',short(worst),'least opening arms',short(input),short(output))
}
for(const [i,path] of paths.entries()){
  validate('Pickup '+i,path,path[6][0],row=>pickup(row,i),i>=2,i===0)
}
// Pin clearance can let the hinge end rise, reducing the opening angle.
// Hold the plate at its stop and use the same sliding hand. Find the first
// contact with the ring at this lower angle, before any direct lifting.
function transfer(turn,steps,rise){
  const fold=drivenFold(solve(steps[14],turn)[2],rise)
  // Only the band is displaced in this sensitivity check.
  const pose=y=>({angle:180+turn,fold,lift:rise,grip:reach(y,solve(y,turn)[1])})
  const touches=y=>{
    const state=pose(y)
    const {point}=local(locate(state,'band'))
    return objects.band.against(map(flesh(state.grip),point)).length>0
  }
  let lo=20.25,hi=steps[14]
  assert(touches(lo)&&!touches(hi))
  for(let i=0;i<16;++i){
    const y=(lo+hi)/2
    if(touches(y))lo=y
    else hi=y
  }
  const {gap,arm}=contact(pose(hi+.002),'band')
  assert(gap<.004&&arm>0,'wrong side of ring at transfer')
  console.log('Transfer',turn,'° · pin rise',rise,'mm · fold',short(fold),'° · arm',short(arm),'mm')
}
// Re-solve from closed in both directions. Check the spaces between the
// displayed poses too. A skew start must work without steering the wrist.
for(const turn of [-22,0,22]){
  const steps=travel(turn)
  for(const rise of [0,2*(1.11-.875)])transfer(turn,steps,rise)
  const ys=steps.flatMap((y,i)=>i?[(steps[i-1]+y)/2,y]:[y])
  const path=ys.map(y=>solve(y,turn))
  validate('Flat '+turn+'°',path,path[12][0],([y,z,press,fold,plateX,bandX])=>
    ({angle:180+turn,grip:reach(y,z),press,fold,plateX,bandX}))
}
for(const mirror of [false,true]){
  for(let i=0;i<=10;i++){
    const pose=reading(mirror,i/10)
    const gap=check('Screen '+pose.grip.side+' '+i,pose,i===0,true)
    if(i!==0&&i!==10)continue
    const fingertip=pose.grip.shapes[5]
    console.log(i?'Photo':'Read',pose.grip.side,'least bound',gap,'thumb',fingertip.b.map(Math.round),
      'pad from nominal glass',(-11.9-fingertip.b[2]-fingertip.r).toFixed(2))
    for(const lens of Object.values(lenses)){
      const view={...lens,z:-.90}
      const top=[forearm(pose.grip,144),map(meshes.band,locate(pose,'band'))].map(m=>frame(m,view).top)
      console.log(lens.field,'first obstruction · hand, ring (1 clear)',top)
      if(i===10)assert(Math.min(...top)===1)
    }
  }
}
