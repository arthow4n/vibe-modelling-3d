// Test the entire grasp against simple pre-CAD envelopes and the final kit.
import {readFileSync, writeFileSync} from "node:fs"
import {reach} from "../../docs/objects/myoarm.mjs"
import {add, apply, rotate} from "../../docs/objects/myohand.mjs"
import {forearm} from "../../docs/objects/palm.mjs"
import {stock, subtract, checkSolid} from "../../docs/objects/solids.mjs"
import {witness} from "../../examples/fit/action.mjs"
import {inspectPose} from "../../examples/fit/scene.mjs"
import {selfClear, inspectSurface} from "../../examples/fit/hand-clearance.mjs"
import {snapshot} from "../../examples/fit/comparison.mjs"

const angle=t=>t*Math.PI/180
const turn=(m,v)=>apply(m,v)
const z=d=>rotate([0,0,1],angle(d))
const x=d=>rotate([1,0,0],angle(d))
const map=(mesh,fn)=>({faces:mesh.faces,points:mesh.points.map(fn)})
function block(bounds) {
  const b=stock()
  b.block(...bounds)
  return b.finish()
}

function sweep(section,count=128){
  const points=[],faces=[]
  for(let i=0;i<count;i++){
    const c=Math.cos(2*Math.PI*i/count),s=Math.sin(2*Math.PI*i/count)
    for(const [radius,height] of section){
      const r=radius??Math.min(40.5/Math.abs(c),(s>0?117.5:49.5)/Math.abs(s))
      points.push([c*r,s*r,height])
    }
  }
  const span=section.length
  for(let j=0;j<span;j++)for(let i=0;i<count;i++){
    const a=span*i+j,b=(a+span)%points.length,c=span*i+(j+1)%span,d=(c+span)%points.length
    faces.push([a,b,d],[a,d,c])
  }
  const mesh={points,faces}
  checkSolid(mesh)
  return mesh
}
function rough(){
  const section=[]
  for (const [r,h,base] of [[16.6,1.9,-90],[16.6,5.3,0],[13.25,5.3,90],[13.25,1.9,180]]){
    for(let i=0;i<=6;i++){
      const a=angle(base+15*i)
      section.push([r+.8*Math.cos(a),h+.8*Math.sin(a)])
    }
  }
  return [
    {name:"phone and floor",color:"#384957",mesh:block([-40.5,40.5,-83.5,83.5,-10,.7])},
    {name:"back",color:"#8cafa7",mesh:map(sweep([[18.75,.7],[null,.7],[null,7],[18.75,7]]),p=>add(p,[0,-34,0]))},
    {name:"loop",color:"#de8749",mesh:map(sweep(section),p=>add(p,[0,-34,0]))}
  ]
}

const ringOrigin=[0,-34,0], axis=[0,13.4,3.2]
function pose(src,i,base){
  const right=reach("r",src.poses[i],[0,0,0]),left=reach("l",src.left,[0,0,0])
  const hand={name:"middle finger hand",color:"#c78967",mesh:forearm(right,"elbow")}
  const other={name:"free hand",color:"#c78967",mesh:forearm(left,"elbow")}
  const p=src.origins?.[i]??src.start
  const swing=v=>add(ringOrigin,apply(z(src.yaw),add(axis,
    turn(x(-src.fold[i]),subtract(subtract(v,ringOrigin),axis)))))
  // basis is stored as rows. Position in room via its transpose.
  const columns=src.basis[0].map((_,j)=>src.basis.map(row=>row[j]))
  const world=v=>add(p,apply(columns,apply(z(src.diagonal),v)))
  const objects=base.map(part=>({...part,mesh:map(part.mesh,v=>world(part.name==='loop'?swing(v):v))}))
  const cloth=[{name:"leg",color:"#394654",mesh:block([-120,115,-120,160,-120,-13])}]
  cloth.push({name:"pocket",color:"#627184",mesh:block([-72,72,-60,105,54,56])})
  for(const item of cloth)item.mesh=map(item.mesh,v=>add(src.start,apply(columns,v)))
  const parts=[...objects,...cloth,hand,other]
  return {parts,hands:{[hand.name]:right,[other.name]:left},world,hand,objects}
}
const round=v=>Math.round(v*100)/100
function check(scene,i){
  const {parts,hands,hand,objects}=scene
  let problem
  try {inspectPose("sample "+i,parts,hands,.04)} catch(e){problem=e.message}
  const right=hands[hand.name]
  const target=inspectSurface(objects.find(p=>p.name==="loop").mesh)
  const all=right.shapes.map(s=>[s.name,round(target.bound(s,10))]).sort((a,b)=>a[1]-b[1])
  const hit=witness(right,hand.mesh,"middle",target,14)
  const gap=hit?[hit.gap,hit.palmar,hit.alignment].map(round):null
  console.log("sample",i,"self",round(Math.min(...selfClear(right))),"capsule",all[0],"skin gap, palmar, alignment",gap,"scene",problem??"clear")
}

const [source,location] = process.argv.slice(2)
const data=JSON.parse(readFileSync(source))
const kit=rough()
for(let i=0;i<data.poses.length;i++){
  const scene=pose(data,i,kit)
  check(scene,i)
  if(location)for(const [id,eye,span] of [["far",[1,.3,.3],780],["front",[1,.35,.08],260],["side",[.27,-1,.15],185],["palm",[-.4,1,-.2],175]]){
    const target=id==="far"?[0,0,-410]:scene.world([0,-34,11])
    const selected=id==="far"?scene.parts:scene.parts.filter(p=>p.name!=="pocket"&&(id==="front"||p.name!=="leg"))
    const image=snapshot(selected,{eye,target,span,width:520,height:450})
    writeFileSync(location+"/"+id+i+".rgba",Buffer.from(image.rgba,"base64"))
  }
}
