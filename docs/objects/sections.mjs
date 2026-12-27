// Slice a closed triangle mesh normal to X. Link segments by original
// edge, so even very close loops stay separate. Coordinates are Y and Z.
function transverse(mesh,x) {
  const edges=new Map(),segments=[]
  function key(i,j) { return i<j?i*mesh.points.length+j:j*mesh.points.length+i }
  for(const f of mesh.faces) {
    const ids=[]
    for(let i=0;i<3;i++) {
      const u=f[i],v=f[(i+1)%3]
      const a=mesh.points[u],b=mesh.points[v]
      if((a[0]<x)===(b[0]<x)) continue
      const t=(x-a[0])/(b[0]-a[0]),id=key(u,v)
      if(!edges.has(id))edges.set(id,{
        point:[a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t],next:[]})
      ids.push(id)
    }
    if(!ids.length)continue
    for(let i=0;i<2;i++)edges.get(ids[i]).next.push(ids[1-i])
  }
  const done=new Set()
  for (const [seed] of edges) {
    if (done.has(seed)) continue
    const loop=[]
    let i=seed
    do {
      const {point,next}=edges.get(i)
      if(next.length!==2)throw Error('Open cut')
      loop.push(point)
      done.add(i)
      i=next.find(j=>!done.has(j))
    } while (i!==undefined)
    segments.push(loop)
  }
  return segments
}

function bands(loops,y) {
  const values=[]
  for(const loop of loops) {
    let last=loop.at(-1)
    for (const p of loop) {
      if((p[0]<y)!==(last[0]<y)) {
        const f=(y-p[0])/(last[0]-p[0])
        values.push(p[1]+f*(last[1]-p[1]))
      }
      last=p
    }
  }
  values.sort((a,b)=>a-b)
  return Array.from({length:values.length/2},(_,i)=>values.slice(i*2,i*2+2))
}

function palmSection(palm,shell,x,y) {
  const skin=transverse(palm,x),wall=transverse(shell,x)
  const contact=[]
  for(const [a,b] of bands(skin,y))for(const [c,d] of bands(wall,y)){
    const low=Math.max(a,c), high=Math.min(b,d)
    if(high>low)contact.push([low,high])
  }
  const span=contact.reduce((s,[a,b])=>s+b-a,0)
  return {skin,wall,contact,span}
}

export {transverse,bands,palmSection}
