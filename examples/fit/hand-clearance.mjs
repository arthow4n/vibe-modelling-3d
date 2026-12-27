import {add,mul} from '../../docs/objects/myohand.mjs'
import {unit,normal,dot,subtract,cross} from '../../docs/objects/solids.mjs'

// Exact closest points along both bounded segments (parallel handled separately).
function segmentPair(a,b,c,d) {
  const x = subtract(b,a), y = subtract(d,c), q = subtract(a,c)
  const xx=dot(x,x), yy=dot(y,y), xy=dot(x,y), xq=dot(x,q), yq=dot(y,q)
  const det = xx*yy-xy*xy
  const clamp = v => Math.max(0,Math.min(1,v))
  let s = det>1e-14*xx*yy ? clamp((xy*yq-yy*xq)/det) : 0
  let t = yy>0 ? (xy*s+yq)/yy : 0
  if (t<0 || t>1 || yy===0) {
    t = clamp(t)
    s = xx>0 ? clamp((t*xy-xq)/xx) : 0
  }
  const u = add(a,mul(x,s)), v = add(c,mul(y,t))
  return {u,v,gap:Math.hypot(...subtract(u,v))}
}

// Clip the segment's projection to the triangle. A minimum is either in
// that interval, or on one of the three bounded edges.
function segmentFace(a,b,c,d,e) {
  const n = unit(normal(c,d,e))
  let lo=0, hi=1, best={gap:Infinity}
  const v = subtract(b,a)
  for (const [u,w] of [[c,d],[d,e],[e,c]]) {
    const near=segmentPair(a,b,u,w)
    if (near.gap<best.gap) best=near
    const edge = cross(n,subtract(w,u)), x=dot(edge,subtract(a,u)), dx=dot(edge,v)
    if (dx>1e-12) lo=Math.max(lo,-x/dx)
    else if (dx< -1e-12) hi=Math.min(hi,-x/dx)
    else if (x<0) hi=-1
  }
  if (lo<=hi) {
    const h=dot(n,subtract(a,c)), dh=dot(n,v)
    const t=Math.abs(dh)>1e-12 ? Math.min(hi,Math.max(lo,-h/dh)) : lo
    const gap=Math.abs(h+dh*t)
    if (gap<best.gap) {
      const u=add(a,mul(v,t))
      best={u,v:subtract(u,mul(n,h+dh*t)),gap}
    }
  }
  return best
}

function meshIndex(mesh) {
  const boxes = mesh.faces.map(face => {
    const [a,b,c]=face.map(i => mesh.points[i])
    return {a,b,c,lo:a.map((x,j)=>Math.min(x,b[j],c[j])),hi:a.map((x,j)=>Math.max(x,b[j],c[j]))}
  })
  function tree(list) {
    const lo=[Infinity,Infinity,Infinity], hi=[-Infinity,-Infinity,-Infinity]
    for (const b of list) for (let j=0;j<3;j++) {
      lo[j]=Math.min(lo[j],b.lo[j])
      hi[j]=Math.max(hi[j],b.hi[j])
    }
    if (list.length<=10) return {lo,hi,list}
    const size=subtract(hi,lo), j=size.indexOf(Math.max(...size))
    list.sort((a,b) => a.lo[j]+a.hi[j]-b.lo[j]-b.hi[j])
    const mid=list.length>>1
    return {lo,hi,left:tree(list.slice(0,mid)),right:tree(list.slice(mid))}
  }
  const root=tree(boxes)
  // Ellipsoids use a conservative bounding ball for clearance screening.
  // Never claim a collision from that bound alone.
  return (s,limit=1) => {
    const a=s.a||s.c, b=s.b||s.c, radius=s.r??Math.max(...s.size)
    const low=a.map((x,j)=>Math.min(x,b[j])), high=a.map((x,j)=>Math.max(x,b[j]))
    let result={gap:limit},cut=limit+radius
    function outside(box) {
      for (let j=0;j<3;j++) if (box.lo[j]>high[j]+cut || box.hi[j]<low[j]-cut) return true
      return false
    }
    function visit(node) {
      if (outside(node)) return
      if (node.list) {
        for (const face of node.list) if (!outside(face)) {
          const pair=segmentFace(a,b,face.a,face.b,face.c)
          if (pair.gap<cut) {
            cut=pair.gap
            result={...pair,gap:cut-radius,conservative:!s.a}
          }
        }
      } else {
        visit(node.left)
        visit(node.right)
      }
    }
    visit(root)
    return result
  }
}

// Same within-hand pair selection as the repository's native hand audit.
const selfPairs = [[3,5],[3,6],[4,8],[4,9],[4,10],[4,11],[4,13],[4,14],[4,15],[4,16],[4,18],[4,19],[4,20],[4,21],[4,23],[4,24],[4,25],[4,26],[5,8],[5,9],[5,10],[5,11],[5,13],[5,14],[5,15],[5,16],[5,18],[5,19],[5,20],[5,21],[5,23],[5,24],[5,25],[5,26],[6,8],[6,9],[6,10],[6,11],[6,13],[6,14],[6,15],[6,16],[6,18],[6,19],[6,20],[6,21],[6,23],[6,24],[6,25],[6,26],[7,9],[7,10],[7,11],[8,10],[8,11],[8,13],[8,14],[8,15],[8,16],[8,18],[8,19],[8,20],[8,21],[8,23],[8,24],[8,25],[8,26],[9,13],[9,14],[9,15],[9,16],[9,18],[9,19],[9,20],[9,21],[9,23],[9,24],[9,25],[9,26],[10,13],[10,14],[10,15],[10,16],[10,18],[10,19],[10,20],[10,21],[10,23],[10,24],[10,25],[10,26],[11,13],[11,14],[11,15],[11,16],[11,18],[11,19],[11,20],[11,21],[11,23],[11,24],[11,25],[11,26],[12,14],[12,15],[12,16],[13,15],[13,16],[13,19],[13,20],[13,21],[13,23],[13,24],[13,25],[13,26],[14,18],[14,19],[14,20],[14,21],[14,23],[14,24],[14,25],[14,26],[15,18],[15,19],[15,20],[15,21],[15,23],[15,24],[15,25],[15,26],[16,18],[16,19],[16,20],[16,21],[16,23],[16,24],[16,25],[16,26],[17,19],[17,20],[17,21],[18,20],[18,21],[18,23],[18,24],[18,25],[18,26],[19,23],[19,24],[19,25],[19,26],[20,23],[20,24],[20,25],[20,26],[21,23],[21,24],[21,25],[21,26],[22,24],[22,25],[22,26],[23,25],[23,26]]
function selfClear(h) {
  const sh = h.shapes
  return selfPairs.map(([i,j]) => {
    const s=sh[i], t=sh[j]
    const r=(s.r??Math.max(...s.size))+(t.r??Math.max(...t.size))
    const a=s.a||s.c, b=s.b||s.c, c=t.a||t.c,d=t.b||t.c
    for(let k=0;k<3;k++){
      if (Math.max(a[k],b[k])+r+2<Math.min(c[k],d[k]) ||
        Math.max(c[k],d[k])+r+2<Math.min(a[k],b[k]))return 2
    }
    return segmentPair(a,b,c,d).gap-r
  })
}

// All cross-hand pairs including full forearms. Enclose each distal
// ellipsoid to screen for possible contact. Positive means separated.
function between(h,g) {
  let gap=Infinity
  for (const s of h.shapes) for (const t of g.shapes) {
    const r=(s.r??Math.max(...s.size))+(t.r??Math.max(...t.size))
    const {gap:d}=segmentPair(s.a||s.c,s.b||s.c,t.a||t.c,t.b||t.c)
    gap=Math.min(gap,d-r)
  }
  return gap
}

function encloses(mesh,p) {
  // Parity against an oblique ray. Avoid aligning it with axis-aligned edges.
  const ray = [1,.328187,.716247]
  let count=0
  for (const [i,j,k] of mesh.faces) {
    const a=mesh.points[i], b=mesh.points[j], c=mesh.points[k]
    const ab=subtract(b,a), ac=subtract(c,a), l=cross(ray,ac)
    const den=dot(ab,l)
    if (Math.abs(den)<1e-10) continue
    const t=subtract(p,a)
    const u=dot(t,l)/den
    if(u<0 || u>1) continue
    const s=cross(t,ab), v=dot(ray,s)/den
    if(v>=0 && u+v<=1 && dot(ac,s)/den>1e-8) count++
  }
  return count%2===1
}

// Crossings of two triangle surfaces. Also check a skin against itself,
// skipping faces sharing a vertex. Counts exclude coplanar touch.
function crossings(A,B=A) {
  function faces(mesh) {
    return mesh.faces.map((ids,i) => {
      const corners=ids.map(j=>mesh.points[j])
      const [a,b,c]=corners
      const lo=a.map((x,j)=>Math.min(x,b[j],c[j]))
      const hi=a.map((x,j)=>Math.max(x,b[j],c[j]))
      return {id:i,ids,corners,n:normal(a,b,c),lo,hi}
    }).sort((a,b)=>a.lo[0]-b.lo[0])
  }
  function cuts(s,t) {
    const [a,b,c]=t.corners
    const d=s.corners.map(p=>dot(t.n,subtract(p,a)))
    if (Math.min(...d)>=-1e-10 || Math.max(...d)<=1e-10) return null
    for (let k=0;k<3;k++) {
      const j=(k+1)%3
      if ((d[k]<0)===(d[j]<0)) continue
      const p=add(s.corners[k],mul(subtract(s.corners[j],s.corners[k]),d[k]/(d[k]-d[j])))
      if (dot(t.n,cross(subtract(b,a),subtract(p,a)))>=0 &&
          dot(t.n,cross(subtract(c,b),subtract(p,b)))>=0 &&
          dot(t.n,cross(subtract(a,c),subtract(p,c)))>=0) return p
    }
    return null
  }
  const X=faces(A), Y=A===B?X:faces(B), hit=[]
  let start=0
  for (const [i,u] of X.entries()) {
    while (start<Y.length && Y[start].hi[0]<u.lo[0]) start++
    for (let j=A===B?i+1:start;j<Y.length;j++) {
      const v=Y[j]
      if (v.lo[0]>u.hi[0]) break
      if (v.hi[0]<u.lo[0] || u.lo[1]>v.hi[1] || v.lo[1]>u.hi[1] ||
          u.lo[2]>v.hi[2] || v.lo[2]>u.hi[2]) continue
      if (A===B && u.ids.some(k=>v.ids.includes(k))) continue
      const point=cuts(u,v)||cuts(v,u)
      if (point) hit.push({i:u.id,j:v.id,point})
    }
  }
  return hit
}

export {segmentPair,segmentFace,meshIndex,selfClear,between,encloses,crossings}
