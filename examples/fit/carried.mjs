// Share a turn about a vertical axis through a product held in air.
// The product frame follows the support. All solids must travel with it,
// including the driven part's guides. No table, wall or external fixture.
// Provide both hands in one fixed setup facing +Y, yaw in radians.
// Return world limbs for check.py and a world view of the checked scene.
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {study} from './scene.mjs'

function about([x,y],angle){
  const c=Math.cos(angle),s=Math.sin(angle)
  return ([u,v,w])=>[x+c*(u-x)-s*(v-y),y+s*(u-x)+c*(v-y),w]
}

const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])

export function sharedTurn(spec,{centre,pivot,step}){
  const {actor,label,support}=spec
  if(!support?.actor||support.actor===actor||
     pivot?.length!==3||!pivot.every(Number.isFinite)||!(step>0&&step<Math.PI))
    throw Error('Specify both hands, pivot and angular step')
  const run=study(),tick=run.action(spec)
  let previous,low=Infinity,high=-Infinity
  const limbs=[]
  function sample({at,yaw,parts,hands}){
    if(!Number.isFinite(yaw)||Object.keys(hands).length!==2||
       (previous!==undefined&&Math.abs(yaw-previous)>step))
      throw Error(label+' at '+at+' needs two hands and a sampled turn')
    previous=yaw
    low=Math.min(low,yaw)
    high=Math.max(high,yaw)
    const direct=about(pivot,yaw),trunk=about(pivot,-yaw)(centre)
    const scene={at,parts:[...parts],hands:{}}
    for(const name of [support.actor,actor]){
      const {side,q,color}=hands[name]
      const local=reach(side,q,trunk,-yaw),hand=reach(side,q,centre)
      const mesh=forearm(local,'elbow'),world=forearm(hand,'elbow')
      if(!mesh.points.every((p,i)=>distance(direct(p),world.points[i])<=1e-6))
        throw Error(label+' inconsistent hand frames')
      scene.hands[name]=local
      scene.parts.push({name,mesh,color})
      limbs.push({label,at,hand})
    }
    tick(scene)
    return ()=>scene.parts.map(({mesh,shift=[0,0,0],...rest})=>({...rest,
      mesh:{...mesh,points:mesh.points.map(p=>direct(p.map((x,i)=>x+shift[i])))}}))
  }
  function finish(){
    const {results}=run.finish()
    if(!(high>low))throw Error(label+' expected a moving base')
    results[label].support.turnDegrees=(high-low)*180/Math.PI
    return {results,limbs}
  }
  return {sample,finish}
}
