// Slice assembled parts and the actual posed hand, in mm. In the
// lengthwise views the USB edge is on the left, the camera on the right.
import {transverse} from './sections.mjs'
import {handParts} from './myohand.mjs'
import {map,axis} from './pocket-use.mjs'
function line(loops,color){
  const d=loops.map(path=>'M'+path.map(([y,z])=>y.toFixed(3)+' '+(-z).toFixed(3)).join('L')+'Z').join(' ')
  return {color,d}
}
export function section(shot,x=0,alongPin=false){
  const lines=[]
  for(const {mesh,color,kind,name} of shot.parts){
    if(kind!=='print'&&kind!=='hand'&&name!=='phone')continue
    const cut=alongPin?map(mesh,([x,y,z])=>[y,x,z]):mesh
    const loops=transverse(cut,x+.0001+(alongPin?axis[1]:0))
    if(!alongPin)for(const path of loops)for(const p of path)p[0]-=axis[1]
    if(loops.length)lines.push(line(loops,name==='phone'?'#aab6b5':color))
  }
  return lines
}

export function fingertip(shot){
  const skin=section(shot)
  // Two body estimates share the same bones. Let the reader see
  // how far the pad capsule extends beyond the posed surface.
  const pad=handParts(shot.grip,{n:48})[15]
  const paths=transverse(pad.mesh,.0001)
  for(const path of paths)for(const p of path)p[0]-=axis[1]
  skin.splice(skin.length-1,0,line(paths,'#f4c18b'))
  return skin
}
