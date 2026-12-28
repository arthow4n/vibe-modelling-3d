// Near points on a posed, non-crossing pair of surfaces. A caller has
// to justify the closure distance and check whether this load can balance.
import {meshIndex} from './hand-clearance.mjs'
import {subtract,unit,normal,dot} from '../../docs/objects/solids.mjs'

export function join(meshes) {
  const mesh={points:[],faces:[]}
  for(const m of meshes){
    const n=mesh.points.length
    for(const p of m.points)mesh.points.push(p)
    for(const face of m.faces)mesh.faces.push(face.map(i=>i+n))
  }
  return mesh
}

// Barycentric samples. Return object point, inward direction, initial gap.
// At a corner the nearest point direction need not equal a face normal.
export function contacts(skin,part,options={}){
  const {distance=1.5,resolution=3,region=()=>true,spacing=1}=options
  const near=typeof part==='function'?part:meshIndex(part)
  const matches=[]
  for(const face of skin.faces){
    const [a,b,c]=face.map(i=>skin.points[i])
    if(!region(a)&&!region(b)&&!region(c))continue
    const n=typeof resolution==='function'?resolution(a,b,c):resolution
    if(!Number.isInteger(n)||n<1)throw Error('Use at least one subdivision')
    for(let d=0;d<=n;d++)for(let e=0;e<=n-d;e++){
      const s=d/n,t=e/n,u=1-s-t
      const p=[a[0]*s+b[0]*t+c[0]*u,a[1]*s+b[1]*t+c[1]*u,a[2]*s+b[2]*t+c[2]*u]
      const f=near({a:p,b:p,r:0},distance)
      if(!f.v||f.gap<.001)continue
      matches.push([f.v,unit(subtract(f.v,f.u)),f.gap])
    }
  }
  // Prefer the closest sample. Keep different normals at a round or corner.
  matches.sort((a,b)=>a[2]-b[2])
  const out=[]
  for(const m of matches){
    const gap=typeof spacing==='function'?spacing(m[0]):spacing
    if(!out.some(([p,n])=>Math.hypot(...subtract(p,m[0]))<gap&&
      Math.hypot(...subtract(n,m[1]))<.23))out.push(m)
  }
  return out
}

// Disjoint areas on the object, irrespective of how finely the hand is
// tessellated. As above, check for collisions separately. Requires outward
// winding. Each record is [centre, inward normal, gap, area in mm²].
export function patches(part,skin,{step=1.2,distance=1.5}={}) {
  if(![step,distance].every(v=>Number.isFinite(v)&&v>0))throw Error('Use positive finite distances')
  const near=meshIndex(skin)
  const out=[]
  function squared(a,b) {
    const x=a[0]-b[0],y=a[1]-b[1],z=a[2]-b[2]
    return x*x+y*y+z*z
  }
  function sample(a,b,c,n,area,ab,bc,ac) {
    const length2=Math.max(ab,bc,ac)
    const leaf=length2<=step*step
    // The centroid is within 2/3 of the longest edge of every point
    // in the triangle. Prune distant branches before full subdivision.
    const radius=leaf?0:Math.sqrt(length2)*2/3
    if(leaf||radius>step&&radius<16*step) {
      const p=[(a[0]+b[0]+c[0])/3,(a[1]+b[1]+c[1])/3,(a[2]+b[2]+c[2])/3]
      const hit=near({a:p,b:p,r:0},distance+radius)
      if(!hit.v)return
      if(leaf) {
        if(dot(n,subtract(p,hit.v))>0||hit.gap<1e-9&&dot(n,hit.n)>0) {
          out.push([p,n,hit.gap,area])
        }
        return
      }
    }
    // Bisect the longest edge. Preserve area and orientation.
    if(bc>ab&&bc>=ac){ [a,b,c]=[b,c,a]; [ab,bc,ac]=[bc,ac,ab] }
    else if(ac>ab){ [a,b,c]=[c,a,b]; [ab,bc,ac]=[ac,ab,bc] }
    const d=a.map((v,i)=>(v+b[i])/2)
    const dc=squared(d,c)
    sample(a,d,c,n,area/2,ab/4,dc,ac)
    sample(d,b,c,n,area/2,ab/4,bc,dc)
  }
  for(const face of part.faces) {
    const [a,b,c]=face.map(i=>part.points[i])
    const n=normal(a,b,c)
    const twiceArea=Math.hypot(...n)
    if(twiceArea>1e-14)sample(a,b,c,n.map(v=>-v/twiceArea),twiceArea/2,
      squared(a,b),squared(b,c),squared(a,c))
  }
  return out
}
