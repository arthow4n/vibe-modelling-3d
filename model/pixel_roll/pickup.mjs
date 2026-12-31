// Coordinates in mm, Z away from the glass, +Y towards the camera.
// All five digits share the same wrist. Keep the original hand scale.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {arc} from '../../docs/objects/pixel-arc.mjs'
import {hand,rotate,product,flexor} from '../../docs/objects/myohand.mjs'
import {subtract,dot,unit} from '../../docs/objects/solids.mjs'
import {flesh} from '../../docs/objects/palm.mjs'
import {vertices} from '../../docs/objects/webxr-hand.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../pixel_three/sweep.mjs'

export const data=JSON.parse(fs.readFileSync(new URL('../../docs/objects/pixel-roll.json',import.meta.url)))
export const review=arc(data)
export const {pivot:[,py,pz],bearing}=data
const rad=Math.PI/180
const digits=['thumb','index','middle','ring','little']
const labels=digits.map((_,k)=>vertices.map(v=>v.slice(3).some(
  (j,i)=>i%2===0&&Math.floor(j/5)===k&&j%5>=1)))
export const digit=(m,name)=>({points:m.points,faces:m.faces.filter(
  f=>f.every(i=>labels[digits.indexOf(name)][i]))})
export const move=(m,fn)=>({points:m.points.map(fn),faces:m.faces})

// Endpoint found by solving for the two middle contacts and then the
// three side contacts in both surfaces. The replay remeasures every
// contact on both hands from joint coordinates alone.
export const angle=120.281909
const start={x:-.9,y:9.127079,z:7.648910,bank:15.622416,head:-13,tilt:3.374309,
  mid:[.168,.075,.005,.005],thumb:[.68,-.49,.4,-.05],index:[.003,.195,.005,.005],
  ring:[.02,-.10,.01,.01],little:[0,-.15,.03,.015]}
export const hold={...start,index:[.006445579,.022320859,.002,.003],
  ring:[.001,.049901776,.084934539,.012],little:[.03,-.100534446,.018486573,.14]}

export function grasp({x,y,z,tilt,head,bank,mid,thumb,index,ring,little}){
  const fingers=[...thumb,...index,...mid,...ring,...little]
  const q=[0,0,0,...fingers]
  const R=product(rotate([0,0,1],head*rad),product(rotate([0,1,0],-rad*bank),
    product(rotate([0,0,1],Math.PI),rotate([1,0,0],rad*tilt))))
  const tip=hand('r',q,R).shapes[15].b
  return {...hand('r',q,R,subtract([x,y+py,z],tip)),fingers}
}
export function target({p,mm=0}){
  const h=grasp(p)
  return {position:h.P[1],axes:h.M[1],mm,fingers:h.fingers}
}
export function at(a){
  const c=Math.cos(a*rad),s=Math.sin(a*rad)
  return ([x,y,z])=>[x,py+(y-py)*c-(z-pz)*s,pz+(y-py)*s+(z-pz)*c]
}
const {ring}=review.base
const bar={...ring,faces:ring.faces.filter(f=>f.every(i=>Math.abs(ring.points[i][1]-py)<2.1))}
const bow={...ring,faces:ring.faces.filter(f=>f.every(i=>ring.points[i][1]>py+19))}
const lower=inspectSurface(bar),upper=inspectSurface(bow)
function pair(index,s,a){
  const inv=at(-a)
  const hit=index.near({...s,a:inv(s.a),b:inv(s.b)},3)
  const point=at(a)(hit.v)
  return {point,force:unit(subtract(point,at(a)(hit.u))),gap:hit.gap}
}
function moment({point:[x,y,z],force:[u,v,w]}){
  // Tangential correction per unit normal to cancel free swivel torque.
  const delta=x*v/(y-bearing)-u
  const force=[u+delta,v,w],normal=dot(force,[u,v,w])
  return {drive:(y-py)*w-(z-pz)*v,twist:x*v-(y-bearing)*u,
    steer:Math.sqrt(Math.max(0,dot(force,force)/normal**2-1))}
}
export function press(a,pose=start){
  const cam=move(bar,at(a))
  // Lead on the edge of the flat and relax the middle finger into the ramp.
  const mid=pose.mid.slice()
  mid[0]+=.014*Math.min(1,Math.max(0,(60-a)/34))
  let p={...pose,mid},prev
  for(let j=0;j<10;j++){
    const h=grasp({...p,z:0})
    const skin=approach(digit(flesh(h),'middle'),[0,0,-1])(cam)
    assert(skin.point)
    p={...p,z:.0002-skin.travel}
    const closed=grasp(p)
    const rigid=pair(lower,closed.shapes[15],a)
    const error=rigid.gap-.00020
    if(Math.abs(error)<1e-10){
      const {n,c}=flexor(closed,2)
      const side=dot(subtract(skin.point,c),n),alignment=dot(n,skin.force)
      return {p,a,contact:{skin,rigid,finger:'middle',key:'ring',shape:15},
        moments:[moment(skin),moment(rigid)],side,alignment}
    }
    const inverse=prev?(p.y-prev.y)/(rigid.gap-prev.gap):1/.32
    prev={y:p.y,gap:rigid.gap}
    p={...p,y:p.y-inverse*error}
  }
  throw Error('No common contact at '+a)
}
export function sideContacts(h,a){
  const S=flesh(h),mesh=review.raised(-a)
  const top=approach(digit(S,'middle'),[0,0,1])(move(bow,at(a)))
  const contacts=[{skin:top,rigid:pair(upper,h.shapes[14],a),finger:'middle',key:'ring',shape:14}]
  for(const [finger,dir,shape] of [['index',1,9],['ring',-1,20],['little',-1,25]]){
    const key=finger==='little'?'sleeve':'ring'
    const m=key==='ring'?mesh:review.base.sleeve
    const body={...m,faces:m.faces.filter(f=>f.some(i=>dir*m.points[i][0]<0))}
    const skin=approach(digit(S,finger),[dir,0,0])(body)
    const rigid=pair(inspectSurface(body),h.shapes[shape],0)
    contacts.push({finger,shape,key,skin,rigid})
  }
  return contacts
}
export function mix(p,q,t){
  return Object.fromEntries(Object.keys(p).map(k=>[k,Array.isArray(p[k])?
    p[k].map((v,i)=>v+t*(q[k][i]-v)):p[k]+t*(q[k]-p[k])]))
}
export function aim(p,d,heading=0,dx=0){
  return {...p,x:p.x+d*Math.tan(heading*rad)+dx,y:p.y-d,z:p.z+Math.min(7,d*.6)}
}
// With external support, leave one finger through the opening at 90°
// and unload its contact. Rotation of the case is independent of the
// opening hand. The weight must already be off the hand for this move.
export const loose={...start,x:0,y:9,z:11.7,bank:17,head:-8,tilt:24-.21/rad,
  mid:[.21,.075,.005,.005],ring:[0,-.12,.005,.005],little:[0,-.19,.005,.005]}

export function path(heading,step){
  const first=press(0)
  const rows=[]
  for(let d=70;d>0;d-=step)rows.push({phase:'reach',p:aim(first.p,d,heading),a:0})
  if(heading)return [...rows,{phase:'press',...first,contacts:[first.contact]}]
  const drive=[]
  for(let a=0;a<angle;a+=step){
    const v=press(a)
    drive.push({phase:'press',...v,contacts:[v.contact]})
  }
  const last=press(angle)
  const contacts=sideContacts(grasp(hold),angle)
  const middle=[last.contact,contacts[0]]
  const brace=[]
  for(let i=0;i<20;i+=step){
    const p=mix(last.p,hold,i/20)
    brace.push({phase:'brace',a:angle,p,contacts:middle})
  }
  const raised=[]
  for(let mm=0;mm<=180;mm+=5){
    raised.push({phase:'lift',a:angle,p:hold,mm,contacts:[last.contact,...contacts]})
  }
  const reverse=(list,phase)=>list.toReversed().map(row=>({...row,phase}))
  const lower=reverse(drive,'lower')
  const i=lower.findIndex(r=>r.a===90)
  assert(i!==-1)
  const relax=Array.from({length:24},(_,j)=>({phase:'ease',a:90,p:mix(lower[i].p,loose,(j+1)/24)}))
  const proceed=reverse(relax.slice(0,-1),'resume')
  return [...rows,...drive,...brace,...raised,...reverse(raised.slice(0,-1),'return'),
    ...reverse(brace,'loosen'),...lower.slice(0,i+1),...relax,{phase:'turn',a:90,p:loose},
    ...proceed,...lower.slice(i),...reverse(rows,'leave')]
}

// A pad held clear cannot actuate the ring. Use the actual gap to both
// representations. A deliberate extra millimetre down must cut material.
export function interruptions(){
  const test=(a,dz)=>{
    const pose=press(a).p
    const h=grasp({...pose,z:pose.z+dz})
    const face=move(bar,at(a))
    const skin=approach(digit(flesh(h),'middle'),[0,0,-1])(face)
    const rigid=pair(lower,h.shapes[15],a)
    return {a,dz,skin:skin.travel,rigid:rigid.gap}
  }
  return {high:test(0,2.7),lost:test(25,2),broken:test(0,-1)}
}

export function aimCheck(){
  // A slightly wider little finger keeps the same hand clear of the
  // opposite corner at the outermost lane. Drive with the middle only.
  const wide={...start,little:[0,-.20,.03,.015]}
  return Array.from({length:13},(_,i)=>{
    const v=press(0,{...wide,x:wide.x+i-6})
    return {...v,phase:'offset',offset:i-6,contacts:[v.contact]}
  })
}
