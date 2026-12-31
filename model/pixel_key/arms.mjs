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
import {digit,move} from '../../model/pixel_roll/pickup.mjs'
import {grasp,data,path,target,objects} from './pickup.mjs'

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
    'model/pixel_key/notes/'+name+'.webp'],{input:pixels})
}
const upper=h=>handParts({shapes:[{...h.arm.upper,i:27}]},{color:'#597986'})
function pictures({phase,a,mm,s},parts,h,idle,right,left){
  const scene=[...parts,right]
  if(phase==='press'&&!a&&!s){
    render('reach',[...scene,left,leg,...upper(h),...upper(idle)],[.61,1.3,.12],[-215,80,330],1165,784,668)
    render('touch',scene,[1,-.46,.32],[0,2,84],370,600,616)
  }
  if(phase==='press'&&a===25)render(s?'jam':'clear',scene,[.095,1,.07],[7,0,46],105)
  if(phase==='lift'&&mm===180)render('hold',scene,[1.2,.8,.2],[0,0,mm+74],365,600,616)
  if(phase==='leave'&&!a)render('release',scene,[1,.56,.27],[0,0,58],330,600,616)
}

function verify({rows,centre,yaw,other,q},images){
  assert.equal(q.length,rows.length)
  const idle=reach('l',other,centre,yaw)
  const left=hand(idle)
  const native=[],failures=[],phases={},pocket={}
  let error=0,opposite=Infinity,clear=1,jump=0,previous,nail=1,loaded=1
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
    const bodies=objects(a,row.s)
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
        assert(skin.point&&skin.travel>=0&&skin.travel<.001&&rigid.gap>=0&&rigid.gap<.001,label+' missed '+finger+' '+[skin.travel,rigid.gap])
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
      totals.passed++
    }catch(e){
      failures.push({phase,i,a,mm,message:e.message})
      if(failures.length<5)console.error(e.message)
    }
    if(i%30===0)console.error(label,failures.length)
  }
  return {idle,native,result:{count:rows.length,phases,pocket,error,opposite,clear,nail,jump,loaded,
    rejected:failures.length,first:failures.slice(0,8)}}
}

if(process.argv[2]==='input'){
  const rows=path(+process.argv[3])
  process.stdout.write(JSON.stringify({rows,targets:rows.map(target),pivot:data.pivot,bearing:data.bearing}))
}else if(process.argv[2]==='check'){
  const inputs=JSON.parse(fs.readFileSync(0,'utf8'))
  process.stdout.write(JSON.stringify(verify(inputs,process.argv.includes('--images'))))
}
