// Rebuild the complete scene on the native two-arm solution. Test the
// skin and every rigid finger, nail, palm, elbow and arm at each sample.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {reach} from '../../docs/objects/myoarm.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {handParts} from '../../docs/objects/myohand.mjs'
import {dot,subtract,stock} from '../../docs/objects/solids.mjs'
import {transverse} from '../../docs/objects/sections.mjs'
import {raster} from '../../docs/objects/orbit.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {inspectPose} from '../../examples/fit/scene.mjs'
import {digit,move,grasp,data,review,path,target,aimCheck,interruptions} from './pickup.mjs'

const block=stock()
block.block(-45,-10,-80,80,-82,131)
const leg={name:'leg',mesh:block.finish(),color:'#a7b3b0'}
const hand=h=>({name:h.side,mesh:forearm(h,'elbow'),color:'#c79274'})
const distance=(index,p)=>index.near({a:p,b:p,r:0},.01).gap
function room(mesh,mm){
  const skin=move(mesh,([x,y,z])=>[-y,mm-z,x])
  const lip=mm-83.4
  const cut=transverse(move(skin,([x,y,z])=>[y,x,z]),lip).flat()
  const inside=skin.points.filter(([,y])=>y>=lip).map(([x,,z])=>[x,z]).concat(cut)
  const width=cut.map(([x])=>x)
  return [inside.length?Math.max(...inside.map(([,z])=>z))-3.40:0,
          width.length?Math.max(...width)-Math.min(...width):0]
}
function render(name,parts,eye,target,span,w=720,h=480){
  const pixels=raster(parts,2*w,2*h,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','90',
    'model/pixel_roll/notes/'+name+'.webp'],{input:pixels})
}
const upper=h=>handParts({shapes:[{...h.arm.upper,i:27}]},{color:'#597986'})
function pictures({phase,a,mm},parts,h,idle,right,left){
  const scene=[...parts,right]
  if(phase==='press'&&!a){
    render('reach',[...scene,left,leg,...upper(h),...upper(idle)],[.61,1.3,.12],[-215,80,330],1165,784,668)
    render('touch',scene,[1,-.46,.32],[0,2,84],370,600,616)
    render('bar',scene.filter(o=>['ring','r'].includes(o.name)),[-1.2,.36,.25],[0,0,94],364,600,616)
    render('edge',scene,[.095,1,.07],[7,0,51],113)
  }
  if(phase==='press'&&a===70)render('raise',scene,[.10,1,.07],[10,0,51],120)
  if(phase==='lift'&&mm===180)render('hold',scene,[1.2,.8,.2],[0,0,mm+74],365,600,616)
  if(phase==='turn'){
    const moved=review.pose({page:'turn',at:90}).parts.map(o=>({...o,mesh:move(
      o.key==='ring'?review.raised(-90):o.mesh,([x,y,z])=>[z,-x,-y])}))
    render('turn',moved.concat(right),[.78,.78,.26],[0,0,61],274,600,616)
  }
  if(phase==='leave'&&a===0)render('release',scene,[1,.56,.27],[0,0,58],330,600,616)
}
// Enclose every swept stationary part. The outer chords are 125 and
// 75 mm in radius at their vertices. Their apothems still exceed 124
// and 74 mm. The central void stays within the 25.30 mm clear bore.
const bearing=data.bearing
function turnMesh(){
 const section=[[0,-10],[125,-10],[125,5.2],[75,5.2],[75,7.6],[25.3,7.6],[25.3,.6],[0,.6]]
 const points=[],faces=[]
 const n=192
 const loops=section.map(([r,z])=>{
  if(r===0)return Array(n).fill(points.push([0,bearing,z])-1)
  return Array.from({length:n},(_,j)=>points.push([r*Math.cos(2*Math.PI*j/n),bearing+r*Math.sin(2*Math.PI*j/n),z])-1)
 })
 for(let i=1;i<section.length;i++)for(let j=0;j<n;j++){
  const k=(j+1)%n,a=loops[i-1][j],b=loops[i-1][k],c=loops[i][k],d=loops[i][j]
  if(a!==b)faces.push([a,b,c])
  if(c!==d)faces.push([a,c,d])
 }
 return {points,faces}
}

function verify({rows,centre,yaw,other,q},images){
  assert.equal(q.length,rows.length)
  const idle=reach('l',other,centre,yaw)
  const left=hand(idle)
  const native=[],failures=[],phases={},pocket={}
  let turn,blocked,error=0,opposite=Infinity,clear=1,jump=0,previous,nail=1,loaded=1
  for(const [i,row] of rows.entries()){
    const {phase,p,mm=0,a,contacts=[]}=row
    const label=phase+' '+i
    const h=reach('r',q[i],centre,yaw),right=hand(h)
    native.push(h)
    const world=([x,y,z])=>[z,-x,mm-y]
    const aim=grasp(p)
    for(let j=1;j<h.P.length;j++)assert(Math.hypot(...subtract(world(aim.P[j]),h.P[j]))<.0002,label+' detached')
    if(previous){
      const delta=Math.max(...h.P.slice(1).map((v,j)=>Math.hypot(...subtract(v,previous.P[j+1]))))
      jump=Math.max(jump,delta)
    }
    previous=h
    const bodies={...review.base,ring:review.raised(-a)}
    const parts=Object.entries(bodies).map(([name,mesh])=>({name,mesh:move(mesh,world),color:data.colors[name]}))
    if(images&&(phase!=='leave'||i===rows.length-1))pictures(row,parts,h,idle,right,left)
    const dims=room(right.mesh,mm)
    pocket[phase]=dims.map((x,j)=>Math.max(x,pocket[phase]?.[j]||0))
    const totals=phases[phase]??={samples:0,contacts:0,passed:0}
    totals.samples++
    totals.contacts+=contacts.length
    try{
      const scene=inspectPose(label,[...parts,leg,right,left],{r:h,l:idle},.001)
      opposite=Math.min(opposite,scene.other)
      clear=Math.min(clear,scene.clearance)
      if(phase==='lift'||phase==='return')loaded=Math.min(loaded,scene.clearance)
      for(const {skin,rigid,shape,finger,key} of contacts){
        const index=scene.object(key).target
        const hit=world(skin.point)
        const visible=distance(inspectSurface(digit(right.mesh,finger)),hit)+distance(index,hit)
        const witness=index.near(h.shapes[shape],.01)
        const gap=witness.gap
        const d=Math.hypot(...subtract(witness.v,world(rigid.point)))
        const normal=[rigid.force[2],-rigid.force[0],-rigid.force[1]]
        const check=dot(normal,subtract(witness.v,witness.u))
        assert(check>0&&Math.abs(check-h.shapes[shape].r-gap)<.0001,label+' reversed reaction')
        assert(visible<.001&&gap>=0&&gap<.001&&d<.001,label+' contact '+[finger,key,visible,gap,d])
        error=Math.max(error,visible,gap,d)
      }
      for(const {name} of parts)nail=Math.min(nail,scene.object(name).target.bound(h.shapes[16],1))
      if(phase==='lift'&&mm===180){
        const rotated=review.pose({page:'turn',at:-5}).parts
        const edge=rotated.find(o=>o.key==='sleeve')
        const inner=move(right.mesh,([x,y,z])=>[-y,mm-z,x])
        blocked=inspectSurface(edge.mesh).against(inner).length>0
      }
      if(phase==='turn'){
        const hull={name:'sweep',mesh:move(turnMesh(),world)}
        const moving=parts.filter(o=>['ring','rotor'].includes(o.name))
        const clear=inspectPose(label,[...moving,hull,right,left],{r:h,l:idle},.001)
        const tip=aim.shapes[15]
        // The middle finger crosses the actual plane of the bow.
        const phi=(90+Math.asin(.8/Math.hypot(19.9,.1))*180/Math.PI+
          Math.atan2(.1,19.9)*180/Math.PI)*Math.PI/180
        const side=([,y,z])=>(z-data.pivot[2])*Math.cos(phi)-(y-data.pivot[1])*Math.sin(phi)
        const ends=[side(tip.a),side(tip.b)]
        const shut=inspectSurface(review.raised(-105))
        const arrested=shut.bound(aim.shapes[14],1)
        const crossing=shut.against(move(right.mesh,([x,y,z])=>[-y,mm-z,x])).length
        turn={clear:clear.clearance,ends,arrested,crossing}
        assert(ends[0]*ends[1]<0&&arrested<0&&crossing>0,JSON.stringify(turn))
      }
      totals.passed++
    }catch(e){
      failures.push({phase,i,a,mm,message:e.message})
      if(failures.length<5)console.error(e.message)
    }
    if(i%30===0)console.error(label,failures.length)
  }
  return {idle,native,result:{turn,blocked,count:rows.length,phases,pocket,error,opposite,clear,nail,jump,loaded,
    rejected:failures.length,first:failures.slice(0,8)}}
}

if(process.argv[2]==='input'){
  const heading=+process.argv[3],step=+process.argv[4]
  let rows=heading===99?aimCheck():path(heading,step)
  if(process.argv.includes('--quick')){
    rows=rows.filter(({phase,a,mm},i)=>phase==='lift'?mm%30===0:
      phase==='press'?a%20===0:phase==='brace'?i%2===0:
      ['ease','resume','turn'].includes(phase)?true:
      phase==='reach'?(i%3===0||i===Math.ceil(70/step)-1):false)
  }
  process.stdout.write(JSON.stringify({rows,targets:rows.map(target),controls:interruptions(),pivot:data.pivot,bearing:data.bearing}))
}else if(process.argv[2]==='check'){
  const inputs=JSON.parse(fs.readFileSync(0,'utf8'))
  process.stdout.write(JSON.stringify(verify(inputs,process.argv.includes('--images'))))
}
