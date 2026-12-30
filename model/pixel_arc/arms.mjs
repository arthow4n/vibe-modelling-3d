// Send wrist targets to the locked MyoSim chain. Bring its independent
// shoulder and elbow solutions back to the actual Arc display surfaces.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import fs from 'node:fs'
import {reach} from '../../docs/objects/myoarm.mjs'
import {handParts,flexor} from '../../docs/objects/myohand.mjs'
import {transverse} from '../../docs/objects/sections.mjs'
import {raster} from '../../docs/objects/orbit.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {dot,stock,subtract} from '../../docs/objects/solids.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {between,inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {inspectPose} from '../../examples/fit/scene.mjs'
import {intact} from '../pixel_three/audit.mjs'
import * as arc from './engage.mjs'

export function replay({data,digit,distance,entries,path,review},folder){


// Explicit independent finger coordinates for native replay of reaching().
// Anchors, all joints and actual centres are cross checked on return.
function target({p,mm=0}){
  const h=reaching(p)
  const {ext,curl,bend=8,thumb=[.2,-.25,-.2,0],index=0,ring=0,little=[0,-.055-.09*ext,.03,.015]}=p
  const fingers=[...thumb,
    .205-.11*ext+index,.143+.057*ext,.16+.45*index,.06+.2*index,
    .32-.065*ext+.03*curl,.02,.07+.014*bend-.148*ext+.25*curl,.01+.011*bend-.098*ext+.17*curl,
    .095-.06*ext+ring,-.046-.006*ext,.10+.45*ring,.060+.2*ring,...little]
  return {position:h.P[1],axes:h.M[1],fingers,mm}
}
const local=([x,y,z])=>[-y,-z,x]
const move=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const limb=h=>({shapes:[...h.shapes,h.arm.upper,h.arm.ulna]})
const hands=h=>({name:h.side,mesh:forearm(h,'elbow'),color:'#c79274'})
const input=()=>JSON.parse(fs.readFileSync(0,'utf8'))
const output=x=>process.stdout.write(JSON.stringify(x))

function figure(name,parts,eye,target,span,w=720,h=480){
  const pixels=raster(parts,2*w,2*h,eye,{target,span})
  execFileSync('convert',['-size',2*w+'x'+2*h,'-depth','8','rgba:-',
    '-background','#edf2ee','-alpha','remove','-resize',w+'x'+h,'-quality','90',
    folder+name+'.webp'],{input:pixels})
}
const block=stock()
block.block(-45,-10,-80,80,-82,131)
const backing=block.finish()
const leg=inspectSurface(backing)

// As in the three-grip comparison, clip each hand triangle at the mouth.
// The USB end begins level with the opening. The dummy rises past it.
function room(mesh,mm){
  const skin=move(mesh,([x,y,z])=>[y,x,z])
  const lip=mm-83.4
  const cut=transverse(skin,lip).flat()
  const outline=skin.points.filter(([y])=>y>=lip).map(([,x,z])=>[x,z]).concat(cut)
  const width=cut.map(([x])=>x)
  return [outline.length?Math.max(...outline.map(([,z])=>z))-3.40:0,
          width.length?Math.max(...width)-Math.min(...width):0]
}

function render(row,parts,right,left,last){
  const {phase,p,mm=0}=row,a=p.a
  const pair=[hands(right),hands(left)]
  const scene=[...parts,pair[0]]
  if(phase==='hook'&&a===0){
    const upper=[right,left].flatMap(h=>handParts({shapes:[{...h.arm.upper,i:27}]},{color:'#597986'}))
    figure('reach',[...scene,pair[1],...upper,{mesh:backing,color:'#a7b3b0'}],
      [.61,1.3,.12],[-215,80,330],1165,784,668)
    figure('hook',scene,[1,-.46,.32],[0,2,84],370,600,616)
    const cut=scene.filter(o=>!['plate','sleeve','dummy','shield'].includes(o.name))
    figure('palm',cut,[-1.2,.36,.25],[0,0,94],364,600,616)
    figure('edge',scene,[.095,1,.07],[7,0,51],113)
  }
  if(phase==='redirect'&&row.yaw===90)figure('steer',scene,[1.15,.42,.25],[0,0,66],300,600,616)
  if(phase==='out'&&last)figure('release',scene,[1,.56,.27],[0,0,58],330,600,616)
  if(phase==='raise'&&mm===110)figure('hold',scene,[1.2,.8,.2],[0,0,mm+74],365,600,616)
  if(phase==='free'&&p.y< -14){
    const turned=review.pose({page:'turn',at:90})
    const parts=turned.parts.map(o=>({...o,mesh:move(o.mesh,([x,y,z])=>[z,-x,-y])}))
    figure('turn',parts.concat(pair[0]),[.78,.78,.26],[0,0,61],274,600,616)
  }
  if(phase==='out'&&Math.abs(row.p.y+20)<.5)figure('leave',scene,[.4,1.4,.08],[13,0,55],229,600,616)
}

function verify({rows,centre,yaw,other,q},images){
  assert.equal(q.length,rows.length)
  const idle=reach('l',other,centre,yaw)
  const left=hands(idle)
  intact(idle,left.mesh,'left',true)
  const idleTree=inspectSurface(left.mesh)
  let crossings=0,opposite=Infinity,back=Infinity,error=0,drive=Infinity
  const pocket={}
  let steering
  assert(!leg.against(left.mesh).length)
  let bound=1,worst,strict,guide,open,clamped,free,blocked
  const native=[],checks=[]
  for(const [i,row] of rows.entries()){
    const {p,phase,mm=0,hit,pads=[]}=row
    const label=phase+' '+i
    const h=reach('r',q[i],centre,yaw)
    native.push(h)
    const right=hands(h)
    intact(h,right.mesh,label,true)
    const gap=between(limb(h),limb(idle))
    assert(gap>0&&!idleTree.against(right.mesh).length,label+' hand collision')
    opposite=Math.min(opposite,gap)
    const toPart=([x,y,z])=>[-y,mm-z,x]
    const skin=move(right.mesh,toPart)
    const body=inspectSurface(skin),idlePart=move(left.mesh,toPart)
    assert(!leg.against(right.mesh).length,label+' hand through leg')
    const dims=room(skin,mm)
    if(phase==='hook'&&p.a===0)pocket.touch=dims
    pocket[phase]=dims.map((x,j)=>Math.max(x,pocket[phase]?.[j]||0))
    const aim=reaching(p)
    for(let j=1;j<h.P.length;j++)assert(Math.hypot(...subtract(toPart(h.P[j]),aim.P[j]))<.0002,label+' detached')
    const shapes=limb(h).shapes.map(s=>s.a?
      {...s,a:toPart(s.a),b:toPart(s.b)}:{...s,c:toPart(s.c),R:s.R.map(local)})
    const parts=entries(p.a,row.yaw)
    const object=parts.map(({key,mesh})=>({name:key,color:data.colors[key],
      mesh:move(mesh,([x,y,z])=>[z,-x,mm-y])}))
    if(images)render(row,object,h,idle,i===rows.length-1)
    // Keep the strict publication result alongside the skin-only study.
    // The alternate native fingers are larger in several directions.
    if(phase==='hook'&&p.a===0){
      try{inspectPose(review.id,object.concat(right,left),{r:h,l:idle},.001)}
      catch(e){strict=e.message}
    }
    let low=1
    for(const {key,index,mesh} of parts){
      assert(!index.against(skin).length,label+' touches '+key+' through material')
      assert(!index.inside(skin.points[0])&&!body.inside(mesh.points[0]),label+' containment')
      assert(!index.against(idlePart).length,label+' other hand')
      for(const s of shapes){
        const d=index.bound(s,1)
        if(d<low)low=d
        if(d<bound){bound=d;worst={label,key,part:s.name}}
      }
    }
    if(low<0)crossings++
    if(phase==='hook'&&p.a===0)open=low
    if(phase==='raise'&&mm===110){
      clamped=low
      if(p.a===105){
        // Keep squeezing while trying a five-degree turn. A hand that
        // is actually in the way must not pass this screen.
        const yaw=review.pose({page:'turn',at:5})
        const band=yaw.parts.find(part=>part.key==='sleeve')
        blocked=inspectSurface(band.mesh).against(skin).length>0
        assert(blocked,'Unexpectedly passed the clamped turn')
      }
    }
    if(phase==='free'&&p.y< -14){
      // A z bound is sufficient for all yaw angles. The two parts that
      // project higher (the swivel and bow) stay fixed relative to the hand.
      const fixed=parts.filter(({key})=>!['ring','rotor'].includes(key))
      const lid=Math.max(...fixed.map(({mesh})=>Math.max(...mesh.points.map(p=>p[2]))))
      const reach=Math.max(...fixed.map(({mesh})=>Math.max(...mesh.points.map(
        ([x,y])=>Math.hypot(x,y-data.bearing)))))
      function marginOf({points,faces}){
        // Elbows can extend below the back plane far outside the phone.
        // Exclude a triangle only when even the nearest corner of its
        // projected bounding box is beyond the entire swept case.
        let z=Infinity
        for(const f of faces){
          const xyz=f.map(j=>points[j])
          function axis(k,centre){
            const v=xyz.map(q=>q[k]-centre)
            return Math.max(0,Math.min(...v),-Math.max(...v))
          }
          if(Math.hypot(axis(0,0),axis(1,data.bearing))<=reach)
            z=Math.min(z,...xyz.map(q=>q[2]))
        }
        return z-lid
      }
      const margin=marginOf(skin)
      assert(margin>0&&marginOf(idlePart)>0&&hit,'Hand in turn '+margin)
      free={reach,margin,bound:low,drive:row.drive,twist:row.twist}
    }
    // Probe each named material contact again on the fully attached limb.
    const all=hit?[{finger:'middle',key:'ring',...hit},...pads]:[]
    for(const {finger,key,point} of all){
      const onSkin=distance(inspectSurface(digit(skin,finger)),point)
      const onPart=distance(parts.find(o=>o.key===key).index,point)
      error=Math.max(error,onSkin+onPart)
      assert(onSkin+onPart<.001,label+' missed '+finger+' '+key+' '+(onSkin+onPart))
    }
    if(hit){
      const {n,c}=flexor(h,2)
      const side=dot(subtract(hit.point,toPart(c)),local(n))
      if(phase==='redirect'){
        assert(side>0&&row.twist<0,'Wrong pad or rotation')
        steering??={palmar:side,twist:row.twist,count:0,alternate:low}
        steering.alternate=Math.min(steering.alternate,low)
        steering.count++
      }
      if(phase==='hook'){
        back=Math.min(back,-side)
        drive=Math.min(drive,row.drive)
        assert(side<0&&row.drive>0,label+' wrong side or drive')
      }
      checks.push({side,phase,a:p.a,bound:low})
    }
    if(phase==='raise'&&mm===110){
      guide=review.pose({page:'turn',at:0}).fold===p.a
    }
  }
  return {idle,native,result:{count:rows.length,opposite,error,drive,back,bound,worst,crossings,
    open,clamped,strict,guide,blocked,free,steering,pocket,contacts:checks.length}}
}

if(process.argv[2]==='input'){
  const study=path(Number(process.argv[3]))
  output({...study,targets:study.rows.map(target),pivot:data.pivot,bearing:data.bearing})
}else if(process.argv[2]==='check'){
  output(verify(input(),process.argv.includes('--images')))
}else throw Error('Run handling.py')
}
if(import.meta.main)replay(arc,'model/pixel_arc/notes/')
