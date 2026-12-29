// Held-out study of the legacy short lid. Use the public solids, the same
// assembly at every turn, and the ordinary hand checks on the alternatives.
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {handling} from '../../docs/objects/dental-handling.mjs'
import {grip} from '../../docs/objects/dental-holds.mjs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {study} from '../../examples/fit/scene.mjs'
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
  actor:'Left',object:'brush_case',opposition:-.95,
  pads:[pad('thumb',([,y],n)=>y< -18&&n[1]>.95,.5,.45),
        pad('index',([,y],n)=>y>18&&n[1]<-.95,5,.85)]
}

export function sample({centre,left,frames},at){
  const {lid,lift,right}=frames[at]
  const turn=Math.min(5,Math.floor(lid/60))
  const {parts}=show('short',lid+40*turn+lift/.66)
  for(const p of parts)if(p.name!=='paste_lid')fixedSurface(p.mesh)
  const hands={Right:reach('r',right,centre),Left:reach('l',left,centre)}
  for(const [name,h] of Object.entries(hands))
    parts.push({name,mesh:forearm(h,'elbow'),color:h.side==='l'?'#dca482':'#d49c7a'})
  return {at,hands,parts}
}

export function compare(plan){
  const {stroke,withdraw,frames,holds:[first,...more]}=plan
  const label=stroke+' degree turn '+(withdraw?'with retreat':'in place'),end=frames.length-1
  const run=study(),pictures={}
  const tick=run.action({label,object:'paste_lid',actor:'Right',support,neighbourGap:.26,
    start:0,end,reference:show('short',0).parts.find(p=>p.name==='paste_lid').mesh,
    ...purchase,...first,regrips:more.map(h=>({...purchase,...h}))})
  const shots=new Map([[first.acquire,'start'],[first.release,'turn'],
    [Math.floor((first.release+more[0].acquire)/2),'reset'],[more[0].acquire,'again'],[end,'lift']])
  for(let at=0;at<=end;at++){
    const scene=sample(plan,at)
    tick(scene)
    // The 60° variants share their loaded shots. All lifts end together.
    const event=shots.get(at),compact=stroke===60&&!withdraw
    if(event&&!(at===end&&stroke===60)&&(!compact||event==='reset')){
      const name='pod-'+stroke+'-'+(compact?'compact':event)
      const view={eye:[.45,-.5,1.4],target:[34,-10,at===end?137:115],span:403,width:540,height:444}
      pictures[name+'.webp']=snapshot(scene.parts,view)
      if(at===first.release||at===end) pictures[name+'-back.webp']=snapshot(scene.parts,
        {...view,eye:[.1,1,.7]})
    }
  }
  return {...run.finish(),pictures}
}

if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
  const plan=JSON.parse(readFileSync(0))
  process.stdout.write(JSON.stringify(plan?compare(plan):original()))
}
