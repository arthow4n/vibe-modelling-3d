// Build the visible product from the same surfaces used in the fit study.
import {oval} from './solids.mjs'
import {forearm} from './palm.mjs'
import {details} from './pixel.mjs'
import {map,locate,pickup,reading,hingeFirst} from './pocket-use.mjs'

const ink='#4c6566', green='#367e79', cream='#d2ddc7', gold='#f5a24c'
const names={
  disk:'PETG carrier',band:'PETG loop and shaft',shoe:'PETG key',
  sheet:'TPU shield',shell:'TPU case',guard:'camera trim',trial:'TPU trial frame'
}
const colours={disk:green,band:cream,shoe:gold,sheet:'#8ca5a3',shell:ink,guard:ink,trial:ink}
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
  return [item('flat circular face',oval(2,[[z,0,0,r-.5,r-.5],[z+.5,0,0,r,r],
    [z+4.9,0,0,r,r],[z+5.4,0,0,r-.5,r-.5]],96),'#dfcdb1')]
}
export function scenes(meshes,entries){
  const glass=details().map(p=>({...p,mesh:map(p.mesh,([x,y,z])=>[x,y,z+.6])}))
  const fabric=lining()
  function part(key,state,plain=false){
    return item(names[key],map(meshes[key],locate(state,key)),plain?ink:colours[key],'print')
  }
  const fixed=[item('phone',meshes.phone,'#89908a'),...glass,
    ...['shell','guard','sheet'].map(n=>part(n,{}))]
  const assembled=(state,plain)=>fixed.concat(['disk','shoe','band'].map(n=>part(n,state,plain)))
  const frame=(parts,eye,target,span,aspect=1)=>({parts,eye,focus:{span,target,aspect}})
  return function scene({key,at,angle=180,variant=0,side=false,plain=false,track=1}){
    if(key==='entry'){
      const state={fold:4.4,pinUp:.296,angle:180+at}
      const [y,lever]=entries[variant][track][at/5]
      const radius=variant?9:7,x=(track-1)*12,z=radius+.04
      const rows=[[-82,z,x,radius,radius]]
      for(let i=0;i<=18;i++){
        const a=i*Math.PI/36.02,w=radius*Math.cos(a)
        rows.push([y-19+radius*Math.sin(a),z,x,w,w])
      }
      const parts=assembled(state,plain)
      parts.push(item('rounded fingertip',oval(1,rows,60),'#d89770'))
      const result=frame(parts,side?[1,.01,.14]:[1,-.28,1.08],[0,-27,4],91)
      result.lever=lever
      return result
    }
    if(key==='inside'){
      const state={fold:at===1?0:5.85,angle:0}
      const parts=['disk','band','shoe','sheet','trial'].slice(0,at+1)
        .map(n=>part(n,state,plain))
      if(at===4)parts.at(-1).shift=[0,-19,0]
      const eye=side?[.74,.34,-.6]:[.015,.22,-1]
      if(at===4)return frame(parts,side?[1,.15,.25]:[.05,-.65,1],[0,-19,2],105)
      return frame(parts,eye,[0,-19,0],83)
    }
    if(key==='pickup'||key==='hold'){
      const picking=key==='pickup'
      const state=!picking?reading(variant===1):variant===3?hingeFirst(at)
        :pickup(at,[0,-22,22][variant],variant===1)
      const parts=assembled(state,plain)
      parts.push(item('hand',forearm(state.grip,144),'#d89770','hand'))
      if(picking){
        if(!side)parts.push(...fabric)
        const eye=side?[-1,.12,.19]:[.12,.8,1.46]
        const view=frame(parts,eye,[0,-30,10],side?260:246,.94)
        view.fold=state.fold
        return view
      }
      const sign=variant===0?1:-1
      return frame(parts,side?[-.15*sign,1,-2.62]:[-.13*sign,-.44,1.24],
        [-15*sign,-10,2],218,1)
    }
    if(key==='face'){
      const state={angle,fold:5.85}
      const parts=assembled(state,plain)
      const under=([x,y])=>variant===1?Math.abs(x)<=32.5&&y>=-65&&y<=35
        :Math.hypot(x,y)<=(variant===2?20:28)
      let top=0
      for(const {mesh} of parts.slice(-3)){
        for(const p of mesh.points)if(under(p))top=Math.max(top,p[2])
      }
      parts.push(...device(variant,top+at))
      const view=frame(parts,side?[1,.02,.1]:[.62,-.54,.59],[0,0,4],176)
      view.standoff=top
      return view
    }
    return frame(assembled({angle,fold:at},plain),side?[1,.015,.11]:[.44,-.67,1],
      [0,0,2],side?185:175,.97)
  }
}
