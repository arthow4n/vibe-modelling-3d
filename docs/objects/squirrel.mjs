// Coordinates are in millimetres. Local +X points towards the nose.
// The post stays on the body. Turn the tail first, then place its axis.
import {unpack} from './solids.mjs'
import {transverse} from './sections.mjs'

const mix=(a,b,t)=>a+(b-a)*t
export function state(data,mode,at){
  if(mode==='swing')return [Math.max(-data.swing,Math.min(data.swing,at)),0]
  const path=data[mode], u=Math.max(0,Math.min(path.length-1,at))
  const i=Math.min(Math.floor(u),path.length-2)
  return path[i].map((n,j)=>mix(n,path[i+1][j],u-i))
}

function turned(mesh,degrees){
  if(!degrees)return mesh
  const angle=degrees*Math.PI/180,c=Math.cos(angle),s=Math.sin(angle)
  return {points:mesh.points.map(([x,y,z])=>[c*x-s*y,s*x+c*y,z]),faces:mesh.faces}
}

// The fixed plane misses the seam at zero. Keep the empty space around
// the lug visible, even while the camera orbits the outside.
function cut(mesh){
  const points=mesh.points.map(([x,y,z])=>[y,x,z])
  return transverse({points,faces:mesh.faces},.037)
    .map(loop=>'M'+loop.map(([x,z])=>x.toFixed(3)+','+z.toFixed(3)).join('L')+'Z').join('')
}

export function squirrel(data){
  const mesh=unpack(data.parts),root=cut(mesh.root)
  let last,brush,section
  return (mode,at,detail,plain)=>{
    const [angle,lift]=state(data,mode,at)
    if(last!==angle){
      brush=turned(mesh.tail,angle)
      section=cut(turned(mesh.socket,angle))
      last=angle
    }
    const parts=[
      {name:'Body',mesh:mesh.body,color:plain?'#b4774b':'#a36543'},
      {name:'Tail',mesh:brush,shift:[data.axis,0,data.seat+lift],color:plain?'#b4774b':'#dea153'}
    ]
    const eye=detail?[-.76,-1,.1]:mode==='swing'?[.63,-1,.26]:[-.57,-1,.65]
    const focus=detail?{target:[data.axis,0,15+lift/2],span:47+lift*.72,aspect:1.05}:
      {target:[-2,0,44+lift/2],span:115+lift,aspect:1.04}
    const alt=detail?'The tail root, post and seat.':'A sitting squirrel holding an acorn, with a removable tail.'
    const turn=Number(Math.abs(angle).toFixed(2))+'°'+(angle>0?' left':angle<0?' right':'')
    const value=turn+(mode==='swing'?'':' · '+Number(lift.toFixed(1))+' mm up')
    return {angle,lift,root,section,scene:{parts,eye,focus,alt,value}}
  }
}

// The slider, guide and export use the same poses, cutaway and readout.
export function squirrelReview(data){
  const build=squirrel(data)
  return {id:'squirrel',build,pose:({page,at,detail})=>build(page,at,detail,false).scene}
}
