// Screen the actual review positions. Run with Node from any directory.
// Use the stationary shell and lid frames to avoid rebuilding a triangle tree
// at each degree. No result here establishes purchase, comfort or spring load.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {endSection} from '../../docs/objects/sunglasses.mjs'
import {open,take,swing} from '../../docs/objects/sunglasses-hands.mjs'
import {flesh,forearm,landmarks} from '../../docs/objects/palm.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {join} from '../../examples/fit/contact.mjs'
import {inspectSurface,selfClear,encloses,crossings,between} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/sunglasses-shell.json',import.meta.url)
const {base,lid,liner}=unpack(JSON.parse(fs.readFileSync(file)))
const map=(mesh,move)=>({points:mesh.points.map(move),faces:mesh.faces})
const frame=join(rested().map(a=>a.mesh))
const deck=join([base,liner])
const roof=join([lid,map(liner,([x,y,z])=>[-x,y,69-z])])
const fixed=inspectSurface(deck),moving=inspectSurface(roof),item=inspectSurface(frame)
const {lower}=open(0)
const leftSkin=forearm(lower,215),left=inspectSurface(leftSkin)
const inverse=deg=>{
  const turn=swing(-deg,0)
  return ([x,y,z])=>turn([x,y,z-.24*Math.min(1,deg/80)])
}
const {min}=Math
let self=Infinity,other=Infinity,gap=Infinity,sites=0
function anatomy(label,h,surface) {
  assert.equal(crossings(surface).length,0,label+' self crossing')
  const m=flesh(h)
  for(const l of landmarks(h)) {
    assert(encloses(m,l.point),label+' exposed '+l.name)
    sites++
  }
  const d=min(...selfClear(h))
  assert(d>=0,label+' finger bound '+d)
  self=min(self,d)
}
function screen(label,index,surface,h,into) {
  const touched=index.against(into?map(surface,into):surface)
  assert.equal(touched.length,0,label+' crossing at '+touched[0]?.point)
  for(const s of h.shapes) {
    // The local test uses a sphere around each nail ellipsoid.
    const bound=!into?s:s.c?{...s,c:into(s.c)}:{...s,a:into(s.a),b:into(s.b)}
    const d=index.near(bound,.5).gap
    assert(d>=0,label+' check '+s.name+' bound '+d)
    gap=min(gap,d)
  }
}
function pair(label,h) {
  const surface=forearm(h,215)
  anatomy(label,h,surface)
  const d=between(h,lower)
  other=min(other,d)
  assert(d>=0,label+' other hand bound')
  assert.equal(left.against(surface).length,0,label+' hands cross')
  screen(label+' base',fixed,surface,h)
  return surface
}

// Control. The hand around the end is clear when shut, then runs into
// the back. Compare the indexed intersection with the original routine.
for(const deg of [0,1]){
  const h=open(deg,true).upper
  const right=forearm(h,215)
  const cuts=fixed.against(right)
  const ids=list=>list.map(x=>[x.i,x.j]).sort(([i,j],[k,l])=>i-k||j-l)
  assert.deepEqual(ids(cuts),ids(crossings(right,deck)))
  assert.equal(cuts.length>0,deg===1)
  assert.deepEqual(new Set(cuts.map(c=>c.i)),new Set(deg?[179,180,286,314]:[]))
  if(!deg) {
    pair('end',h)
    screen('end lid',moving,right,h)
    screen('end glasses',item,right,h)
  } else console.log('Finger around the end, 1°',cuts.length,'crossings near',cuts[0].point.map(Math.round))
}

// The whole grip hides two crossing fingers. The cut in the review
// shows the lower one, with a much larger conflict if the grip stays fixed.
for(const [deg,expected] of [[0,.29],[1,-.20],[6,-2.57],[8,-3.50]]){
  const {gap}=endSection({base,lid},deg)
  assert(Math.abs(gap-expected)<.025,'little finger at '+deg+'° '+gap)
}
anatomy('lower',lower,leftSkin)
screen('lower',fixed,leftSkin,lower)
screen('lower frame',item,leftSkin,lower)
for(let at=-26;at<=117;at++){
  const {upper,deg}=open(at)
  const label='open '+at,skin=pair(label,upper)
  screen(label+' lid',moving,skin,upper,inverse(deg))
  screen(label+' frame',item,skin,upper)
  if(at===deg)screen(label+' support',moving,leftSkin,lower,inverse(deg))
}
console.log('Approach, guide to 87° and let go. 144 positions clear.')

const flat=inspectSurface(map(roof,swing(87)))
for(let at=-42;at<=68;at++){
  const {upper,lift}=take(at)
  const label='take '+at,skin=pair(label,upper)
  const down=([x,y,z])=>[x,y,z-lift]
  screen(label+' lid',flat,skin,upper)
  screen(label+' frame',item,skin,upper,down)
  if(at>=0) {
    screen(label+' supporting hand',item,leftSkin,lower,down)
    const raised=map(frame,([x,y,z])=>[x,y,z+lift])
    // Allow contact with the floor at rest.
    if(lift)assert.equal(fixed.against(raised).length,0,label+' case')
    assert.equal(flat.against(raised).length,0,label+' roof')
  }
}
console.log('Approach, pinch and lift. 111 positions clear.')
console.log('Closest bounds, mm (object capped at .5)',{self,other,gap},'enclosed site tests',sites)
