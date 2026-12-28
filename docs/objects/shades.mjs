// Fitted folded shape for judging reach and lid sweep. No frame scan.
import {oval,cross,dot} from './solids.mjs'

const {cos,sin,abs,sign,PI,sqrt}=Math
function curved(signX,rows,n=68) {
  const mesh={points:[],faces:[]}
  const bend=(x,z)=>-34.45+(110-sqrt(110**2-x*x))+(z-30)*.051
  for(const [w,h,depth] of rows){
    for(let i=0;i<n;i++){
      const t=2*PI*i/n
      const u=sign(cos(t))*abs(cos(t))**.69
      const v=sign(sin(t))*abs(sin(t))**.69
      const x=signX*(39.25+u*w*(.99+.075*v)-v*1.95)
      const z=32.01+v*h+.85*u-1.6*u*u*v
      mesh.points.push([x,depth+bend(x,z),z])
    }
  }
  for(let j=0;j<rows.length;j++)for(let i=0;i<n;i++){
    const a=j*n+i,b=j*n+(i+1)%n,c=(b+n)%mesh.points.length,d=(a+n)%mesh.points.length
    mesh.faces.push(...(signX>0?[[a,b,c],[a,c,d]]:[[a,c,b],[a,d,c]]))
  }
  return mesh
}
export function eyewear(){
  const parts=[]
  const ink='#562d20',gold='#e19861',lens='#253f42'
  function part(name,mesh,color=ink,kind='gloss'){
    // Mirroring and tracing a temple backwards both reverse winding.
    // Keep normals outward for the fingertip contact calculation.
    const {faces,points:p}=mesh
    if(faces.reduce((s,[i,j,k])=>s+dot(p[i],cross(p[j],p[k])),0)<0){
      mesh.faces=faces.map(([i,j,k])=>[i,k,j])
    }
    parts.push({name,kind,color,mesh})
  }
  const bridge=(x,n)=>[x,-30.33+x*x*.004,46.55-x*x*.013,2.52,n]
  part('bridge',oval(0,[-10,-7,-4,-1,1,4,7,10].map(x=>bridge(x,2.15+.03*abs(x))),24,.69))
  for(let s of [-1,1]){
    part('rim',curved(s,[[32.6,26.8,0],[33.5,27.18,.87],[33.5,27.18,4.47],[32.6,26.91,5.3],
      [29.95,23.96,5.3],[29.21,23.55,4.32],[29.21,23.55,1.04],[29.82,24.02,0]]))
    part('lens',curved(s,[[.02,.02,1],[9,7,1],[18,14,1],[24,18,1],[29.55,23.9,1],
      [29.55,23.9,3.55],[24,18,3.55],[18,14,3.55],[9,7,3.55],[.02,.02,3.55]]),lens)
    part('nose pad',oval(2,[[26,s*14,-27.9,1.5,1.25],[29,s*12.7,-26,2,4.9],[36,s*10.4,-25.6,2.9,5.6],
      [42,s*9.3,-26.4,2.9,4.4],[44,s*8,-29,2.3,1.4]],22,.82))
    part('corner',oval(1,[[-12.6,45,68*s,3.58,2.1],[-10,45,69*s,5.95,4.5],[-3,45,71.5*s,5.95,3.65],[1,45,71.5*s,5.85,3.36]],24,.52))
    part('pin',oval(2,[[39.3,s*71,1,2.25,2.25],[50.5,s*71,1,2.25,2.25]],20),gold)
    part('stud',oval(0,[73.7,75.2,75.43].map(x=>[s*x,-6,45,1.5,1.5]),18),gold)
    const tab=([x,y,z,a,b])=>[s*x,y,z-s*5.45*Math.max(0,Math.min(1,(60-x)/32, (x+64)/20)),a,b]
    const lag=s>0?0:8
    const path=[[72.1,.1,45,1,2.5],[71.7,2.5,45,2.8,5.6],[69,4.4,44,3.22,5.45],[61,7.8,42,3,5.2],
      [48,10.8+.15*lag,39,2.35,4.6],[33,13+lag*.29,37,2.33,4],[12,16+lag*.65,35,2.35,3.8],
      [-9,18.3+lag*.85,34.4,2.45,3.7],[-23,20+lag,34.1,2.62,3.83],[-31,21+lag,33,2.7,4.16],
      [-39,22+lag,30,2.9,4.45],[-48,22.7+lag,25,3,4.6],[-57,23+lag,18,2.91,4.54],[-61,23+lag,15,2.46,3.47],[-63,23+lag,14,1.3,1.65]]
    part('arm',oval(0,path.map(tab),26,.75))
  }
  return parts
}
// Solve for the pitch at which the arm and both rims can bear on
// the floor. A construction pose, with no measured mass distribution.
export function pitch(parts) {
  const feet=name=>parts.filter(a=>a.name===name).flatMap(a=>a.mesh.points)
  const arms=feet('arm'),rims=feet('rim')
  let lo=-PI/6,hi=0
  for(let i=0;i<32;i++){
    const a=(lo+hi)/2
    const low=cloud=>Math.min(...cloud.map(([,y,z])=>y*sin(a)+z*cos(a)))
    if(low(arms)<low(rims))lo=a
    else hi=a
  }
  return (lo+hi)/2
}

export function rested(phi=null) {
  const parts=eyewear()
  if(phi===null)phi=pitch(parts)
  const c=cos(phi),s=sin(phi)
  for(const {mesh:m} of parts) m.points=m.points.map(([x,y,z])=>[x,y*c-z*s,y*s+z*c])
  const p=parts.flatMap(a=>a.mesh.points)
  const yy=p.map(a=>a[1])
  const yShift=-(Math.min(...yy)+Math.max(...yy))*.5
  const bottom=Math.min(...p.map(a=>a[2]))
  for(const {mesh:m}of parts)m.points=m.points.map(([x,y,z])=>[x,y+yShift,z+4.8-bottom])
  return parts
}

// Nominal rounded liner to the seam. See the triangle check in sweep.mjs.
const hinge=45.8, seam=34.5
function side(x,y) {
  const {max,min,hypot}=Math
  const u=abs(x)-72, v=abs(y)-32
  return 5.2-hypot(max(u,0),max(v,0))-min(0,max(u,v))
}

export function excursion(parts,reverse,shift=0) {
  const {max,min,hypot}=Math
  let front=Infinity,wall=Infinity,swing=Infinity,roof=Infinity
  for(const {mesh} of parts)for(const [x,a,z] of mesh.points) {
    const y=(reverse?-a:a)+shift
    // In lid coordinates y reaches its minimum when local z reaches
    // the seam. No later angle matters once the point is below the rim.
    const nearest=hinge-hypot(hinge-y,max(z-seam,0))
    front=min(front,37.2+nearest)
    wall=min(wall,side(x,y))
    swing=min(swing,side(x,nearest))
    roof=min(roof,64.2-z)
  }
  return {front,wall,swing,roof}
}
