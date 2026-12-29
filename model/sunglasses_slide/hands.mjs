// Both variants. Run node model/sunglasses_slide/hands.mjs [slide|wrap].
// position() also supplies the page. Screen the full 0..100 range of each
// slider. Putting the glasses back uses exactly the pickup samples reversed.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {prepare,slideAt,wrapAt,travel,map} from '../../docs/objects/sunglasses-motion.mjs'
import {position} from '../../docs/objects/sunglasses-use.mjs'
import {support} from '../../docs/objects/sunglasses-grips.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {forearm,flesh,landmarks} from '../../docs/objects/palm.mjs'
import {inspectSurface,selfClear,encloses,crossings,between} from '../../examples/fit/hand-clearance.mjs'
import {join} from '../../examples/fit/contact.mjs'

const {min,abs}=Math
const frame=join(rested().map(p=>p.mesh))
const place=({mesh,shift})=>shift?map(mesh,p=>p.map((x,i)=>x+shift[i])):mesh
const close=(a,b)=>abs(a-b)<1.e-5

// The two opposed faces of each tip touch the cam crests and then the open
// stop. Accept only the common planes there, never contact with a hand.
function touch([x,y,z],t){
  if(z<30.59999||z>34.21||abs(x)<82.44||abs(x)>83.76)return false
  if(close(t,travel)&&close(y,44.4))return true
  if(z>33.05001)return false
  if(t>1&&t<7&&close(abs(x),83.75)&&y>=-43.5&&y<=-43)return true
  return t>82&&t<89&&close(abs(x),83.15)&&y>=38.79&&y<=39.1
}

function clear(index,surface,label,allow=()=>false) {
  const hit=index.against(surface).find(c=>!allow(c.point))
  assert(!hit,label+' crossing '+hit?.point)
}

function check(kind) {
  const m=prepare(JSON.parse(fs.readFileSync(new URL(
    '../../docs/objects/sunglasses-'+kind+'.json',import.meta.url))))
  const slide=kind==='slide',motion=slide?slideAt:wrapAt,end=slide?travel:1
  const bottom=inspectSurface(join([m.cup,m.well||m.cradle]))
  const item=inspectSurface(frame)
  const left=support(kind),under=forearm(left,215),holding=inspectSurface(under)
  let self=Infinity,other=Infinity,gap=Infinity,sites=0
  function screen(index,h,skin,label) {
    clear(index,skin,label)
    for(const s of h.shapes) {
      const d=index.bound(s,.5)
      assert(d>=0,label+' '+s.name+' bound '+d)
      gap=min(gap,d)
    }
  }
  function geometry(h,skin) {
    assert.equal(crossings(skin).length,0,'self crossing')
    const body=flesh(h)
    for(const l of landmarks(h)) {
      assert(encloses(body,l.point),l.name+' outside hand')
      sites++
    }
    const d=min(...selfClear(h))
    assert(d>=0,'finger pair '+d)
    self=min(self,d)
  }
  function right(h,top,label,pose) {
    const skin=forearm(h,215)
    // Only the pinch changes finger joint angles. Rigid transforms
    // preserve landmark enclosure and internal clearances.
    if(pose)geometry(h,skin)
    const d=between(h,left)
    assert(d>=0,label+' hands '+d)
    other=min(other,d)
    clear(holding,skin,label+' hands')
    screen(bottom,h,skin,label+' body')
    screen(top,h,skin,label+' roof')
    return skin
  }
  function roof(t) {
    const mesh=join(motion(m,t).slice(2).map(place))
    clear(bottom,mesh,'bottom '+t,p=>slide&&touch(p,t))
    clear(item,mesh,'glasses '+t)
    const index=inspectSurface(mesh)
    screen(index,left,under,'support '+t)
    return index
  }
  geometry(left,under)
  screen(bottom,left,under,'support')
  screen(item,left,under,'support')
  let last,top
  for(let at=0;at<=100;at++){
    const a=position(kind,'open',at),b=position(kind,'close',100-at)
    assert.equal(a.t,b.t)
    if(a.t!==last)top=roof(last=a.t)
    for(const [name,h] of [['open',a.right],['close',b.right]]){
      if(!h)continue
      const label=name+' '+at
      const skin=right(h,top,label,at===0)
      screen(item,h,skin,label+' frame')
    }
  }
  assert.equal(last,end)
  console.log(kind,'open and close, 101 positions each')
  for(let at=0;at<=100;at++){
    const {right:h,lift}=position(kind,'take',at)
    assert.deepEqual(position(kind,'return',100-at),position(kind,'take',at))
    const label='take '+at
    const skin=right(h,top,label,at>=28&&at<=40)
    const up=map(frame,([x,y,z])=>[x,y,z+lift])
    if(lift)clear(bottom,up,label+' case') // seated frame touches the floor
    clear(top,up,label+' roof')
    const raised=lift?inspectSurface(up):item
    screen(raised,h,skin,label+' frame')
    if(lift)screen(raised,left,under,label+' support')
  }
  console.log(kind,'take and return, 101 paired positions. Enclosed sites',sites)
  console.log('Minimum bounds in mm. Object gap capped at .5',{self,other,gap})
}

for(const kind of process.argv.length>2?process.argv.slice(2):['slide','wrap']){
  assert(['slide','wrap'].includes(kind))
  check(kind)
}
