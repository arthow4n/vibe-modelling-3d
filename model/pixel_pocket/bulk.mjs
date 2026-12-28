// Integrate height over projected triangles, clipped at the case back.
// Only the swivelling mechanism and its mounting pieces count here.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {scenes as previous} from '../../docs/objects/pixel.mjs'
import {scenes as current} from '../../docs/objects/pocket.mjs'

const read=n=>unpack(JSON.parse(fs.readFileSync(
  new URL('../../docs/objects/pixel-'+n+'.json',import.meta.url))))
function above({points,faces},floor){
  let volume=0
  for(const face of faces){
    const row=[]
    for(let i=0;i<3;i++){
      const a=points[face[i]],b=points[face[(i+1)%3]]
      if(a[2]>=floor)row.push(a)
      if((a[2]>=floor)!==(b[2]>=floor)){
        const t=(floor-a[2])/(b[2]-a[2])
        row.push(a.map((x,j)=>x+(b[j]-x)*t))
      }
    }
    for(let i=2;i<row.length;i++){
      const a=row[0],b=row[i-1],c=row[i]
      const area2=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
      volume+=area2*(a[2]+b[2]+c[2]-3*floor)/6
    }
  }
  return Math.abs(volume)
}
for(const [n,view,at] of [['grip',previous,0],['pocket',current,5.85]]){
  const scene=view(read(n))({key:'case',at})
  const parts=scene.parts.filter(p=>p.kind==='print'&&
    !['soft case','TPU case','camera trim'].includes(p.name))
  for(const part of parts){
    const z=part.mesh.points.map(p=>p[2])
    console.log(part.name, Math.max(...z).toFixed(2),'mm high,',
      above(part.mesh,0).toFixed(1),'mm³ above back')
  }
  console.log(n, 'volume above Z=0, 3, 6 in cm³',
    [0,3,6].map(z=>(parts.reduce((sum,p)=>sum+above(p.mesh,z),0)/1000).toFixed(2)))
}
