// Slice assembled parts and the actual posed hand, in mm. In the
// lengthwise views the USB edge is on the left, the camera on the right.
import {transverse} from './sections.mjs'
import {handParts} from './myohand.mjs'
import {map,axis,hinge} from './pocket-use.mjs'
function line(loops,color){
  const d=loops.map(path=>'M'+path.map(([y,z])=>y.toFixed(3)+' '+(-z).toFixed(3)).join('L')+'Z').join(' ')
  return {color,d}
}
export function section(shot,x=0,alongPin=false){
  const lines=[]
  for(const {mesh,color,kind,name} of shot.parts){
    if(kind!=='print'&&kind!=='hand'&&name!=='phone')continue
    const cut=alongPin?map(mesh,([x,y,z])=>[y,x,z]):mesh
    const loops=transverse(cut,x+.0001+(alongPin?axis[1]-hinge[1]:0))
    if(!alongPin)for(const path of loops)for(const p of path)p[0]-=axis[1]
    if(loops.length)lines.push(line(loops,name==='phone'?'#aab6b5':color))
  }
  return lines
}

export function fingertip(shot){
  const skin=section(shot)
  // The distal contact is the unmodified round finger capsule.
  const pad=handParts(shot.grip,{n:48})[15]
  const paths=transverse(pad.mesh,.0001)
  for(const path of paths)for(const p of path)p[0]-=axis[1]
  skin.splice(skin.length-1,0,line(paths,'#cb8862'))
  return skin
}

// Side elevation of the two moving pieces with the carrier hidden.
// Keep only outline edges of front-facing mesh triangles. Fill by
// winding so that overlapping shoulders form one solid silhouette.
export function linkage(shot){
  const paths=[]
  for(const {mesh,name,color} of shot.parts){
    if(!['PETG rocker','PETG loop'].includes(name))continue
    const edges=new Map()
    const pair=(i,j)=>i*mesh.points.length+j
    for(const f of mesh.faces){
      const [[,a,b],[,c,d],[,e,g]]=f.map(i=>mesh.points[i])
      if((c-a)*(g-b)<=(d-b)*(e-a))continue
      for(let k=0;k<3;k++){
        const i=f[k],j=f[(k+1)%3]
        if(!edges.delete(pair(j,i)))edges.set(pair(i,j),[i,j])
      }
    }
    const next=new Map()
    for(const [i,j] of edges.values()){
      if(!next.has(i))next.set(i,[])
      next.get(i).push(j)
    }
    let d=''
    while(next.size){
      const first=next.keys().next().value
      let i=first
      do{
        const [,y,z]=mesh.points[i],row=next.get(i)
        d+=(i===first?'M':'L')+(y-axis[1]).toFixed(3)+' '+(-z).toFixed(3)
        if(row.length===1)next.delete(i)
        i=row.pop()
      }while(i!==first)
      d+='Z'
    }
    paths.push({d,color,outline:true})
  }
  return paths.concat(section({parts:shot.parts.filter(p=>p.name.endsWith('pin'))}))
}
