// Render the authored motion between displayed ticks. Never interpolate
// mesh vertices, contacts or test results. Samples are still not a sweep
// proof, especially for a very thin wall or a rapidly reversing motion.
function travel(before,after){
  let worst=0
  const none=[0,0,0]
  if(after.length!==before.length)throw Error('Changed part count during motion')
  for(const [i,a] of before.entries()){
    const b=after[i],p=a.mesh.points,q=b.mesh.points
    if(a.name!==b.name||p.length!==q.length)throw Error('Changed material on '+a.name)
    const u=a.shift??none,v=b.shift??none
    const dx=u[0]-v[0],dy=u[1]-v[1],dz=u[2]-v[2]
    for(let j=0;j<p.length;j++){
      const x=p[j][0]-q[j][0]+dx,y=p[j][1]-q[j][1]+dy,z=p[j][2]-q[j][2]+dz
      worst=Math.max(worst,x*x+y*y+z*z)
    }
  }
  return Math.sqrt(worst)
}

export function refine(spec,{surface,degrees}){
  const {label,frame}=spec
  if(!(typeof frame==='function'&&Number.isFinite(surface)&&surface>0&&
       Number.isFinite(degrees)&&degrees>0))throw Error(label+' needs surface, degrees and a pose function')
  const changes=new Set([spec,...spec.regrips??[]].flatMap(h=>[h.acquire,h.release]))
  let extra=0,peak=0
  function walk(a,b,minimum,visit,depth=0){
    const mm=travel(a.parts,b.parts)
    let angle=0
    for(const [name,h] of Object.entries(a.hands)){
      const q=b.hands[name].arm.q
      for(const [i,x] of h.arm.q.entries())angle=Math.max(angle,Math.abs(x-q[i])*180/Math.PI)
    }
    if(depth>=minimum&&mm<=surface&&angle<=degrees){
      peak=Math.max(peak,mm)
      return
    }
    if(depth>=8)throw Error(label+' unresolved motion at '+a.at+'–'+b.at)
    const at=(a.at+b.at)/2,mid=frame(at)
    if(mid.at!==at)throw Error(label+' wrong intermediate setting at '+at)
    walk(a,mid,minimum,visit,depth+1)
    visit(mid)
    extra++
    walk(mid,b,minimum,visit,depth+1)
  }
  function between(a,b,visit){
    if(b.at!==a.at+1)throw Error(label+' expected adjacent public settings')
    // At least halves between every tick and quarters on both sides
    // of each handoff. Check every finer sample with the same witnesses.
    const near=changes.has(a.at)||changes.has(b.at)
    walk(a,b,near?2:1,visit)
  }
  return {between,report:()=>({extra,maxSurfaceStep:peak})}
}
