// Rebuild the hand at the exact targets sent to both native arm trials.
import {hand,handParts} from '../../docs/objects/myohand.mjs'
import {flesh} from '../../docs/objects/palm.mjs'

export function renderHand(source,rows,bearing,{page,at,detail,plain,rigid,heading}){
  const drift=page==='drift'
  const frame=drift?70:at
  const step=heading&&!drift&&frame<=70?rows[heading][frame]:rows.main[frame]
  const {a,phase,mm,fingers,axes,position}=step
  const h=hand('r',[0,0,0,...fingers],axes,position)
  const take=rigid?handParts(h,{arm:30,hot:[14,15]}):
    [{name:'Hand surface',mesh:flesh(h),color:'#bc8369'}]
  const world=([x,y,z])=>[-x,mm-y,z]
  const move=(mesh,f)=>({...mesh,points:mesh.points.map(f)})
  const angle=drift?at*Math.PI/180:0
  const c=Math.cos(angle),s=Math.sin(angle)
  const turn=([x,y,z])=>world([x*c-(y-bearing)*s,bearing+x*s+(y-bearing)*c,z])
  const scene=source.pose({page:'carry',at:mm,plain})
  for(const p of scene.parts){
    if(p.key==='ring')p.mesh=move(source.raised(a),turn)
    if(p.key==='rotor'&&drift)p.mesh=move(source.base.rotor,turn)
  }
  for(const part of take)scene.parts.push({...part,mesh:move(part.mesh,world),kind:'reference'})
  scene.focus={target:[0,mm+(detail?42:67),8],span:detail?105:374,aspect:1}
  scene.eye=detail?[1.2,.48,.47]:[.68,.22,1.36]
  scene.value=drift?at+'° swivel':phase+' · '+(mm?mm+' mm':Number(a.toFixed(2))+'°')
  scene.alt='Roll · '+scene.value+' · '+(rigid?'rigid fingers':'hand surface')
  scene.cue=drift?'Hold the first reach fixed. At 180° the visible pad misses by 0.29 mm while the rigid fingertip crosses the bow by 1.08 mm. The attempted return also fails.':
    'Camera down. Both diagonals meet the same first press. These are samples of a guided path. Bearing drag can stop the stroke. The backing stays still.'
  return scene
}
