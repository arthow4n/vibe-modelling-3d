// Near points on a posed, non-crossing pair of surfaces. A caller has
// to justify the closure distance and check whether this load can balance.
import {meshIndex} from './hand-clearance.mjs'
import {subtract,unit} from '../../docs/objects/solids.mjs'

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
