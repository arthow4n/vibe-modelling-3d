// Pass the actual near-contact locations in the review to grip.py.
// Assumed closure at these points is a sensitivity, not measured pressure.
import fs from 'node:fs'
import {grasp,pickup,scenes,unpack} from '../../docs/objects/dental-cup.mjs'
import {flesh} from '../../docs/objects/palm.mjs'
import {subtract,unit} from '../../docs/objects/solids.mjs'
import {meshIndex} from '../../examples/fit/hand-clearance.mjs'

const file=new URL('../../docs/objects/dental-cup.json',import.meta.url)
const pieces=unpack(JSON.parse(fs.readFileSync(file)))
const build=scenes(pieces)
const [lower,upper]=grasp(1)

function contacts(h,part) {
  const mesh=flesh(h)
  const pts=mesh.points.slice()
  // Include face centres and edge midpoints as well as skin vertices.
  for(const [a,b,c] of mesh.faces){
    const row=[a,b,c]
    pts.push(mesh.points[a].map((x,i)=>(x+mesh.points[b][i]+mesh.points[c][i])/3))
    row.forEach((v,j)=>{
      const w=row[(j+1)%3]
      if(v<w)pts.push(mesh.points[v].map((x,i)=>(x+mesh.points[w][i])/2))
    })
  }
  const near=meshIndex(part)
  const matches=[]
  for(const a of pts){
    const {v,u,gap}=near({a,b:a,r:0},1.25)
    if(v&&gap>1e-6)matches.push([v,unit(subtract(v,u)),gap])
  }
  return matches.sort((a,b)=>a[2]-b[2])
}

const out={
  cup:contacts(lower,pieces.fixed).filter(([p])=>p[1]>0),
  hood:contacts(upper,pieces.lid)
}
for(const [i,name] of ['handle','paste'].entries()){
  const m=build('reach',i+1).parts.find(p=>p.name===name)
  out[name]=contacts(pickup(i===1).moving,m.mesh)
}
console.log(JSON.stringify(out))
