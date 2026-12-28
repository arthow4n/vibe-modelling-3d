// Longitudinal cuts through the same mounted parts as the orbit viewer.
// A circular probe represents the end of a finger resting on the back.
import {transverse} from './sections.mjs'
import {map} from './pocket-use.mjs'
const rad=Math.PI/180
function line(loops,color){
  const d=loops.map(path=>'M'+path.map(([y,z])=>y.toFixed(3)+' '+(-z).toFixed(3)).join('L')+'Z').join(' ')
  return {color,d}
}
export function section(shot,x){
  const lines=[]
  for(const {mesh,color,kind,name} of shot.parts){
    if(kind!=='print'&&name!=='phone')continue
    const loops=transverse(map(mesh,([x,y,z])=>[x,y+19,z]),x+.0001)
    if(loops.length)lines.push(line(loops,name==='phone'?'#aab6b5':color))
  }
  return lines
}

// At a given angle the horizontal capsule can advance to the leftmost
// point of the ring expanded by the tip radius, at height R + .04. For
// each segment try both endpoints and the tangent on its lower side.
function limit(path,r){
  const z=r+.04
  let y=Infinity
  function visit(v,h){
    const w=r*r-(h-z)**2
    if(w>=0)y=Math.min(y,v-Math.sqrt(w))
  }
  let [u,v]=path.at(-1)
  for(const [a,b] of path){
    visit(a,b)
    if(b!==v){
      const slope=(a-u)/(b-v)
      const h=z-r*slope/Math.hypot(slope,1)
      if((h-b)*(h-v)<0)visit(u+slope*(h-v),h)
    }
    u=a
    v=b
  }
  return y
}

export function padMotion(scene){
  // The axis is 12 mm towards the camera from the swivel centre.
  const view=scene({key:'case',at:0,angle:180})
  const base=section({...view,parts:view.parts.slice(0,-1)},0)
  const ring=view.parts.at(-1)
  const loops=transverse(ring.mesh,.0001)
  const rotate=(path,angle)=>{
    const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
    return path.map(([y,z])=>[12+c*(y+7)+s*(z-5.76),5.76-s*(y+7)+c*(z-5.76)])
  }
  const arc=loops.find(path=>path[0][0]<-20)
  const clearance=(a,r)=>limit(rotate(arc,a),r)
  return function simulate(y,r){
    let lo=5.85,hi=32
    const first=clearance(lo,r)
    if(y<=first)hi=lo
    else while(hi-lo>.0001){
      const mid=(lo+hi)/2
      if(y>clearance(mid,r))lo=mid
      else hi=mid
    }
    const pad={color:'#d89770',d:'M-70 -.04H'+y+'a'+r+' '+r+' 0 0 0 0 -'+2*r+'H-70Z'}
    const lines=[...base,line(loops.map(p=>rotate(p,hi)),ring.color),pad]
    return {lines,first,fold:hi}
  }
}
