// Sweep the same rigid poses shown on Pages. Keep the two hand surfaces
// separate. Neither models deformation, effort, comfort or support force.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {unpack,subtract,dot} from '../../docs/objects/solids.mjs'
import {flesh,forearm,landmarks} from '../../docs/objects/palm.mjs'
import {support,readScreen,raise,drive,missed,take,locate} from '../../docs/objects/pixel-use.mjs'
import {contacts,join} from '../../examples/fit/contact.mjs'
import {inspectSurface,selfClear,encloses,crossings,between} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/pixel-grip.json',import.meta.url)
const scene=unpack(JSON.parse(fs.readFileSync(file)))
const {min}=Math
const phone=join(['case','guard','phone','rim','veil'].map(name=>scene[name]))
const objects={phone:inspectSurface(phone)}
for (const name of ['dial','hub','carrier','hoop']) objects[name]=inspectSurface(scene[name])

// Map the hand to the part. Turn the axes of the nail ellipsoids too.
function local(move) {
  const centre=move([0,0,0])
  const columns=[[1,0,0],[0,1,0],[0,0,1]].map(v=>subtract(move(v),centre))
  const direction=v=>columns.map(c=>dot(c,v))
  const point=p=>direction(subtract(p,centre))
  return {
    point,
    shape:s=>s.c ? {...s,c:point(s.c),R:s.R.map(direction)} : {...s,a:point(s.a),b:point(s.b)}
  }
}
function atPart(mesh,h,state,name) {
  const index=objects[name]
  const {point,shape}=local(locate(state,name))
  const skin={points:mesh.points.map(point),faces:mesh.faces}
  const touch=index.against(skin)
  const shapes=h.shapes.map(shape)
  const gaps=shapes.map(s=>index.bound(s,.5))
  return {index,skin,touch,shapes,gaps}
}

let other=Infinity,self=Infinity,gap=Infinity,checked=0
const poses=new Set()
function anatomy(h,mesh) {
  // World transforms leave skin folds and self distances invariant.
  const d=min(...selfClear(h))
  assert(d>=0,'self bound '+d)
  self=min(self,d)
  const shape=flesh(h)
  assert.equal(crossings(mesh).length,0,'self crossing')
  for(const s of landmarks(h)) assert(encloses(shape,s.point),'exposed '+s.name)
}
function clear(label,h,mesh,state,names) {
  for (const name of names) {
    const {touch,gaps}=atPart(mesh,h,state,name)
    assert.equal(touch.length,0,label+' crosses '+name+' near '+touch[0]?.point)
    const d=min(...gaps)
    assert(d>=0,label+' '+name+' vs '+h.shapes[gaps.indexOf(d)].name+' '+d)
    gap=min(gap,d)
  }
}
const lower=support(),palm=forearm(lower,184),left=inspectSurface(palm)
anatomy(lower,palm)
clear('palm',lower,palm,{},['phone'])
function check(label,state) {
  const {right:h}=state
  const mesh=forearm(h,184)
  // For each family below the joints stay fixed. Only the hand frame changes.
  const key=label.split(' ')[0]
  if(!poses.has(key)) {
    anatomy(h,mesh)
    poses.add(key)
  }
  clear(label,h,mesh,state,Object.keys(objects))
  if (state.left) {
    const d=between(h,lower)
    assert(d>=0,label+' hands '+d)
    other=min(other,d)
    assert.equal(left.against(mesh).length,0,label+' skins cross')
    clear('palm '+label,lower,palm,state,['dial','hub','carrier','hoop'])
  }
  checked++
}

const bad=missed()
const nail=atPart(forearm(bad.right),bad.right,bad,'dial')
assert.equal(nail.touch.length,0)
// This is a signed ellipsoid bound. The missed contact matters, not
// the size of the old overlap before the release face was lowered.
assert(nail.gaps[11]<0,'early wrist pose should catch the hidden nail')
const first=support(true)
const old=forearm(first,184)
anatomy(first,old)
clear('offset',first,old,{},['phone','dial','hub','carrier','hoop'])

const start=raise(0)
const edge=atPart(forearm(start.right),start.right,start,'phone')
const outside=atPart(forearm(start.right),start.right,start,'hoop')
const wide=outside.index.near(outside.shapes[11]).gap
assert(wide< -4 && outside.gaps[11]>0)
console.log('Ball at folded loop, capped nail lower bound',wide,outside.gaps[11])
const warning=edge.index.near(edge.shapes[11]).gap
console.log('Nail behind clear skin, bound',nail.gaps[11])
console.log('Ball at case, nail lower bound',warning,edge.gaps[11])
assert(warning<-.45 && edge.gaps[11]>0)
check('read',readScreen())
const reflected=readScreen(true)
check('mirror',{angle:reflected.angle,right:reflected.left})
for(const h of [readScreen().right,reflected.left]){
  const region=([x,y,z])=>Math.abs(x)<40&&Math.abs(y)<37&&Math.abs(z)<12
  for(const name of ['hub','dial']){
    const patches=contacts(forearm(h,184),objects[name].near,
      {distance:3,resolution:7,spacing:.9,region})
    const gap=Math.min(...patches.map(p=>p[2]))
    console.log('Reading pose',h.side,name,'nearest sampled skin, mm',gap)
    if(name==='hub')assert(gap>=0&&gap<.5)
    else assert(gap>1,'moving rim too near a resting finger')
  }
}
for(let d=15;d>0;d-=3) check('scoop approach '+d,raise(0,d))
for(let a=0;a<87.59;a+=2.5) check('scoop '+a,raise(a))
check('scoop raised',raise(87.59))
for(const flip of [false,true]) {
  const key=flip?'close ':'open ',at=flip?40:0
  for(let z=20;z>0;z-=2) check(key+'approach '+z,drive(at,flip,0,z))
  for(let i=0;i<5;i++) check(key+'press '+i,drive(at,flip,i/5))
  for(let a=0;a<=40;a+=2) check(key+a,drive(a,flip))
}
for(let y=36;y>=0;y-=1) check('hook '+y,take(y))
for(let z=.5;z<=18;z+=.5) check('hook lift '+z,take(0,z))
console.log('Poses and bounds, mm (object capped at .5)',{checked,other,self,gap})
