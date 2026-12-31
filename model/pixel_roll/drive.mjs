// A sliding pad exerts friction in the direction of its material
// velocity relative to the cam. A positive normal lever alone can lie.
import assert from 'node:assert/strict'
import {add,mul} from '../../docs/objects/myohand.mjs'
import {flesh} from '../../docs/objects/palm.mjs'
import {cross,dot,subtract,unit} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../pixel_three/sweep.mjs'
import {press,grasp,py,pz,review,angle,mix,at,move,digit,bearing} from './pickup.mjs'

const {ring}=review.base
const bar={...ring,faces:ring.faces.filter(f=>f.every(i=>Math.abs(ring.points[i][1]-py)<2.1))}
const lower=inspectSurface(bar)
const rad=Math.PI/180,mu=.50

function gaps(a,p){
  const h=grasp(p)
  const skin=approach(digit(flesh(h),'middle'),[0,0,-1])(move(bar,at(a)))
  const s=h.shapes[15],T=at(-a)
  const rigid=lower.near({...s,a:T(s.a),b:T(s.b)},3)
  return [skin.travel,rigid.gap]
}

// Carry the actual point back one step using its skin triangle.
// Mesh indices follow the bones, even when a joint angle changes.
function onSkin(mesh,prior,q){
  for(const face of mesh.faces){
    const [a,b,c]=face.map(i=>mesh.points[i])
    const u=subtract(b,a),v=subtract(c,a),w=subtract(q,a)
    const n=cross(u,v),det=dot(n,n)
    if(det<1e-14||Math.abs(dot(n,w))>1e-6*Math.sqrt(det))continue
    const s=dot(cross(w,v),n)/det,t=dot(cross(u,w),n)/det
    if(Math.min(1-s-t,s,t)<-1e-6)continue
    const [i,j,k]=face.map(index=>prior.points[index])
    return add(i,add(mul(subtract(j,i),s),mul(subtract(k,i),t)))
  }
  throw Error('Detached pad')
}

function onBone(h,prior,q){
  const local=subtract(q,h.P[19])
  return h.M[19].reduce((point,u,i)=>add(point,mul(prior.M[19][i],dot(u,local))),prior.P[19])
}

function drag(v,prior,surface){
  const {point,force:n,gap}=v.contact[surface]
  const [x,y,z]=point
  const q=surface==='skin'?add(point,[0,0,.0002]):subtract(point,mul(n,gap))
  const prev=surface==='skin'?onSkin(v.mesh,prior.mesh,q):onBone(v.h,prior.h,q)
  const da=v.a-prior.a
  const speed=mul(subtract(subtract(q,prev),subtract(point,at(-da)(point))),1/(da*rad))
  const normal=dot(n,speed)
  const slip=subtract(speed,mul(n,normal))
  const lever=([,fy,fz])=>(y-py)*fz-(z-pz)*fy
  const tangent=unit(slip)
  const F=add(n,mul(tangent,mu))
  return {a:v.a,lever:lever(n),slide:lever(F),speed:Math.hypot(...slip),
    fullCone:lever(n)-mu*Math.sqrt(Math.max(0,(y-py)**2+(z-pz)**2-lever(n)**2)),
    yaw:x*F[1]-(y-bearing)*F[0],normal,point,n,tangent}
}

function row(a){
  const v=press(a)
  const h=grasp(v.p)
  return {...v,h,mesh:digit(flesh(h),'middle')}
}

export function study(){
  let prior=row(0)
  const rows=[]
  for(let k=1;k<=Math.ceil(4*angle);k++){
    const v=row(Math.min(angle,k/4))
    const middle=gaps((v.a+prior.a)/2,mix(prior.p,v.p,.5))
    const ends=gaps(v.a,v.p)
    rows.push({mid:middle,ends,skin:drag(v,prior,'skin'),rigid:drag(v,prior,'rigid')})
    prior=v
  }
  assert.equal(prior.a,angle)
  return rows
}

if(import.meta.main)process.stdout.write(JSON.stringify(study()))
