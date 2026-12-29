// Build the visible product from the same surfaces used in the fit study.
import {oval} from './solids.mjs'
import {paths} from './pocket-motion.mjs'
import {forearm} from './palm.mjs'
import {details} from './pixel.mjs'
import {map,locate,pickup,reading,axis} from './pocket-use.mjs'

const ink='#4c6566', green='#367e79', cream='#d2ddc7', pin='#6c83b6'
const names={
  disk:'PETG carrier',band:'PETG loop',pin:'hinge pin',rocker:'PETG rocker',foot:'PETG fulcrum',
  sheet:'back shield',shell:'TPU case',guard:'camera trim',trial:'PETG trial frame'
}
const colours={disk:green,band:cream,pin,rocker:'#75aaa0',foot:'#48646e',sheet:'#324847',shell:ink,guard:ink,trial:ink}
const item=(name,mesh,color,kind='reference')=>({name,mesh,color,kind})
function panel(w,h,r,y,z,t){
  const disc=oval(2,[[z,0,0,r,r],[z+t,0,0,r,r]],80)
  return map(disc,([a,b,c])=>[
    a+(Math.abs(a)<1e-8?0:Math.sign(a)*(w/2-r)),
    y+b+(Math.abs(b)<1e-8?0:Math.sign(b)*(h/2-r)),c])
}
function lining(){
  // Back panel only. The front fabric and its load are deliberately omitted.
  const parts=[item('pocket lining',panel(109,166,19,12,-16,1.8),'#c4cfd3')]
  for(const x of [-49,49]){
    const seam=panel(.84,142,.4,4,-14.2,.3)
    parts.push(item('pocket seam',map(seam,([u,v,w])=>[x+u,v,w]),'#94a8af'))
  }
  return parts
}
function device(variant,z){
  if(variant===1)return [item('65 × 100 mm test face',panel(65,100,9,-15,z,11),'#c3ab8d')]
  const r=variant===2?20:28
  return [item('flat circular face',oval(2,[[z,0,0,r,r],
    [z+4.9,0,0,r,r],[z+5.4,0,0,r-.5,r-.5]],96),'#dfcdb1')]
}
export function scenes(meshes){
  const glass=details().map(p=>({...p,mesh:map(p.mesh,([x,y,z])=>[x,y,z+.6])}))
  const fabric=lining()
  function part(key,state,plain=false){
    return item(names[key],map(meshes[key],locate(state,key)),plain?ink:colours[key],'print')
  }
  const fixed=[item('phone',meshes.phone,'#89908a'),...glass,
    ...['shell','guard','sheet'].map(n=>part(n,{}))]
  const assembled=(state,plain)=>fixed.concat(['disk','pin','band','rocker','foot'].map(n=>part(n,state,plain)))
  const frame=(parts,eye,target,span,aspect=1)=>({parts,eye,focus:{span,target,aspect}})
  return function scene({key,at,angle=180,variant=0,side=false,plain=false}){
    if(key==='inside'){
      const state={fold:0,angle:180}
      const count=[1,2,3,4,5,5,5,3][at]
      const parts=['disk','band','pin','rocker','foot'].slice(0,count).map(n=>part(n,state,plain))
      if(at===1)parts[1].shift=[0,0,6]
      if(at===2)parts[2].shift=[-17,0,0]
      if(at===7)for(const p of parts)p.shift=[0,0,-14]
      if(at===3)parts[3].shift=[0,0,-12]
      if(at===4)parts[4].shift=[0,0,-10]
      if(at>=3)parts.push({...part('trial',state,plain),shift:axis})
      if(at===5||at===6)parts.push(part('sheet',state,plain))
      if(at===5)parts.at(-1).shift=[0,0,-8]
      const behind=at>=3&&at!==6
      const eye=behind?(side?[.96,.28,-.38]:[.25,.78,-1])
        :side?[.96,-.3,.24]:at===2?[.3,-.67,.85]:[.34,-.56,1]
      return frame(parts,eye,[at===2?-10:0,axis[1],0],at>=3?111:93)
    }
    if(key==='pickup'||key==='hold'){
      const picking=key==='pickup'
      const state=!picking?reading(variant===1,at/10):pickup(paths[variant][at],variant)
      const parts=assembled(state,plain)
      parts.push(item('hand',forearm(state.grip,144),'#d89770','hand'))
      if(picking){
        if(!side)parts.push(...fabric)
        const eye=side?[1,.012,.042]:[.12,.8,1.46]
        const view=frame(parts,eye,side?[0,-43,10]:[0,-33,10],side?73:230,.94)
        return {...view,...state}
      }
      const sign=variant===0?1:-1
      return frame(parts,side?[-.15*sign,1,-2.62]:[-.13*sign,-.44,1.24],
        [-15*sign,-9,2],218,1)
    }
    if(key==='face'){
      const state={angle,fold:0}
      const parts=assembled(state,plain)
      const under=([x,y])=>variant===1?Math.abs(x)<=32.5&&y>=-65&&y<=35
        :Math.hypot(x,y)<=(variant===2?20:28)
      let top=0
      for(const {mesh} of parts.slice(-5)){
        for(const p of mesh.points)if(under(p))top=Math.max(top,p[2])
      }
      parts.push(...device(variant,top+at))
      const view=frame(parts,side?[1,.02,.1]:[.62,-.54,.59],[0,0,4],176)
      view.standoff=top
      return view
    }
    return frame(assembled({angle,fold:at,press:0},plain),side?[1,.015,.11]:[.44,-.67,1],
      [0,0,2],side?185:175,.97)
  }
}
