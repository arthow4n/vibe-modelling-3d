// Keep the opposing witnesses even when one orientation looks possible.
import {grasp,hold,room,model,raised,start,whole,stroke,yaw,solve} from './pickup.mjs'
import {digit,move} from '../../model/pixel_roll/pickup.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../../model/pixel_three/sweep.mjs'
import {flesh,forearm} from '../../docs/objects/palm.mjs'

function orientations(){
  const out=[]
  const first=solve(),h=grasp(first.p)
  const skin=approach(digit(flesh(h),'middle'),[0,0,-1])
  const late=grasp({...first.p,z:first.p.z-stroke(25)})
  for(let s=0;s<360;s+=5){
    const set=whole(0,s)
    const key=set.find(o=>o.key==='key')
    const visible=skin(key.mesh).travel
    const rigid=key.index.near(h.shapes[15],12).gap
    const errors=room(h,set)
    const bow=inspectSurface(move(raised(25),yaw(s)))
    const min=Math.min(...late.shapes.map(p=>bow.bound(p,5)))
    const crossings=bow.against(forearm(late,144)).length
    const touch=[visible,rigid].every(x=>x>=0&&x<.001)
    out.push({s,visible,rigid,errors,touch,after25:{min,crossings}})
  }
  return out
}
// During the curled search the distal body can lie so far away
// that no nearest feature exists inside the search radius. This
// cannot count as a solved press, even if the skin can touch.
function tryCurl(p,button,index){
  let y=p.y,last
  for(let i=0;i<12;i++){
    const skin=digit(flesh(grasp({...p,y,z:0})),'middle')
    const z=.0002-approach(skin,[0,0,-1])(button).travel
    if(!Number.isFinite(z))return null
    const h=grasp({...p,y,z})
    const r=index.near(h.shapes[15],5)
    if(!r.v||!r.u)return null
    const e=r.gap-.0002
    if(Math.abs(e)<1e-8)return solve({...p,y,z},180)
    const slope=last?(last[0]-y)/(last[1]-e):1/.32
    last=[y,e]
    y-=Math.min(Math.max(e*slope,-3),3)
    if(!Number.isFinite(y)||y>22||y<0)return null
  }
  return null
}
function curls(){
  const button=move(model.base.key,yaw(180)),index=inspectSurface(button)
  const angles=[0,5,15,25,35,45,55,65,75,84,94]
  const set=angles.map(a=>({a,ring:inspectSurface(move(raised(a),yaw(180)))}))
  const out=[]
  for(const tilt of [3.374309,10,20,30,40,50,60,72]){
    for(const [bend,pip,dip] of [[.182,.005,.005],[.18,.45,.25],[.18,.8,.4],
      [.3,1.0,.60],[.56,1.1,.75],[.6,1.3,.96],[.7,1.4,1.1]]){
      const p={...start,x:-.9,head:-13,tilt,y:12.6,mid:[bend,.075,pip,dip]}
      const r=tryCurl(p,button,index)
      const row={tilt,mid:p.mid}
      out.push(row)
      if(!r)continue
      let worst=Infinity,where={}
      for(const {a,ring} of set){
        const h=grasp({...r.p,z:r.p.z-stroke(a)})
        for(const obj of h.shapes.slice(12,17)){
          const g=ring.bound(obj,5)
          if(g<worst){worst=g;where={name:obj.name,a}}
        }
      }
      const [u,v,w]=r.contact.rigid.force
      const mu=w<0?Math.hypot(u,v)/-w:null
      Object.assign(row,{where,worst,mu,side:r.side,alignment:r.alignment,normalZ:w})
      if(worst>=0&&mu!==null&&mu<=.5&&r.alignment>0&&r.side>0){
        row.other=angles.map(a=>room(grasp({...r.p,z:r.p.z-stroke(a)}),whole(a,180)))
      }
    }
  }
  return out
}
// Could bending just the last index joint add a pressure point
// on the stationary plate? Keep the same wrist and remaining digits.
// A contact in just one of the two surfaces cannot transmit the load.
function brace(){
  const set=whole(94)
  const plate=set.find(o=>o.key==='plate')
  const point=[-18,-21,7.6]
  const samples=[]
  for(const bend of [hold.index[3],...Array.from({length:91},(_,i)=>i*Math.PI/180)]){
    const h=grasp({...hold,index:[...hold.index.slice(0,3),bend]})
    const skin=digit(flesh(h),'index')
    const tip=h.shapes[10]
    const d=plate.index.near(tip,25)
    const seen=inspectSurface(skin).near({a:point,b:point,r:0},60)
    const travel=approach(skin,[0,0,-1])(plate.mesh).travel
    const blocked=set.some(o=>o.index.bound(tip,.1)<0||o.index.against(skin).length)
    samples.push({bend,gap:d.gap,near:d.v,blocked,travel,skin_to_site_mm:seen.gap})
  }
  return {point,samples}
}
const bends=curls()
const turns=orientations()
console.log(JSON.stringify({turns,bends,brace:brace()}))
