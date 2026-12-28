// Millimetres. Rectangular stock can be united and cut before mapping
// the exposed faces to rounds or ramps. Shared knots avoid T-junctions.
function stock() {
  const regions = [], cuts = [new Set(), new Set(), new Set()]
  function split(axis, ...values) {
    for (const value of values) cuts[axis].add(+value.toFixed(7))
  }
  function block(x0,x1,y0,y1,z0,z1, on = true) {
    if (!(x0 < x1 && y0 < y1 && z0 < z1)) throw Error('Empty region')
    const bounds = [[x0,x1],[y0,y1],[z0,z1]]
    bounds.forEach((v,j) => split(j,...v))
    regions.push({bounds,on})
  }
  function band(axis,lo,hi,n) {
    for (let k=0; k<=n; ++k) split(axis,lo+(hi-lo)*k/n)
  }
  function finish(shape = (x,y,z) => [x,y,z]) {
    const axis = cuts.map(v => [...v].sort((a,b) => a-b))
    const [nx,ny,nz] = axis.map(v => v.length)
    const stride = [1,nx,nx*ny]
    const count = nx*ny*nz
    const inside = new Uint8Array(count)
    const ids = new Uint32Array(count)
    const points = [], faces = []
    for (const {bounds,on} of regions) {
      const [[a,b],[c,d],[e,f]] = bounds.map((v,j) =>
        v.map(x => axis[j].indexOf(+x.toFixed(7))))
      for (let k=e; k<f; ++k) for (let j=c; j<d; ++j) {
        const base = (k*ny+j)*nx
        inside.fill(+on, base+a, base+b)
      }
    }
    function vertex(id) {
      if (!ids[id]) {
        const i = id%nx, j = Math.floor(id/nx)%ny, k = Math.floor(id/(nx*ny))
        const v = shape(axis[0][i], axis[1][j], axis[2][k])
        if (!v.every(Number.isFinite)) throw Error('Invalid vertex')
        ids[id] = points.push(v)
      }
      return ids[id]-1
    }
    for (let i=0; i<count; ++i) if (inside[i]) {
      for (let j=0; j<3; ++j) for (const sign of [-1,1]) {
        if (inside[i+sign*stride[j]]) continue
        const base = sign < 0 ? i : i+stride[j]
        const u = stride[(j+1)%3], v = stride[(j+2)%3]
        const a = vertex(base), b = vertex(base+u)
        const c = vertex(base+u+v), d = vertex(base+v)
        if (sign > 0) faces.push([a,b,c],[a,c,d])
        else faces.push([a,c,b],[a,d,c])
      }
    }
    return {points,faces}
  }
  return {block,split,band,finish}
}

// Map nested square corners onto concentric arcs. Keep the flats fixed.
function roundCorner(u,v,du,dv) {
  const a = du*u, b = dv*v
  if (a<=0 || b<=0) return [u,v]
  const scale = Math.max(a,b)/Math.hypot(a,b)
  return [u*scale,v*scale]
}

function roundRect(x,y,x0,x1,y0,y1,r) {
  if (x<x0-1e-7 || x>x1+1e-7 || y<y0-1e-7 || y>y1+1e-7) return [x,y]
  const dx = x>(x0+x1)/2 ? 1 : -1, dy = y>(y0+y1)/2 ? 1 : -1
  const cx = dx>0 ? x1-r : x0+r, cy = dy>0 ? y1-r : y0+r
  const [u,v] = roundCorner(x-cx,y-cy,dx,dy)
  return [cx+u,cy+v]
}

function subtract(a,b) { return a.map((v,j) => v-b[j]) }
function cross(a,b) {
  return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
}
function dot(a,b) { return a[0]*b[0]+a[1]*b[1]+a[2]*b[2] }
function unit(a) {
  const k = Math.hypot(...a)
  return a.map(v => v/k)
}
function normal(a,b,c) { return cross(subtract(b,a),subtract(c,a)) }

function checkSolid({points,faces}) {
  const n = points.length, seen = new Set(), group = Array.from({length:n},(_,i) => i)
  function find(i) {
    while (group[i]!==i) {
      group[i] = group[group[i]]
      i = group[i]
    }
    return i
  }
  let volume = 0, area = 0
  for (const face of faces) {
    const [a,b,c] = face.map(i => points[i])
    const v = normal(a,b,c)
    const twice = Math.hypot(...v)
    if (!(twice>1e-9)) throw Error('Flat triangle '+JSON.stringify([a,b,c]))
    area += twice/2
    volume += dot(a,v)/6
    for (let k=0; k<3; ++k) {
      const i = face[k], j = face[(k+1)%3], key = i*n+j
      if (seen.has(key)) throw Error('Repeated edge '+points[i]+' to '+points[j])
      seen.add(key)
      group[find(i)] = find(j)
    }
  }
  for (const key of seen) {
    const opposite = (key%n)*n+Math.floor(key/n)
    if (!seen.has(opposite)) throw Error('Open boundary')
  }
  if (group.some((_,i) => find(i)!==find(0))) throw Error('Separate components')
  if (!(volume>0)) throw Error('Winding')
  const bounds = [0,1,2].map(j =>
    points.reduce(([a,b],v) => [Math.min(a,v[j]),Math.max(b,v[j])],[Infinity,-Infinity]))
  return {bounds,volume,area,triangles:faces.length,vertices:n,
    genus:1-(n-faces.length/2)/2}
}

// A stack of elliptical stations. The long axis is a cyclic permutation.
function oval(axis, rows, n=36, power=1) {
  const points = [], faces = []
  function point(a,b,c) {
    points.push(axis===0 ? [a,b,c] : axis===1 ? [c,a,b] : [b,c,a])
  }
  const curve = t => Math.sign(t)*Math.abs(t)**power
  rows.forEach(([a,b,c,r,h],j) => {
    for (let i=0; i<n; ++i) {
      const t = 2*Math.PI*i/n
      point(a,b+r*curve(Math.cos(t)),c+h*curve(Math.sin(t)))
      if (j) {
        const u = i+n*(j-1), v = (i+1)%n+n*(j-1)
        faces.push([u,v,v+n],[u,v+n,u+n])
      }
    }
  })
  for (const j of [0,rows.length-1]) {
    const m = points.length
    point(...rows[j])
    for (let i=0; i<n; ++i) {
      const u = i+j*n, v = (i+1)%n+j*n
      faces.push(j ? [m,u,v] : [m,v,u])
    }
  }
  return {points,faces}
}

export {stock,roundCorner,roundRect,oval,subtract,cross,dot,normal,unit,checkSolid}

// cad_inspection.review.compact_surface stores coordinates in 0.01 mm.
export function unpack(data) {
  function triples(a,divisor) {
    const out=[]
    for(let i=0;i<a.length;i+=3)out.push([a[i]/divisor,a[i+1]/divisor,a[i+2]/divisor])
    return out
  }
  return Object.fromEntries(Object.entries(data).map(([id,[p,t]])=>
    [id,{points:triples(p,100),faces:triples(t,1)}]))
}
