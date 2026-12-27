import {normal,unit,cross,dot,subtract} from '../../docs/objects/solids.mjs'

// Can the upper object leave in a straight line? Project the exterior
// triangles normal to that direction. Relative height is affine over an
// overlapping pair, so its minimum occurs at a clipped polygon vertex.
function liftGap(lower,upper,axis=2) {
  function surface(mesh,sign) {
    const rows = []
    for (const f of mesh.faces) {
      const corners = sign>0 ? f : [f[0],f[2],f[1]]
      const p = corners.map(i => {
        const v = mesh.points[i]
        return [v[(axis+1)%3], v[(axis+2)%3], v[axis]]
      })
      const [a,b,c] = p
      const n = normal(a,b,c)
      if (n[2]<=1e-10) continue
      const x = -n[0]/n[2], y = -n[1]/n[2], z = a[2]-x*a[0]-y*a[1]
      rows.push({p,x,y,z,lo:Math.min(a[0],b[0],c[0]),hi:Math.max(a[0],b[0],c[0]),
        low:Math.min(a[1],b[1],c[1]),high:Math.max(a[1],b[1],c[1])})
    }
    return rows
  }
  const base = surface(lower,1), top = surface(upper,-1)
  let gap = Infinity, at = null, pairs = 0
  const bins = new Map(), pitch = 4
  const bin = x => Math.floor(x/pitch)
  for (const b of top) for (let i=bin(b.lo); i<=bin(b.hi); ++i) {
    if (!bins.has(i)) bins.set(i,[])
    bins.get(i).push(b)
  }
  for (const a of base) for (let j=bin(a.lo); j<=bin(a.hi); ++j) for (const b of bins.get(j) || []) {
    if (j>bin(a.lo) && j>bin(b.lo)) continue
    if (b.lo>=a.hi || a.lo>=b.hi || b.low>=a.high || a.low>=b.high) continue
    let poly = a.p
    for (let i=0; i<3 && poly.length; ++i) {
      const u = b.p[i], v = b.p[(i+1)%3], out = []
      const x = u[1]-v[1], y = v[0]-u[0], h = x*u[0]+y*u[1]
      let tail = poly.at(-1), d0 = x*tail[0]+y*tail[1]-h
      for (const head of poly) {
        const d1 = x*head[0]+y*head[1]-h
        if ((d0>=0)!==(d1>=0)) {
          const t = d0/(d0-d1)
          out.push([tail[0]+t*(head[0]-tail[0]),tail[1]+t*(head[1]-tail[1])])
        }
        if (d1>=0) out.push(head)
        tail = head
        d0 = d1
      }
      poly = out
    }
    if (poly.length<3) continue
    ++pairs
    for (const [x,y] of poly) {
      const height = a.x*x+a.y*y+a.z
      const clearance = b.x*x+b.y*y+b.z-height
      if (clearance<gap) {
        gap = clearance
        at = [x,y,height]
      }
    }
  }
  return {gap,at,pairs}
}

// Distance from a round pad to actual triangles. Use the projected
// interior when the perpendicular lands inside, otherwise the edges.
function padProbe(mesh,lo,hi) {
  const tiles = []
  for (const f of mesh.faces) {
    const [a,b,c] = f.map(i => mesh.points[i])
    if (lo.some((v,i) => Math.max(a[i],b[i],c[i])<v ||
        Math.min(a[i],b[i],c[i])>hi[i])) continue
    const n = unit(normal(a,b,c))
    const sides = [a,b,c].map((p,i) => {
      const t = subtract([b,c,a][i],p)
      return {p,t,length:dot(t,t),front:cross(n,t)}
    })
    tiles.push({n,sides})
  }
  return (point,r) => {
    let best = Infinity
    for (const {n,sides} of tiles) {
      const d = dot(n,subtract(point,sides[0].p))
      if (d*d>=best) continue
      let inside = true
      for (const {p,t,length,front} of sides) {
        const v = subtract(point,p)
        if (dot(v,front)<0) inside = false
        const u = Math.max(0,Math.min(1,dot(v,t)/length))
        const s = subtract(v,t.map(x => x*u))
        best = Math.min(best,dot(s,s))
      }
      if (inside) best = d*d
    }
    return Math.sqrt(best)-r
  }
}

export {liftGap,padProbe}
