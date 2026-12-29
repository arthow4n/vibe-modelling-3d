// Checks on the product itself, independent of how the hand is fitted.
// Inspect the actual moving surfaces, including deformation at the stops.
import assert from 'node:assert/strict'
import {travel,wrapAt,slideAt} from '../../docs/objects/sunglasses-motion.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {subtract} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {join} from '../../examples/fit/contact.mjs'
import {world} from '../../examples/fit/trace.mjs'

const {abs,hypot}=Math
const close=(a,b)=>abs(a-b)<1.e-5
const distance=(p,q)=>hypot(...subtract(p,q))

// The two opposed faces of each tip touch the cam crests and then the open
// stop. Accept only the common planes there, never contact with a hand.
function touch([x,y,z],t){
  if(z<30.59999||z>34.21||abs(x)<82.44||abs(x)>83.76)return false
  if(close(t,travel)&&close(y,44.4))return true
  if(z>33.05001)return false
  if(t>1&&t<7&&close(abs(x),83.75)&&y>=-43.5&&y<=-43)return true
  return t>82&&t<89&&close(abs(x),83.15)&&y>=38.79&&y<=39.1
}

function clear(index,surface,label,allow=()=>false){
  const hit=index.against(surface).find(c=>!allow(c.point))
  assert(!hit,label+' crossing '+hit?.point)
}

function seat(cup,frame){
  const floor=inspectSurface(cup)
  const feet=[]
  for(const {mesh,name} of frame){
    const p=mesh.points.reduce((low,a)=>a[2]<low[2]?a:low)
    if(close(p[2],4.8)){
      const hit=floor.near({a:p,b:p,r:0},.1)
      assert(close(hit.gap,0)&&hit.n[2]>.99,name+' needs the liner under it')
      feet.push(name)
    }
    assert(p[2]>=4.8-1.e-6,name+' below the liner')
  }
  assert.deepEqual(feet.sort(),['arm','rim','rim'])
}

// Follow the material on both sides of each junction. The two bands
// bend. The ribbed pad and shield pairs move as two rigid groups.
// The loop can widen locally, away from its upper corners.
function connections(closed){
  const seam=[]
  const index=(name,p)=>{
    const i=world(closed,name).points.findIndex(q=>distance(p,q)<1.e-5)
    assert(i>=0,'Missing '+name+' seam at '+p)
    return i
  }
  for(const x of [-77.5,77.5]){
    for(const [a,b,y,z] of [['anchor','rear bend',42.2,57.8],
        ['rear bend','pad',35,65],['pad','front bend',-35,65],
        ['front bend','loop',-42.2,57.8]]){
      const p=[x,y,z]
      seam.push([a,index(a,p),b,index(b,p)])
    }
  }
  return mesh=>{
    for(const [a,i,b,j] of seam)
      assert(distance(mesh(a).points[i],mesh(b).points[j])<1.e-5,a+' detached from '+b)
    for(const [base,shield] of [['pad','roof'],['loop','visor']]){
      const rest=world(closed,shield).points,now=mesh(shield).points
      // Widely spaced points on the plate and on its backing.
      const support=world(closed,base).points
      for(const [i,p] of support.entries()){
        if(abs(p[0])<77||base==='loop'&&p[2]<32)continue
        for(const j of [0,Math.floor(rest.length/3),Math.floor(rest.length*2/3),rest.length-1]){
          assert(close(distance(p,rest[j]),distance(mesh(base).points[i],now[j])),
            shield+' moved off '+base)
        }
      }
    }
  }
}

function translated(name,rest,mesh,axis,by,include=()=>true){
  assert(rest.points.length===mesh.points.length,name+' changed point count')
  for(const [i,p] of rest.points.entries()){
    if(!include(p))continue
    for(let j=0;j<3;j++)
      assert(close(mesh.points[i][j]-p[j],j===axis?by:0),name+' left its path')
  }
}

export function interfaces(m,kind){
  const slide=kind==='slide',closed=(slide?slideAt:wrapAt)(m,0)
  const bottom=inspectSurface(join([m.cup,m.well||m.cradle]))
  const frame=rested()
  seat(m.cup,frame)
  const names=[...new Set(frame.map(p=>p.name))]
  const rest=Object.fromEntries(names.map(name=>[name,world(frame,name)]))
  const item=inspectSurface(join(Object.values(rest)))
  const links=slide?null:connections(closed)
  const cover=closed.slice(2).map(p=>p.name)
  const checked=new Set()
  let open
  return function check({bodies},t,lift=0){
    const mesh=name=>world(bodies,name)
    // All pieces of the folded example must travel together. Before
    // pickup and at release each returns to the measured three-point seat.
    for(const name of names)translated(name,rest[name],mesh(name),2,lift)
    if(slide){
      translated('pad',m.pad,mesh('pad'),1,t)
      translated('roof',m.cap,mesh('roof'),1,t,p=>p[2]>=56)
    }else links(mesh)
    const key=t+'/'+lift
    if(checked.has(key))return
    checked.add(key)
    const top=join(cover.map(mesh))
    clear(bottom,top,'cover at '+t,p=>slide&&touch(p,t))
    if(lift===0)clear(item,top,'glasses at '+t)
    if(t===(slide?travel:1)){
      open??=inspectSurface(top)
      if(lift){
        const up=join(names.map(mesh))
        clear(bottom,up,'raised frame against case')
        clear(open,up,'raised frame against cover')
      }
    }else assert(!lift,'frame moved with cover in the way')
  }
}
