// The same full-surface and capsule checks as the earlier Pixel design.
// Assumed postures in free space. A gap does not predict comfort or grip.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {unpack,subtract,dot} from '../../docs/objects/solids.mjs'
import {forearm,flesh,landmarks} from '../../docs/objects/palm.mjs'
import {lenses,frame} from '../../docs/objects/pixel-lens.mjs'
import {map,pickup,last,reading,locate} from '../../docs/objects/pocket-use.mjs'
import {inspectSurface,selfClear,encloses,crossings} from '../../examples/fit/hand-clearance.mjs'
import {join} from '../../examples/fit/contact.mjs'

const file=new URL('../../docs/objects/pixel-pocket.json',import.meta.url)
const meshes=unpack(JSON.parse(fs.readFileSync(file)))
const body=['shell','guard','phone','sheet'].map(n=>map(meshes[n],locate({},n)))
const objects={phone:inspectSurface(join(body))}
for(const name of ['disk','band','pin','rocker','axle'])objects[name]=inspectSurface(meshes[name])

// Test skin and the oriented primitives, including nail ellipsoids,
// in each part's local frame. Keep the screen hand-free in pickup.
function local(move){
  const origin=move([0,0,0])
  const axes=[[1,0,0],[0,1,0],[0,0,1]].map(v=>subtract(move(v),origin))
  const direction=v=>axes.map(a=>dot(a,v))
  const point=v=>direction(subtract(v,origin))
  const shape=s=>s.c?{...s,c:point(s.c),R:s.R.map(direction)}:{...s,a:point(s.a),b:point(s.b)}
  return {point,shape}
}
function check(label,state,anatomy=true){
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
    for(const s of h.shapes){
      const clearance=index.bound(shape(s),.5)
      assert(clearance>=0,label+' · '+name+' · '+s.name+' · '+clearance)
      gap=Math.min(gap,clearance)
    }
  }
  return gap
}

for(const [direction,raised] of [[0,false],[0,true],[22,false],[-10,true]]){
  let least=Infinity
  for(let i=0;i<=last;i++){
    const pose=pickup(i,direction,raised)
    const gap=check('Pickup '+[direction,raised,i],pose,direction===0)
    least=Math.min(least,gap)
  }
  console.log('Pickup',direction,'partly open',raised,'samples',last+1,'least bound',least)
}
for(const mirror of [false,true]){
  for(let i=0;i<=10;i++){
    const pose=reading(mirror,i/10)
    const gap=check('Screen '+pose.grip.side+' '+i,pose,i===0)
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
