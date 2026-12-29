import assert from 'node:assert/strict'
import fs from 'node:fs'
import test from 'node:test'
import {open} from '../docs/objects/sunglasses-hands.mjs'
import {angles,prepare,roll,wrapAt} from '../docs/objects/sunglasses-motion.mjs'
import {flexor,euler,rotate,product,add,apply} from '../docs/objects/myohand.mjs'
import {forearm} from '../docs/objects/palm.mjs'
import {subtract} from '../docs/objects/solids.mjs'
import {fixedSurface,inspectSurface,surfaceFor,selfClear} from '../examples/fit/hand-clearance.mjs'
import {witness,pad,follow} from '../examples/fit/action.mjs'
import {grasp,scenes,stroke,unpack} from '../docs/objects/dental-cup.mjs'
import {checkUse} from '../model/dental_cup/action.mjs'

const asset=file=>JSON.parse(fs.readFileSync(new URL('../docs/objects/'+file+'.json',import.meta.url)))
const triangle=(...points)=>({points,faces:[[0,1,2]]})
const shift=(mesh,v)=>({...mesh,points:mesh.points.map(p=>p.map((x,j)=>x+v[j]))})
const near=(x,y)=>assert(Math.abs(x-y)<1e-6,x+' != '+y)

test('closest points include edges, parallel faces, crossings and a real miss',()=>{
  const slab=triangle([-3,0,0],[3,0,0],[0,-3,0])
  const surface=inspectSurface(slab)
  // Closest on the interiors of both edges. Every vertex is farther away.
  const skew=triangle([0,-3,2],[0,3,2],[0,3,5])
  near(surface.closest(skew).gap,2)
  assert.equal(surface.closest(skew,1.99),null)
  near(surface.closest(shift(slab,[1,1,.273])).gap,.273)
  near(surface.closest(shift(skew,[0,0,-2.5])).gap,0)
  assert.throws(()=>surface.closest(skew,0))
  assert.throws(()=>surfaceFor(skew,surface),/different mesh/)
  fixedSurface(slab)
  assert.equal(surfaceFor(slab),surfaceFor(slab))
  assert.throws(()=>{slab.points[0][0]=42},TypeError)
})

test('coincidence along a sliding face cannot carry an object by a stationary finger',()=>{
  const object=triangle([-10,-10,0],[10,-10,0],[0,10,0])
  const skin=triangle([0,0,.03],[-1,0,2],[1,0,2])
  function state(d,e){
    const a=shift(skin,d),b=shift(object,e)
    const w=inspectSurface(b).closest(a,.1)
    near(w.gap,.03)
    return {object:b,skin:a,hit:{...w,face:a.faces[0],owner:'index',into:[0,0,-1]}}
  }
  const zero=[0,0,0],up=[0,0,1],down=[0,0,-1],slide=[1,0,0]
  const a=state(zero,zero),held={travelError:1e-6},pushed={...held,drive:.8}
  near(follow('press',a,state(down,down),pushed).advance,1)
  near(follow('carry',a,state(slide,slide),held).error,0)
  assert.throws(()=>follow('ghost',a,state(zero,slide),held),/relative travel/)
  assert.throws(()=>follow('pull',a,state(up,up),pushed),/missing push/)
  assert.throws(()=>follow('disappears',a,null,held),/no common owner/)
  assert.throws(()=>follow('switch',a,{...a,hit:{...a.hit,owner:'thumb'}},held),/no common owner/)
})

// Reproduce the two transforms from 5d5b4f5 using the original hinged-case
// grip. No stored verdict, screenshot inference or dependency on the fix.
function place(h,R,t){
  const vector=v=>apply(R,v),move=v=>add(t,vector(v))
  const shapes=h.shapes.map(s=>s.a?{...s,a:move(s.a),b:move(s.b)}:
    {...s,c:move(s.c),R:product(R,s.R)})
  return {side:h.side,shapes,P:h.P.map(move),M:h.M.map(r=>product(R,r)),
          J:h.J.map(j=>({axis:vector(j.axis),pos:move(j.pos)}))}
}

function rejected(opening){
  const t=.07+.33*(46-32)/(55-32)
  const [a,b]=angles(t)
  assert.equal(Math.round(b),47)
  const R=euler((opening?[88.8371062,-38.7660331,29.9345156]:
    [121.0141492,.87039661,21.5598624]).map(x=>x*Math.PI/180))
  const rot=product(rotate([1,0,0],(a+b-180)*Math.PI/180),R)
  const p=roll(a,b).flap(opening?[-24.35494448,2.26930387,17.23036506]:
    [-46.0288501,-64.5450793,53.48390545])
  const h=place(open(opening?24:16).local,rot,p),skin=forearm(h,215)
  const parts=wrapAt(prepare(asset('sunglasses-wrap')),t)
  const part=name=>inspectSurface(parts.find(p=>p.name===name).mesh)
  const loop=part('loop')
  assert(Math.min(...selfClear(h))>0)
  assert.equal(loop.against(skin).length,0)
  return {h,skin,loop,part}
}
const rule={gap:.3,palmar:1,alignment:.3,region:()=>true}

test('old wrap clears and catches the bar but cannot demonstrate an opposed grip',()=>{
  const {h,skin,loop,part}=rejected(true)
  const thumb=witness(h,skin,'thumb',loop,1)
  assert(thumb.gap>.13&&thumb.gap<.15)
  pad('old thumb',thumb,rule)
  const index=witness(h,skin,'index',part('visor'),6)
  assert(index.gap>4.9&&index.gap<5)
  assert.throws(()=>pad('old guide',index,rule),/missing contact/)
  assert(Math.hypot(...subtract(flexor(h,0).b,flexor(h,1).b))>100)
})

test('old wrap press comes very close on the nail side',()=>{
  const {h,skin,loop}=rejected(false)
  const hit=witness(h,skin,'thumb',loop,1)
  assert(hit.gap<.2&&hit.palmar< -14&&hit.alignment<-.59)
  assert.throws(()=>pad('old press',hit,rule),/wrong side/)
})

const build=scenes(unpack(asset('dental-cup')))
test('lose one intermediate thumb press in the actual dental scene',()=>{
  const {press,lift,approach}=stroke(6)
  const h=grasp(press,lift,approach)[0]
  const skin=forearm(h,225)
  const leaf=build('open',6).parts.find(p=>p.name==='thumb release').mesh
  const gap=witness(h,skin,'thumb',inspectSurface(leaf),1).gap
  assert(gap<.03)
  const ghost=shift(skin,[0,-5,0])
  assert.equal(inspectSurface(leaf).against(ghost).length,0)
  assert.throws(()=>checkUse((step,at)=>{
    const scene=build(step,at)
    if(step==='open'&&at===6)scene.parts.find(p=>p.name==='cup hand').mesh=ghost
    return scene
  }),/thumb release at 6 thumb missing contact/)
})
