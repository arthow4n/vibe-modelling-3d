// Folded bulk, flat gauges and the two estimated viewfinder crops.
// These are geometric comparisons. No magnetic or charging model.
import assert from 'node:assert/strict'
import {designs} from './objects.mjs'
import {centre,level,types,spanLimit} from '../../docs/objects/three-model.mjs'
import {lenses,frame} from '../../docs/objects/pixel-lens.mjs'
import {crown,gauges,seats,standoff} from '../../docs/objects/three-seating.mjs'

const mm=x=>+x.toFixed(2)

// Same integration as the broad plate. Clip the signed prisms at the
// normal back and count the rotating hardware plus any fixed inserts.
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

function bulk(kit){
  const parts=kit.model({},{glass:false}).filter(p=>p.key!=='phone')
  const assembly=parts.reduce((s,p)=>s+above(p.mesh,-10),0)
  const grip=parts.filter(p=>!['guard','shell'].includes(p.key))
  const volume=grip.reduce((s,p)=>s+above(p.mesh,3.4),0)
  const z=Math.max(...grip.map(p=>Math.max(...p.mesh.points.map(v=>v[2]))))
  assert(Math.abs(z-level(kit.type))<.01)
  console.log(kit.type,'volume above back / total cm³',mm(volume/1000),mm(assembly/1000),
    'folded thickness',mm(z+10),'above back',mm(z-3.4),'centre',mm(83.4+centre(kit.type)[1]))
}

function bearing(kit){
  const {type}=kit
  const rotate=seats(kit)
  const stats=gauges.map(g=>({g,all:[],fixed:[],heights:[],guard:crown(kit.fixed.guard,g)}))
  for(let angle=0;angle<360;angle+=5){
    const fits=rotate(angle)
    for(const entry of stats){
      const shape=fits(entry.g)
      entry.all.push(shape.all.margin)
      entry.fixed.push(shape.fixed.margin)
      entry.heights.push(standoff(kit,angle,entry.g,shape))
    }
  }
  function report(a){
    const min=Math.min(...a),max=Math.max(...a),n=a.filter(x=>x>0).length
    return [mm(min),mm(max),n,'worst at',a.indexOf(min)*5]
  }
  for(const [i,{g,all,fixed,heights,guard}] of stats.entries()){
    if(type==='glide'||type==='span'&&i===0)assert(Math.min(...fixed)>0)
    assert(Math.min(...heights)>guard)
    console.log(g.name,'all',report(all),'rigid only',report(fixed),
      'face',mm(Math.min(...heights)),mm(Math.max(...heights)),'guard',mm(guard))
  }
}

function sight(kit){
  const poses=kit.type==='span'?
    [[0,0],[4,0],[8,0],[12,0],[spanLimit,0],[spanLimit,8],[spanLimit,spanLimit],[0,spanLimit]]
      .map(([usb,camera])=>({usb,camera})):
    [0,15,30,45,60,75,90,100,110].flatMap(fold=>kit.type==='glide'&&fold>=30?
      [{fold},{fold,slide:0}]:[{fold}])
  const worst={wide:1,ultra:1}
  let radius=0
  for(const pose of poses){
    const names=Object.keys(kit.local).filter(k=>k!=='hub')
    let hidden=0
    for(let angle=0;angle<360;angle+=10){
      let visible=false
      for(const k of names){
        const {mesh}=kit.item(k,{...pose,angle})
        if(angle===0){
          for(const [x,y] of mesh.points)radius=Math.max(radius,Math.hypot(x,y-centre(kit.type)[1]))
        }
        for(const [n,lens] of Object.entries(lenses)){
          const {top}=frame(mesh,{...lens,z:2.5})
          if(top<1)visible=true
          worst[n]=Math.min(worst[n],top)
        }
      }
      if(visible)hidden++
    }
    console.log(pose,'orientations with a moving part in shot',hidden,'of 36')
  }
  const front=kit.fixed.rest?Math.min(...kit.fixed.rest.points.map(p=>p[1])):Infinity
  const space=front-centre(kit.type)[1]-radius
  const skin=kit.fixed.rest?Math.min(...kit.fixed.rest.points.filter(p=>p[2]>=3.4).map(p=>p[1])):Infinity
  const clear=skin-centre(kit.type)[1]-radius
  assert(space>0&&clear>0)
  console.log('radius',mm(radius),'to rest foot',mm(space),'exposed',mm(clear),'camera crop',worst)
  for(const k of ['guard',...(kit.fixed.rest?['rest']:[])]){
    for(const lens of Object.values(lenses))assert(frame(kit.fixed[k],{...lens,z:2.5}).top===1)
  }
}
for(const type of process.argv.slice(2).length?process.argv.slice(2):types){
  const kit=designs[type]
  bulk(kit)
  bearing(kit)
  sight(kit)
}
