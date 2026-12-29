// Held-out study of the legacy short lid. Use the public solids, the same
// assembly at every turn, and the ordinary hand checks on the alternatives.
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {handling} from '../../docs/objects/dental-handling.mjs'
import {grip} from '../../docs/objects/dental-holds.mjs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {study} from '../../examples/fit/scene.mjs'
import {sharedTurn} from '../../examples/fit/carried.mjs'
import {fixedSurface} from '../../examples/fit/hand-clearance.mjs'
import {snapshot} from '../../examples/fit/comparison.mjs'

const geometry=new URL('../../docs/objects/dental-pods.json',import.meta.url)
export const show=handling('pods',JSON.parse(readFileSync(geometry)))

function original(){
  const h=show('short',30).hands
  // Use the centred grip at 30 degrees, removing the thread rise.
  const at=(i,q)=>({q,p:h[i].P[1].map((v,j)=>v-(i===0&&j===2 ? 0.8 : 0)),basis:h[i].M[1]})
  const hands=at=>show('short',at).hands.map((h,i)=>[h,(i?grip.narrow:grip.short).q[0]])
  return {l:at(1,grip.narrow.q),r:at(0,grip.short.q),
    start:hands(0)[0],end:hands(60)[0],release:hands(70)}
}

const pad=(digit,region,palmar,alignment)=>({digit,region,palmar,alignment,gap:.26})
const wall=([x,y,z])=>Math.hypot(x-61.6,y)>30&&z>103&&z<169
const purchase={
  pads:[pad('thumb',wall,2,.65),pad('index',wall,5,.85)],opposition:-.95,travelError:.025
}
const support={
  actor:'Left',object:'brush_case',opposition:-.95,travelError:.01,
  pads:[pad('thumb',([,y],n)=>y< -18&&n[1]>.95,.5,.45),
        pad('index',([,y],n)=>y>18&&n[1]<-.95,5,.85)]
}

function solids({lid,lift}){
  const turn=Math.min(5,Math.floor(lid/60))
  const {parts}=show('short',lid+40*turn+lift/.66)
  for(const p of parts)if(p.name!=='paste_lid')fixedSurface(p.mesh)
  return parts
}

function stationary(spec,centre){
  const run=study(),tick=run.action(spec)
  function sample({at,yaw,parts,hands}){
    if(yaw!==0)throw Error('Unexpected turn of a stationary base')
    const poses={}
    for(const [name,{side,q,color}] of Object.entries(hands)){
      poses[name]=reach(side,q,centre)
      parts.push({name,mesh:forearm(poses[name],'elbow'),color})
    }
    tick({at,hands:poses,parts})
    return ()=>parts
  }
  return {sample,finish:run.finish}
}

export function compare(plan){
  const {stroke,share,withdraw,frames,centre,yawStep,phases,holds:[first,...more]}=plan
  const label=stroke+' degree turn '+(share?'shared':withdraw?'with retreat':'in place')
  const end=frames.length-1,pictures={}
  const spec={label,object:'paste_lid',actor:'Right',support,neighbourGap:.26,
    start:0,end,reference:show('short',0).parts.find(p=>p.name==='paste_lid').mesh,
    ...purchase,...first,regrips:more.map(h=>({...purchase,...h}))}
  const run=share?sharedTurn(spec,{centre,pivot:[0,0,0],step:yawStep}):stationary(spec,centre)
  const shots=new Map(['start','turn','reset','again','lift'].map((event,i)=>[phases[i]??end,event]))
  for(let at=0;at<=end;at++){
    const {yaw,left,right}=frames[at]
    const display=run.sample({at,yaw,parts:solids(frames[at]),hands:{
      Right:{side:'r',q:right,color:'#d49c7a'},Left:{side:'l',q:left,color:'#dca482'}
    }})
    // The fixed 60° variants share their loaded shots. Only the shared
    // turn has a different finish.
    const event=shots.get(at),compact=stroke===60&&!withdraw
    const duplicate=stroke===60&&!share&&(at===end||(compact&&event!=='reset'))
    if(event&&!duplicate){
      const name=share?'pod-pair-'+event:'pod-'+stroke+'-'+(compact?'compact':event)
      const view={eye:[.45,-.5,1.4],target:[34,-10,at===end?137:115],span:403,width:540,height:444}
      const parts=display()
      pictures[name+'.webp']=snapshot(parts,view)
      if(!share&&(at===first.release||at===end))pictures[name+'-back.webp']=snapshot(parts,
        {...view,eye:[.1,1,.7]})
    }
  }
  const data=run.finish()
  if(share&&Math.abs(data.results[label].support.turnDegrees-share)>1e-6)
    throw Error('Changed planned turn of the base')
  return {...data,pictures,phases}
}

if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
  const plan=JSON.parse(readFileSync(0))
  process.stdout.write(JSON.stringify(plan?compare(plan):original()))
}
