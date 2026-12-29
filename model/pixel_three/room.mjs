// Space taken by the actual reaching hand with the USB end level
// with an assumed pocket opening. The leg and fabric aren't measured.
import fs from 'node:fs'
import {transverse} from '../../docs/objects/sections.mjs'
import {map} from '../../docs/objects/pocket-use.mjs'
import {centre,ridge} from '../../docs/objects/three-model.mjs'
import {surface} from './contact.mjs'

const read=new URL('../../docs/objects/three-reaches.json',import.meta.url)
const reaches=JSON.parse(fs.readFileSync(read))
const fmt=a=>a.map(v=>+v.toFixed(2)).join(' ')
function room(p){
  const skin=map(surface(p),([x,y,z])=>[y,x,z])
  const section=transverse(skin,-83.40).flat()
  const outline=skin.points.filter(([y])=>y>=-83.4).map(([,x,z])=>[x,z]).concat(section)
  const width=section.map(([x])=>x)
  // The maximum over a clipped triangle occurs at a vertex of the
  // clipped polygon. Include the USB plane intersections as well.
  return [outline.length?Math.max(...outline.map(([,z])=>z))-3.40:0,
    width.length?Math.max(...width)-Math.min(...width):0,
    Math.min(...skin.points.map(([,x,z])=>z))+10]
}
for(const [type,paths] of Object.entries(reaches)){
  const radius=({point:[x,y]})=>Math.hypot(x,y-centre(type)[1])
  console.log(type,'contact radius from the swivel after entry and on pulling, mm',
    fmt([radius(paths.straight.poses.at(-1)),radius(paths.pull.poses.at(-1))]))
  for(const name of ['straight','low','level','diagonal','long','sweep','rub']){
    const row=paths[name]
    if(!row)continue
    const {at,poses}=row
    const sample=poses.map(room)
    const peak=sample.reduce(([h,w,b],[x,y,z])=>[Math.max(x,h),Math.max(y,w),Math.min(z,b)])
    console.log(type,name,'height / width / margin at touch',fmt(sample[at]),'limits',fmt(peak))
    if(name!=='straight')continue
    if(type==='span'){
      for(const i of [at+24,at+40,poses.length-1]){
        const {usb,camera,y}=poses[i]
        const bar=ridge(usb,camera)
        console.log('  feet, shift, height, finger past axis',fmt([usb,camera,bar.y,bar.z,y+20-bar.y]))
      }
    }else{
      for(const i of [at+3,at+9])console.log('  angle, pad travel',fmt([poses[i].fold,poses[i].y-poses[at].y]))
    }
  }
}
