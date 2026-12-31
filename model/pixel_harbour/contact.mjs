// First contact only, on the external control. The original pose solver,
// full scene checker and print decisions remain independent of this probe.
import assert from 'node:assert/strict'
import {limits,reach} from '../../docs/objects/myoarm.mjs'
import {add,apply,flexor,mul,rotate} from '../../docs/objects/myohand.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {cross,dot,stock,subtract,unit} from '../../docs/objects/solids.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {materialPoint,witness} from '../../examples/fit/action.mjs'

const rad=d=>d*Math.PI/180
const length=v=>Math.hypot(...v)
const up=[0,0,1]
const tangent=(v,n)=>subtract(v,mul(n,dot(v,n)))
export const ratios=[.56,.75,.97] // Roda-Sales et al. Table 3, free flexion
export const coefficients=[0,.4,.9] // sensitivity, see notes/contact.md

// This independent construction is used only to locate a crossing. Replay
// each sampled pose, including both sides of the bracket, with gesture.mjs.
export function fixture(src,fold) {
  const {radius:R,tube:r,pivot,body}=src.control
  const basis=src.basis[0].map((_,j)=>src.basis.map(row=>row[j]))
  const z=d=>rotate([0,0,1],rad(d))
  const world=p=>apply(basis,apply(z(src.diagonal),p))
  const hinge=p=>world(apply(z(src.yaw),p))
  const base=add(src.start,world(pivot))
  const centre=add(src.start,world([0,1,2].map(j=>(body[j*2]+body[j*2+1])/2)))
  const opening=hinge([-1,0,0]),swivel=hinge(up)
  const tilt=rotate([1,0,0],rad(-fold))
  const points=[],faces=[]
  for(let i=0;i<128;i++)for(let j=0;j<72;j++){
    const a=2*Math.PI*i/128,b=rad(5*j),s=R+r*Math.cos(b)
    const p=[s*Math.cos(a),s*Math.sin(a)-R,r*Math.sin(b)]
    points.push(add(base,hinge(apply(tilt,p))))
  }
  for(let j=0;j<72;j++)for(let i=0;i<128;i++){
    const a=i*72+j,b=(a+72)%points.length,c=i*72+(j+1)%72,d=(c+72)%points.length
    faces.push([a,b,d],[a,d,c])
  }
  const back={},meshes={}
  for(const [name,bounds] of Object.entries({phone:body,base:src.control.mount,hinge:src.control.hinge})){
    const box=stock()
    box.block(...bounds)
    const mesh=box.finish()
    meshes[name]={faces:mesh.faces,points:mesh.points.map(p=>add(src.start,world(p)))}
    back[name]=inspectSurface(meshes[name])
  }
  // Compare the faceted limiting normal with the smooth torus at this
  // location. This does not substitute a different surface for collision.
  const ring=add(base,hinge(apply(tilt,[0,-R,0])))
  const axis=hinge(apply(tilt,up))
  function smooth(point){
    const radial=unit(tangent(subtract(point,ring),axis))
    const into=subtract(add(ring,mul(radial,R)),point)
    return {normal:unit(into),deviation:length(into)-r}
  }
  meshes.loop={points,faces}
  return {target:inspectSurface(meshes.loop),base,centre,opening,swivel,back,smooth,meshes}
}

// Positive = still needs upward support. A surplus alone cannot establish
// lateral balance, a moment balance, or the end of the acceleration phase.
export function shortfall(weight,loads,drag) {
  if(!(Number.isFinite(weight)&&weight>0&&Number.isFinite(drag)&&drag>=0&&
       Array.isArray(loads)&&loads.every(Number.isFinite)))throw Error('Invalid load')
  return weight+drag-loads.reduce((sum,z)=>sum+z,0)
}

// Can this single point supply the vertical force without a side reaction?
// If the wall supplies only horizontal reaction, find its smallest force
// for 1 N upward (closest force to vertical in the cone). Also test the
// moment if all support vanishes and only one vertical force remains.
export function support(point,normal,centre,mu) {
  if(!(Number.isFinite(mu)&&mu>=0))throw Error('Expected nonnegative friction')
  if(!point||!normal)throw Error('Missing contact')
  assert.ok(Math.abs(length(normal)-1)<1e-8)
  const c=dot(up,normal),s=length(tangent(up,normal))
  const minMu=c>0?s/c:null
  const sidePerN=c+mu*s>0?Math.max(0,(s-mu*c)/(c+mu*s)):null
  const offset=length(cross(subtract(point,centre),up))
  return {minMu,sidePerN,offset,possible:minMu!==null&&minMu<=mu&&offset<=1e-8}
}

// Work per unit normal force at the onset of sliding against a stationary
// ring. Reversing the pad's motion would separate the surfaces. The best
// tangent is a bound, not a second choice for the actual sliding direction.
export function leverage({base,opening,swivel},point,normal,velocity) {
  if(!point||!normal||!velocity)throw Error('Missing contact or motion')
  assert.ok(Math.abs(length(normal)-1)<1e-8)
  const advance=dot(velocity,normal)
  if(!(advance>0))throw Error('No compressive approach')
  const p=subtract(point,base),k=cross(opening,p)
  const arm=dot(k,normal),best=length(tangent(k,normal))
  const slide=tangent(velocity,normal)
  const shear=length(slide)>1e-8?unit(slide):null
  return {advance,slipRate:length(slide),arm,swivelArm:dot(cross(swivel,p),normal),
    minMu:best>0?Math.max(0,-arm/best):null,
    slide:coefficients.map(mu=>shear?arm+mu*dot(k,shear):null),
    upper:coefficients.map(mu=>arm+mu*best)}
}

// Keep every saved coordinate. Advance only the middle PIP and DIP,
// in radians. No object follows the hand during this search.
export function probe(src,i,ratio,f) {
  const q0=src.poses[i]
  function at(angle) {
    const q=[...q0]
    q[17]+=rad(angle)
    q[18]+=rad(angle)*ratio
    const hand=reach('r',q,[0,0,0]),skin=forearm(hand,'elbow')
    const distal=hand.shapes.filter(s=>s.name.startsWith('distph3_'))
    const bound=surface=>Math.min(...distal.map(s=>surface.bound(s,4)))
    const rigid=bound(f.target)
    const crosses=f.target.against(skin).length>0
    const stop=Object.keys(f.back).find(name=>bound(f.back[name])<0||f.back[name].against(skin).length)
    return {angle,q,hand,skin,rigid,crosses,stop,blocked:Boolean(stop)||rigid<0||crosses}
  }
  const pad=s=>witness(s.hand,s.skin,'middle',f.target,4)
  let a=at(0),b
  const before=pad(a)
  const distal=flexor(a.hand,2)
  const down=v=>Math.acos(-v[2])*180/Math.PI
  const fromDown={middle:down(unit(subtract(distal.a,a.hand.P[17]))),tip:down(distal.axis)}
  assert.ok(before.gap>0&&a.rigid>0&&!a.blocked)
  const path=[]
  const end=Math.min(rad(5),limits[17][1]-q0[17],(limits[18][1]-q0[18])/ratio)
  for(let j=1;j<=Math.ceil(end/rad(.25));j++){
    b=at(Math.min(j*.25,end*180/Math.PI))
    if(b.blocked)break
    path.push(b.q)
    a=b
  }
  if(!b?.blocked)throw Error('No crossing in the local probe')
  while(b.angle-a.angle>1e-6){
    const mid=at((a.angle+b.angle)/2)
    if(mid.blocked)b=mid
    else a=mid
  }
  const hit=pad(a)
  const skin=b.crosses
  assert.equal([b.stop,skin,b.rigid<0].filter(Boolean).length,1,'Ambiguous leading surface')
  if(!b.stop)assert.ok((skin?hit.gap:a.rigid)<2e-6)
  const data={ratio,pip:[a.angle,b.angle],first:b.stop??(skin?'skin':'rigid'),
    skinGap:hit.gap,rigidGap:a.rigid}
  path.push(a.q,b.q)
  if(skin){
    assert.ok(hit.palmar>0&&hit.alignment>0&&pad(b).gap<1e-8)
    // Approach the limiting normal from outside to avoid an arbitrary
    // adjacent face at an edge. No force at the separated sample.
    const n=pad(at(a.angle-1e-5)).into
    const previous=at(a.angle-.001).skin
    const prev=materialPoint({target:hit.face,v:hit.u},a.skin,previous)
    const velocity=mul(subtract(hit.u,prev),1/rad(.001))
    const work=leverage(f,hit.v,n,velocity)
    const {normal,deviation}=f.smooth(hit.v)
    const smooth=leverage(f,hit.v,normal,velocity)
    const hold=support(hit.v,n,f.centre,coefficients.at(-1))
    data.contact={point:subtract(hit.v,f.base),normal:n,face:hit.face,
      palmar:hit.palmar,alignment:hit.alignment,velocity,...work,hold,
      smooth:{deviation,arm:smooth.arm,upper:smooth.upper.at(-1)}}
  }
  return {path,data,before,hit,fromDown}
}
