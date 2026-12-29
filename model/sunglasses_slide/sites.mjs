// Near samples for effort.py. Screen the poses with hands.mjs first.
import fs from 'node:fs'
import {prepare,slideAt,wrapAt,travel,map} from '../../docs/objects/sunglasses-motion.mjs'
import {support,push,close,pickup,peel,press} from '../../docs/objects/sunglasses-grips.mjs'
import {position,product} from '../../docs/objects/sunglasses-use.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {slideCentre} from '../../docs/objects/sunglasses-reaches.mjs'
import {flexor} from '../../docs/objects/myohand.mjs'
import {finger} from '../../examples/fit/action.mjs'
import {meshIndex} from '../../examples/fit/hand-clearance.mjs'
import {inspectPose} from '../../examples/fit/scene.mjs'
import {snapshot} from '../../examples/fit/comparison.mjs'
import {join,contacts,patches} from '../../examples/fit/contact.mjs'
import {dot,cross,subtract} from '../../docs/objects/solids.mjs'

const rim=join(rested().filter(p=>p.name==='rim').map(p=>p.mesh))
const digits=['thumb','index','middle','ring','little']
const data={}
// The previous high thumb against the flare, from slideRest at 0208aaf.
// Same torso, roof, loads and right hand as the low hold.
const high=[1.4766825,.35808811,.3375106,1.25661128,-1.14898142,.25220716,.19207271,
  -.17766806,.78,.17141237,-.24085507,.00000165,.12073451,.74019594,.47199921,
  .09066762,.03092254,.73976866,.27930818,.21149783,-.12584326,.25700853,.00122499,
  .17955,-.2504416,.13337283,.00001176]

// Compare the two left hands in the current scene, at the three loads
// in effort.py. Keep the right hand and all other solids unchanged.
function compare(m) {
  const pictures={}
  for(const [step,at] of [['open',12],['open',87],['close',13]]){
    const {right}=position('slide',step,at)
    const {parts}=product(m,'slide',step,at)
    for(const [name,h] of [['high',reach('l',high,slideCentre)],['low',support('slide')]]){
      const shown=parts.map(p=>p.name==='Support'?{...p,mesh:forearm(h,'elbow')}:p)
      inspectPose(name+' at '+at,shown,{Support:h,'Right hand':right},.26)
      if(at===87){
        const view=(eye,target,span)=>snapshot(shown,{eye,target,span})
        pictures[name+'-grip.webp']=view([-.35,-1,.48],[-18,0,28],355)
        pictures[name+'-under.webp']=view([-1,-.5,-.41],[-49,-4,10],274)
      }
    }
  }
  return pictures
}

// A deliberately restricted budget. Give no credit to a nail or to
// unverified palm pressure. Count only the named distal pads.
function near(h,mesh,names,spacing=.85) {
  const skin=forearm(h,'elbow'),index=meshIndex(mesh)
  return names.flatMap(name=>{
    const {c,n}=flexor(h,digits.indexOf(name))
    return contacts(finger(skin,name),index,{resolution:18,spacing,distance:1.25})
      .filter(([p,u,g])=>dot(u,n)>0&&dot(subtract(p,c),n)>g*dot(u,n))
  })
}

// Sample disjoint patches of the solid with inward normals. Count only
// distal, palmar areas. Give a patch to the nearest qualifying pad once.
function areas(h,part,names,step) {
  const skin=forearm(h,'elbow'),surfaces=new Map()
  for(const name of names){
    const {c,n}=flexor(h,digits.indexOf(name))
    for(const entry of patches(part,finger(skin,name),{step,distance:.90})){
      const [p,u,g]=entry
      if(dot(u,n)<=0||dot(subtract(p,c),n)<=g)continue
      const key=p.join(',')
      if(!surfaces.has(key)||surfaces.get(key)[2]>g)surfaces.set(key,[...entry,name])
    }
  }
  return [...surfaces.values()]
}

// Allocate the two sliced material totals in proportion to each piece's
// displayed volume. This fills the liner voids and ignores local infill.
function portion({mesh,shift=[0,0,0]}) {
  const centre=[0,0,0]
  let total=0
  for(const [a,b,c] of mesh.faces) {
    const p=mesh.points[a],q=mesh.points[b],r=mesh.points[c]
    const six=dot(p,cross(q,r))
    total+=six
    for(let i=0;i<3;i++)centre[i]+=(p[i]+q[i]+r[i])*six
  }
  return {volume:Math.abs(total)/6,centre:centre.map((v,i)=>v/(4*total)+shift[i])}
}

for(const kind of ['slide','wrap']){
  const m=prepare(JSON.parse(fs.readFileSync(new URL(
    '../../docs/objects/sunglasses-'+kind+'.json',import.meta.url))))
  if(process.argv[2]==='--compare'&&kind==='slide')data.pictures=compare(m)
  if(process.argv[2]==='--areas'){
    const step=Number(process.argv[3])
    if(kind==='slide'){
      data.high=areas(reach('l',high,slideCentre),m.well,digits,step)
      data.low=areas(support(kind),m.well,digits,step)
    }else data.hook=areas(peel(0),m.face,['thumb'],step)
    continue
  }
  const slide=kind==='slide',motion=slide?slideAt:wrapAt,end=slide?travel:1
  const hard=slide?['well','roof']:['cradle','roof','visor']
  const beds=JSON.parse(fs.readFileSync(new URL('../sunglasses_'+kind+'/beds.json',import.meta.url)))
  const grams=beds.slice(-2).map(b=>b.orca.plate_estimates[0].filament_g)
  function weights(t,names=null) {
    const parts=motion(m,t)
    return grams.map((g,i)=>{
      const all=parts.filter(p=>hard.includes(p.name)===(i===0)).map(p=>({name:p.name,...portion(p)}))
      const total=all.reduce((v,p)=>v+p.volume,0)
      const group=names?all.filter(p=>names.includes(p.name)):all
      const volume=group.reduce((v,p)=>v+p.volume,0)
      const centre=[0,1,2].map(j=>group.reduce((v,p)=>v+p.centre[j]*p.volume/volume,0))
      return [centre,g*.00981*volume/total]
    })
  }
  if(process.argv[2]==='--weights'){
    data[kind]=slide?weights(end,['roof','pad']):{
      roof:weights(end,['roof','pad','rear bend']),
      front:weights(end,['visor','loop','front bend'])
    }
    continue
  }
  const open=slide?map(m.cap,([x,y,z])=>[x,y+travel,z]):null
  data[kind]={
    shut:weights(0),open:weights(end),
    support:near(support(kind),m.well||m.cradle,digits,3),
    rim:near(pickup(kind,0,0),rim,['thumb','index']),
    start:slide?near(push(0),m.cap,['thumb']):near(peel(0),m.face,['thumb']),
    edge:slide?near(push(travel),open,['thumb']):null,
    finish:slide?near(close(travel),open,['middle']):near(press(0),m.face,['index'])
  }
  if(slide&&process.argv[2]==='--compare'){
    const upper=reach('l',high,slideCentre)
    data.bearings=[3,1.5,.75].map(spacing=>({spacing,
      high:near(upper,m.well,digits,spacing),low:near(support(kind),m.well,digits,spacing)}))
  }
}
console.log(JSON.stringify(data))
