// Slice assembled parts and the actual posed hand, in mm. In the
// lengthwise views the USB edge is on the left, the camera on the right.
import {transverse} from './sections.mjs'
import {map,axis,hinge,align} from './pocket-use.mjs'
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

// Rotate all of the actual surfaces together, so even a skew approach
// can be cut at the lateral location of the active skin contact.
function along(shot,withHand){
  const show=p=>p.kind==='print'||(withHand&&p.kind==='hand')||p.name==='phone'
  const turn=shot.angle-180
  const parts=shot.parts.filter(show).map(p=>turn===0?p:
    {...p,mesh:map(p.mesh,q=>align(q,turn))})
  return {parts}
}

export function fingertip(shot){
  return section(along(shot,true),-(shot.bandX??shot.plateX??0))
}

// A parallel cut through a ring leg shows its underside resting on the
// toe of the plate. The flat support and its bearing edge stay in view.
export function linkage(shot){
  return section(along(shot,false),14.45)
}
