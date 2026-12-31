// One native hand. Reconstruct both the triangle skin and the rigid
// bodies for each pose. A contact is measured anew from joint coordinates.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {arc} from '../../docs/objects/pixel-arc.mjs'
import {flesh,forearm} from '../../docs/objects/palm.mjs'
import {dot,subtract,unit,stock} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../../model/pixel_three/sweep.mjs'
import {grasp as fixed,py as oldY,digit,move,aim,mix} from '../../model/pixel_roll/pickup.mjs'
import {flexor} from '../../docs/objects/myohand.mjs'

export const data=JSON.parse(fs.readFileSync(new URL('../../docs/objects/pixel-key.json',import.meta.url)))
export const model=arc(data),{pivot:[,py],bearing}=data
const rad=Math.PI/180
export const angle=94
// The centre trial and an alternative attempting to close on the
// underside of the arch before leaving the button. Distances in mm.
export const start={x:.1,y:9.47831787,z:10.713853,bank:15.622416,head:-10,tilt:3.374309,
  mid:[.182,.075,.005,.005],thumb:[.68,-.49,.4,-.05],index:[.003,.195,.005,.005],
  ring:[.02,-.10,.01,.01],little:[0,-.15,.03,.015]}
export const hold={...start,y:20.605706718,z:12.474508667,
  index:[.042730963,.048712576,.002,.003],ring:[.001,.098184317,.062296759,.012],
  little:[.02,-.068130857,.078777591,.1]}
export const later={...start,x:.6919971688064366,y:10.415693025305519,bank:21,tilt:8}
export const pinch=114.62846604863307
export const grasp=p=>fixed({...p,y:p.y+py-oldY})
export function target({p,mm=0}){
  const h=grasp(p)
  return {position:h.P[1],axes:h.M[1],mm,fingers:h.fingers}
}
export const stroke=a=>1.20*(.50-Math.sin((30-a)*rad))
export const raised=a=>model.raised(-a)
export const keyAt=a=>move(model.base.key,([x,y,z])=>[x,y,z-stroke(a)])
export function yaw(s){
  const c=Math.cos(s*rad),t=Math.sin(s*rad)
  return ([x,y,z])=>[x*c-(y-bearing)*t,bearing+x*t+(y-bearing)*c,z]
}
export function objects(a,s=0){
  const bodies={...model.base,ring:raised(a),key:keyAt(a)}
  if(s)for(const id of ['ring','key','rotor'])bodies[id]=move(bodies[id],yaw(s))
  return bodies
}
const box=stock()
box.block(-80,80,-131,82,-45,-10)
const leg=box.finish()
export function whole(a,s=0){
  return Object.entries({...objects(a,s),leg}).map(([key,mesh])=>({key,mesh,index:inspectSurface(mesh)}))
}
export function room(h,set){
  const mesh=forearm(h,144),bad=[]
  for(const {key,index} of set){
    let min=5,name
    for(const shape of h.shapes){
      const d=index.bound(shape,5)
      if(d<min){min=d;name=shape.name}
    }
    const n=index.against(mesh).length
    if(n||min<0)bad.push({key,min,name,crossings:n})
  }
  return bad
}
const rigid=q=>({point:q.v,force:unit(subtract(q.v,q.u)),gap:q.gap})
const middle=(h,dir,part)=>approach(digit(flesh(h),'middle'),[0,0,dir])(part)
function press(h,button){
  const skin=middle(h,-1,button)
  return {key:'key',finger:'middle',shape:15,skin,
    rigid:rigid(inspectSurface(button).near(h.shapes[15],25))}
}
export function solve(p=start,s=0){
  // Solve two surface distances independently. Both models share
  // one finger pose, and must find the actual button at that pose.
  const button=s?move(model.base.key,yaw(s)):model.base.key
  let y=p.y,last
  for(let i=0;i<12;i++){
    const z=.0002-middle(grasp({...p,y,z:0}),-1,button).travel
    if(!Number.isFinite(z))return null
    const h=grasp({...p,y,z})
    const contact=press(h,button)
    const err=contact.rigid.gap-.00020
    if(Math.abs(err)<1e-8){
      const {c,n}=flexor(h,2)
      return {p:{...p,y,z},contact,side:dot(subtract(contact.skin.point,c),n),
        alignment:dot(contact.skin.force,n)}
    }
    const dy=last?(last[0]-y)/(last[1]-err):1/.32
    last=[y,err]
    y-=Math.min(Math.max(err*dy,-3),3)
    if(!Number.isFinite(y)||y>22||y<0)break
  }
  return null
}
export function crown(h,a){
  const mesh=raised(a)
  const bow={...mesh,faces:mesh.faces.filter(f=>f.every(i=>model.base.ring.points[i][1]>py+18))}
  return {key:'ring',finger:'middle',shape:14,skin:middle(h,1,bow),
    rigid:rigid(inspectSurface(bow).near(h.shapes[14],20))}
}
export function contacts(p=hold,a=angle){
  const h=grasp(p),skin=flesh(h),out=[crown(h,a)]
  for(const [finger,dir,shape] of [['index',1,9],['ring',-1,20],['little',-1,25]]){
    const key=finger==='little'?'sleeve':'ring'
    const m=key==='ring'?raised(a):model.base.sleeve
    const side={...m,faces:m.faces.filter(f=>f.some(i=>dir*m.points[i][0]<0))}
    out.push({key,finger,shape,skin:approach(digit(skin,finger),[dir,0,0])(side),
      rigid:rigid(inspectSurface(side).near(h.shapes[shape],.01))})
  }
  return out
}

function down(first,a,s=0){
  const p={...first.p,z:first.p.z-stroke(a)}
  const key=keyAt(a)
  const contact=press(grasp(p),s?move(key,yaw(s)):key)
  return {a,p,s,phase:'press',contacts:[contact]}
}
export function path(heading){
  const s=heading===180?180:0
  const late=heading===114
  const first=solve(late?later:start,s)
  const offset=heading===99
  const rows=[]
  if(offset){
    for(let dx=-6;dx<=6;dx++){
      const p={...first.p,x:first.p.x+dx,little:[0,-.20,.03,.015]}
      rows.push({phase:'offset',p,a:0,dx,contacts:[press(grasp(p),keyAt(0))]})
    }
    return rows
  }
  if(!late)for(let d=70;d>0;d--)rows.push({phase:'reach',p:aim(first.p,d,s?0:heading),a:0,s})
  if(heading===15||heading===-15)return [...rows,down(first,0)]
  const drive=[]
  const limit=late?pinch:angle
  for(let a=0;a<limit;a++)drive.push(down(first,a,s))
  const end=down(first,limit,s)
  if(late)end.contacts.push(crown(grasp(end.p),limit))
  drive.push(end)
  if(s||late)return [...rows,...drive]
  const sites=contacts()
  // This transition is an attempted path. Do not credit continued
  // actuation after pressure ends or assume an open-position latch.
  const transfer=[],brace=[],rise=[]
  const through={...end.p,y:hold.y,z:hold.z}
  for(let i=1;i<24;i++){
    transfer.push({phase:'transfer',a:angle,p:mix(end.p,through,i/24)})
  }
  for(let i=0;i<20;i++)brace.push({phase:'brace',a:angle,p:mix(through,hold,i/20),contacts:[sites[0]]})
  for(let mm=0;mm<=180;mm+=5)rise.push({phase:'lift',a:angle,p:hold,mm,contacts:sites})
  const reverse=(list,phase)=>list.toReversed().map(r=>({...r,phase}))
  return [...rows,...drive,...transfer,...brace,...rise,...reverse(rise.slice(0,-1),'return'),
    ...reverse(brace,'loosen'),...reverse(transfer,'relax'),...reverse(drive,'lower'),...reverse(rows,'leave')]
}
export function interruptions(){
  const first=solve()
  const test=(a,dz)=>{
    const p={...first.p,z:first.p.z-stroke(a)+dz}
    const site=press(grasp(p),keyAt(a))
    return {a,dz,skin:site.skin.travel,rigid:site.rigid.gap}
  }
  const transfer=path(0).filter(r=>r.phase==='transfer').map(({p,a},i)=>{
    const h=grasp(p)
    const set=whole(a)
    const min=Math.min(...set.flatMap(b=>h.shapes.map(t=>b.index.bound(t,5))))
    return {i:i+1,min,key:middle(h,-1,keyAt(a)).travel,crown:crown(h,a).skin.travel}
  })
  return {high:test(0,2.7),lost:test(25,2),broken:test(0,-1),
    transfer,first,open:down(first,angle),after:contacts()}
}
if(import.meta.main){
  const r=interruptions()
  assert(r.first.side>0&&r.first.alignment>0)
  console.log(JSON.stringify(r))
}
