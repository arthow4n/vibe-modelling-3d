// Test the entire grasp against simple pre-CAD envelopes and the final kit.
import {readFileSync, writeFileSync} from "node:fs"
import {reach} from "../../docs/objects/myoarm.mjs"
import {add, apply, rotate} from "../../docs/objects/myohand.mjs"
import {forearm} from "../../docs/objects/palm.mjs"
import {stock, subtract, checkSolid, unpack} from "../../docs/objects/solids.mjs"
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

function sweep(section,count=128,cy=-34){
  const points=[],faces=[]
  for(let i=0;i<count;i++){
    const c=Math.cos(2*Math.PI*i/count),s=Math.sin(2*Math.PI*i/count)
    for(const [radius,height] of section){
      const r=radius??Math.min(40.5/Math.abs(c),(s>0?83.5-cy:83.5+cy)/Math.abs(s))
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

function pressure(src,i){
  const h=4.2+src.lift*i/4, t=6.-4.2*i/4
  const centre=src.centre, section=[]
  for(let k=0;k<36;k++)section.push([15.8+1.8*Math.cos(angle(10*k)),h+1.8*Math.sin(angle(10*k))])
  function at(profile){return map(sweep(profile,128,centre[1]),p=>add(p,centre))}
  const disk=at([[12.8,.6],[12.8,t],[.5,t],[.5,.6]])
  // Fill the bore and triangulate the flat faces to the centre.
  const points=[],faces=[]
  for(let j=0;j<128;j++){
    points.push(disk.points[4*j],disk.points[4*j+1])
    const a=2*j,b=(a+2)%256
    faces.push([a,b,b+1],[a,b+1,a+1],[a,256,b],[a+1,b+1,257])
  }
  points.push(add(centre,[0,0,.6]),add(centre,[0,0,t]))
  checkSolid({points,faces})
  return [
    {name:"phone and floor",color:"#384957",mesh:block([-40.5,40.5,-83.5,83.5,-10,.6])},
    {name:"back",color:"#8cafa7",mesh:at([[25.,.6],[null,.6],[null,7],[25.,7]])},
    {name:"floor",color:"#dbb960",mesh:{points,faces}},
    {name:"loop",color:"#de8749",mesh:at(section)}
  ]
}

function withdraw(src,i){
  const [x0,x1,y0,y1]=src.lane
  const shell=stock()
  shell.block(-40.5,40.5,-83.5,83.5,-10,7)
  shell.block(x0,x1,y0,y1,.7,7,false)
  const section=[]
  for(let k=0;k<72;k++)section.push([15.8+1.8*Math.cos(angle(5*k)),1.8*Math.sin(angle(5*k))])
  return [
    {name:"back",color:"#8cafa7",mesh:shell.finish()},
    {name:"loop",color:"#de8749",mesh:map(sweep(section),p=>add(p,src.motion[i].eye))}
  ]
}

function threshold(src,i){
  const {parts,angle}=src.motion[i]
  const shell=stock(), frame=stock()
  for (const rect of parts.slice(0,-1))shell.block(...rect)
  for (const rect of src.frame)frame.block(...rect)
  const lift=v=>add(src.centre,turn(z(src.yaw),turn(x(angle),v)))
  return [
    {name:"back",color:"#8cafa7",mesh:shell.finish()},
    {name:"floor",color:"#dbb960",mesh:block(parts.at(-1))},
    {name:"loop",color:"#de8749",mesh:map(frame.finish(),lift)}
  ]
}

function reference(src,i){
  const c=src.control,R=c.radius,r=c.tube, section=[]
  for(let k=0;k<72;k++)section.push([R+r*Math.cos(angle(5*k)),r*Math.sin(angle(5*k))])
  function locate(p){return add(c.pivot,turn(z(src.yaw),turn(x(-src.fold[i]),add(p,[0,-R,0]))))}
  return [
    {name:"phone",color:"#315064",mesh:block(c.body)},
    {name:"base",color:"#454954",mesh:block(c.mount)},
    {name:"hinge",color:"#8494ab",mesh:block(c.hinge)},
    {name:"loop",color:"#d5a25e",mesh:map(sweep(section),locate)}
  ]
}

const fitted=process.argv.includes("--fitted")?
  JSON.parse(readFileSync(new URL("../../docs/objects/pixel-harbour.json",import.meta.url))):null
const ringOrigin=[0,fitted?.bearing??-34,0]
const axis=fitted?subtract(fitted.pivot,ringOrigin):[0,13.4,3.2]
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
  const objects=base.map(part=>({...part,mesh:map(part.mesh,v=>world(part.name==='loop'&&!src.centre&&!src.control?swing(v):v))}))
  const cloth=[{name:"leg",color:"#394654",mesh:block([-120,115,-120,160,-120,-13])}]
  cloth.push({name:"pocket",color:"#627184",mesh:block([-72,72,-60,105,54,56])})
  for(const item of cloth)item.mesh=map(item.mesh,v=>add(src.start,apply(columns,v)))
  const parts=[...objects,...(src.room==="open"?[]:cloth),hand,other]
  return {parts,hands:{[hand.name]:right,[other.name]:left},world,hand,objects}
}
const round=v=>Math.round(v*100)/100
function check(scene,i,src){
  const {parts,hands,hand,objects}=scene
  let problem
  try {inspectPose("sample "+i,parts,hands,.04)} catch(e){problem=e.message}
  const right=hands[hand.name]
  const measurements={}
  for(const name of (objects.some(o=>o.name==="floor")?["floor","loop"]:["loop"])){
  const target=inspectSurface(objects.find(p=>p.name===name).mesh)
  const all=right.shapes.map(s=>[s.name,round(target.bound(s,10))]).sort((a,b)=>a[1]-b[1])
  const hit=witness(right,hand.mesh,"middle",target,14)
  const gap=hit?[hit.gap,hit.palmar,hit.alignment].map(round):null
  measurements[name]={gap,nearest:all[0],middle:all.find(([n])=>n.startsWith("distph3_"))}
  if((fitted||src.control)&&hit){
    const local=v=>turn(z(-src.diagonal),
      src.basis[0].map((_,j)=>src.basis.reduce((s,row,k)=>s+row[j]*v[k],0)))
    const n=turn(z(-src.yaw),local(hit.into))
    const point=local(subtract(hit.v,src.origins?.[i]??src.start))
    const pivot=fitted?add(ringOrigin,turn(z(src.yaw),axis)):src.control.pivot
    const p=turn(z(-src.yaw),subtract(point,pivot))
    // Component of p cross n along the opening (-X) axis. No pad traction.
    measurements[name].normal=n.map(round)
    measurements[name].openingArm=round(p[2]*n[1]-p[1]*n[2])
  }
  if(src.lane&&hit){
    const n=src.basis[0].map((_,j)=>src.basis.reduce((s,row,k)=>s+row[j]*hit.into[k],0))
    const [x,y,z0]=turn(z(-src.diagonal),n)
    const s=src.motion[i].slope, drive=(-y+s*z0)/Math.hypot(s,1)
    const reaction=Math.sqrt(Math.max(0,1-drive*drive))
    measurements[name].normal=[x,y,z0].map(round)
    measurements[name].drive=[0,.15,.3,.45].map(mu=>round(drive-mu*reaction))
    console.log("actual into", measurements[name].normal,"guide margin mu 0/.15/.3/.45",
      measurements[name].drive)
  }
  console.log("sample",i,name,"self",round(Math.min(...selfClear(right))),"capsule",all[0],"skin gap, palmar, alignment",gap,"scene",problem??"clear")
  }
  return {sample:i,problem:problem??null,measurements}
}

const [source,location] = process.argv.slice(2)
const data=JSON.parse(readFileSync(source))
const kit=fitted?Object.entries(unpack(fitted.meshes)).map(([name,mesh])=>({
  name,mesh,color:fitted.colors[name]})):rough()
const observations=[]
for(let i=0;i<data.poses.length;i++){
  const scene=pose(data,i,data.control?reference(data,i):data.frame?threshold(data,i):data.lane?withdraw(data,i):data.centre?pressure(data,i):kit)
  observations.push(check(scene,i,data))
  if(location&&!location.startsWith("--"))for(const [id,eye,span] of [["far",[1,.3,.3],780],["front",[1,.35,.08],260],["side",[.27,-1,.15],185],["palm",[-.4,1,-.2],175]]){
    const target=id==="far"?[0,0,-410]:scene.world([0,data.centre?.[1]??-34,11])
    const selected=id==="far"?scene.parts:scene.parts.filter(p=>p.name!=="pocket"&&(id==="front"||p.name!=="leg"))
    const image=snapshot(selected,{eye,target,span,width:520,height:450})
    writeFileSync(location+"/"+id+i+".rgba",Buffer.from(image.rgba,"base64"))
  }
}
if(process.argv.includes("--log")){
  const to=process.argv[process.argv.indexOf("--log")+1]
  writeFileSync(to,JSON.stringify({input:data,observations},null,2)+"\n")
}
