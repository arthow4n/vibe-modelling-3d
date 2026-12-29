// Coordinates in mm from rear glass. USB at −Y. Left/right are seen from behind.
import {subtract} from './solids.mjs'
import {add,apply,rotate} from './myohand.mjs'
import {map} from './pocket-use.mjs'
import {details} from './pixel.mjs'

export const types=['bow','glide','span']
export const names=['Bow','Glide','Span']
export const rad=Math.PI/180
export const centre=type=>[0,type==='span'?-20:-19.2,0]
export const hinge=type=>[0,type==='bow'?-1.4:-2.4,3.04]
export const level=type=>({bow:7.7,glide:6.1,span:7.75})[type]
export const tip=(p,a)=>apply(rotate([1,0,0],a*rad),p)
export const turn=(p,a)=>apply(rotate([0,0,1],a*rad),p)
export const shifted=(mesh,xyz)=>map(mesh,p=>add(p,xyz))
export const around=(p,axis,rot)=>add(axis,apply(rot,subtract(p,axis)))
export const spanLimit=16.1
// Follower geometry in hoops.py, referenced to the filament axis.
export const follower={reach:9.35,drop:1.02,slope:.75,radius:.9,stroke:3.60}
function tangent(fold){
  const a=fold*rad,c=Math.cos(a),q=Math.sin(a)
  const {reach:r,drop:h,slope:k}=follower
  return {
    s:r*(c-1)+h*q+(r*q-h*(c-1))/k,
    rate:-r*q+h*c+(r*c+h*q)/k
  }
}
function limit(){
  let lo=0,hi=25
  for(let i=0;i<50;i++){
    const t=(lo+hi)/2
    if(tangent(t).s<follower.stroke)lo=t
    else hi=t
  }
  return hi
}
export const camLimit=limit()
export function cam(fold){
  return fold>camLimit?{s:follower.stroke,rate:0}:tangent(fold)
}
export function ridge(usb,camera){
  const run=21.3-(usb+camera)/2, h=Math.sqrt(21.3**2+2.65**2-run**2)
  return {y:(usb-camera)/2,z:2.75+h,q:Math.atan2(h,run)-Math.atan2(2.65,21.3),gain:run/h}
}
export function joint(type,{angle=0,fold=0,slide,usb=0,camera=0,roll=0},key){
  const R=rotate([0,0,1],rad*angle), axis=centre(type)
  const world=p=>add(axis,apply(R,p))
  if(key==='hub')return world
  if(type!=='span'){
    const c=hinge(type),s=type==='glide'?slide??cam(fold).s:0
    const tilt=rotate([1,0,0],-rad*fold)
    return p=>world(add(key==='ring'?around(p,c,tilt):p,[0,s,0]))
  }
  const {y,z,q}=ridge(usb,camera)
  const a=key.startsWith('inner')?-q:key.startsWith('outer')?q:key==='roller'?roll*rad:0
  const tilt=rotate([1,0,0],a)
  return p=>world(add([0,y,z],apply(tilt,subtract(p,[0,0,5.4]))))
}
const labels={
  shell:'TPU shell',frame:'Rigid test frame',guard:'TPU camera guard',rest:'Fixed top support',
  shield:'Shield',hub:'Rotating carrier',axle:'Filament axle',roller:'Rolling sleeve',
  ring:'Folding loop',inner:'Inner arm',outer:'Outer arm',phone:'Phone'
}
const colors={
  shell:'#405965',frame:'#405965',guard:'#597582',rest:'#548485',shield:'#619294',
  hub:'#2b7575',axle:'#b6794c',roller:'#e9cd94',ring:'#cfe2c9',inner:'#afd1bb',outer:'#91bbb8'
}
const mirror=m=>({points:m.points.map(([x,y,z])=>[-x,y,z]),faces:m.faces.map(([i,j,k])=>[i,k,j])})
const moving={bow:['hub','axle','ring'],glide:['hub','axle','ring'],
  span:['hub','inner','outer','inner_l','outer_l','axle','roller']}

export function product(type,parts,base){
  const fixed={phone:shifted(base.phone,[0,0,3.4]),guard:shifted(base.guard,[0,0,3.4])}
  const gloss=details().map(p=>({...p,mesh:shifted(p.mesh,[0,0,4])}))
  const local={}
  for(const key of moving[type]){
    local[key]=key.endsWith('_l')?mirror(local[key.slice(0,-2)]):parts[type+'_'+key]
  }
  for(const key of ['shell','shield','frame','rest']){
    const model=key==='shield'&&type==='glide'?'bow':type
    if(parts[model+'_'+key])fixed[key]=parts[model+'_'+key]
  }
  function item(key,state={},plain=false){
    const tag=key.split('_')[0],reference=key==='phone'
    const mesh=fixed[key]||map(local[key],joint(type,state,key))
    return {key,mesh,kind:reference?'reference':'print',
      name:labels[tag]+(key.endsWith('_l')?' · left':''),
      color:reference?'#8f999c':plain?colors.shell:colors[tag]}
  }
  function model(state={},options={}){
    const {plain=false,trial=false,glass=true}=options
    const list=trial?['frame']:['phone','shell','guard']
    if(fixed.rest)list.push('rest')
    list.push('shield',...moving[type])
    const parts=list.map(k=>item(k,state,plain))
    return glass&&!trial?parts.concat(gloss):parts
  }
  return {fixed,local,item,model,type}
}
