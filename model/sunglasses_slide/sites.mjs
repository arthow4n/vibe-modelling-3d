// Near samples for effort.py. Screen the poses with hands.mjs first.
import fs from 'node:fs'
import {prepare,slideAt,wrapAt,travel,map} from '../../docs/objects/sunglasses-motion.mjs'
import {support,push,close,pickup,peel,press} from '../../docs/objects/sunglasses-grips.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {join,contacts} from '../../examples/fit/contact.mjs'
import {dot,cross} from '../../docs/objects/solids.mjs'

const rim=join(rested().filter(p=>p.name!=='lens').map(p=>p.mesh))
const data={}
function near(h,mesh,spacing=.85) {
  return contacts(forearm(h,215),mesh,{
    resolution:7,spacing,distance:1.25,region:([x,y,z])=>Math.abs(x)<102&&Math.abs(y)<148&&z<82
  })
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
  data[kind]={
    shut:weights(0),open:weights(end),
    support:near(support(kind),m.well||m.cradle,3),
    rim:near(pickup(kind,0,0),rim),start:slide?near(push(0),m.cap):near(peel(0),m.face),
    finish:slide?near(close(travel),map(m.cap,([x,y,z])=>[x,y+travel,z])):near(press(0),m.face)
  }
}
console.log(JSON.stringify(data))
