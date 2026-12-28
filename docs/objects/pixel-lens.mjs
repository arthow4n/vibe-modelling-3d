// Pinhole at the camera glass, portrait 3:4 crop and rectilinear diagonal
// field. World X points right in rear view so flip X for the viewfinder.
// See model/pixel_grip/camera.md for the two different visibility checks.
export const lenses={
  wide:{x:-23,y:55.5,field:82},
  ultra:{x:-7.4,y:55.5,field:123}
}

function clip(poly,i,bound,sign){
  const next=[]
  let a=poly.at(-1),d=sign*(a[i]-bound)
  for(const p of poly){
    const e=sign*(p[i]-bound)
    if((e<0)!==(d<0)){
      const t=d/(d-e)
      next.push(a.map((x,j)=>x+(p[j]-x)*t))
    }
    if(e>=0)next.push(p)
    d=e
    a=p
  }
  return next
}

// Clip actual triangles. A long edge can mask the lens even with all
// three vertices outside the field. Output coordinates are in [0,1].
export function frame(mesh,{x,y,field,z=0}){
  const slope=Math.tan(field*Math.PI/360)
  const proj=([u,v,w])=>[.5+(x-u)/(1.2*slope*(w-z)),.5+(y-v)/(1.6*slope*(w-z))]
  const near=z+.01
  const projected=mesh.points.map(p=>p[2]>=near?proj(p):null)
  const paths=[]
  let top=1
  for(const f of mesh.faces){
    const a=projected[f[0]],b=projected[f[1]],c=projected[f[2]]
    if(!a&&!b&&!c)continue
    let poly
    if(a&&b&&c){
      if(a[1]>1&&b[1]>1&&c[1]>1)continue
      poly=[a,b,c]
    }else{
      poly=clip(f.map(k=>mesh.points[k]),2,near,1).map(proj)
    }
    for(let i=0;i<2&&poly.length;i++){
      poly=clip(poly,i,0,1)
      if(poly.length)poly=clip(poly,i,1,-1)
    }
    if(poly.length<3)continue
    let area=0,last=poly.at(-1)
    for(const p of poly){
      area+=last[0]*p[1]-last[1]*p[0]
      last=p
    }
    if(Math.abs(area)<1e-12)continue
    for(const p of poly)top=Math.min(top,p[1])
    paths.push(area>0?poly:poly.reverse())
  }
  return {paths,top}
}
