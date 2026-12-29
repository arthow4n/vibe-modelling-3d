// Section the exact displayed parts. Never replace the pad with a probe.
// In longitudinal views +Y is right, +Z is up. Sections follow the bearing,
// except for the first cut on the hand, which follows the approaching finger.
import {transverse} from './sections.mjs'
import {map} from './pocket-use.mjs'
import {cam,centre,hinge,rad,ridge} from './three-model.mjs'

const f=x=>+x.toFixed(3)
const colour={phone:'#b5c3c4',shield:'#5e9694',shell:'#465c69',hub:'#237372',ring:'#c0d8a2',
  axle:'#c97b39',roller:'#e2b65f',inner:'#bad9ad',outer:'#91c3aa',hand:'#e3a47d'}
function paths(rows){
  return rows.map(row=>'M'+row.map(([u,v])=>f(u)+' '+f(-v)).join('L')+'Z').join(' ')
}
function vertical(parts,origin,angle,alongPin=false,withHand=false){
  const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
  const point=([x,y,z])=>{
    const a=x-origin[0],b=y-origin[1]
    const u=a*c+b*s,v=-a*s+b*c
    return alongPin?[v,u,z]:[u,v,z]
  }
  const lines=[]
  for(const p of parts){
    if(!p.key||p.key==='hand'&&!withHand)continue
    const slice=transverse(map(p.mesh,point),.00001)
    if(slice.length)lines.push({d:paths(slice),color:colour[p.key.split('_')[0]]||p.color})
  }
  return lines
}

export function slices(type,shot,picking){
  const {parts,state:p}=shot
  const {usb=0,camera=0,angle=0}=p
  const base=centre(type)
  const tunnel=type==='span'
  const move=[0,tunnel?ridge(usb,camera).y:hinge(type)[1]+(type==='bow'?0:cam(p.fold||0).s)]
  const along=(x,y)=>[x+base[0],y+base[1]]
  const slide=move[1]
  function joint(x,y,across){
    const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
    return vertical(parts,along(x*c-y*s,y*c+x*s),angle,across)
  }
  const axle={title:tunnel?'Sleeve, eyes and formed heads':'Filament pin, carrier and case ledge',
    box:tunnel?'-40 -29 80 37':'-33 -12 66 17',lines:joint(0,slide,true)}
  const camCut={title:type==='bow'?'Through a leg and the fixed hinge':'Through a follower and the ramp',
    box:(!p.fold||p.fold<20)?'-39 -17 64 23':'-40 -37 67 43',lines:joint(14.55,0,false)}
  const stud={title:'Through the near feet and rails',box:'-35 -13 70 18',
    lines:tunnel?joint(0,-21.3+usb,true):[]}
  if(!picking)return [axle,tunnel?stud:camCut]
  const at=p.point||[p.x,p.y,p.z]
  const head=p.steering&&!p.shear?Math.atan2(-p.force[0],p.force[1])/rad:p.head||0
  const top=Math.max(23,at[2]+9,p.fold>55?37:0)
  const skin={title:p.point?(p.steering?'Side contact while turning':'Through the middle finger contact'):
    'Through the fingertip before contact',box:[-32,-top,66,top+4].join(' '),
    mark:p.point?[0,-at[2]]:null,lines:vertical(parts,at,head,false,true)}
  if(p.shear){
    skin.title='Through the pad on the shoulder'
    return [skin,{title:'From that touch across the swivel',
      box:'-44 -30 88 40',mark:[-26,-at[2]],lines:vertical(parts,base,angle,true,true)}]
  }
  if(p.pads){
    if(p.pads.length===1){
      const pad=p.pads[0].point
      return [skin,{title:'Through the pad pressing the back',box:'-36 -30 62 35',
        mark:[0,-pad[2]],lines:vertical(parts,pad,0,false,true)}]
    }
    const sides=p.pads.length===5
    // An oblique section contains both measured contacts, even though
    // the two neighbours need not land at the same distance from USB.
    const [a,b]=p.pads.slice(-2).map(c=>c.point)
    const mid=a.map((v,i)=>(v+b[i])/2)
    const bearing=Math.atan2(b[1]-a[1],b[0]-a[0])/rad
    const half=Math.hypot(b[0]-a[0],b[1]-a[1])/2
    return [skin,{title:sides?'Across the thumb and little finger':'Across the index and ring fingers',
      box:sides?'-64 -50 128 65':'-52 -40 104 53',marks:[[-half,-a[2]],[half,-b[2]]],
      lines:vertical(parts,mid,bearing,true,true)}]
  }
  if(p.open!==undefined)return [skin,{title:'Across the hand at the USB end',
    box:'-69 -62 137 77',lines:vertical(parts,[0,-80],0,true,true)}]
  if(!tunnel)return [skin,camCut]
  if(p.block)return [skin,{title:'Second contact across the outer link',
    box:'-22 -28 73 35',mark:[0,-p.block[2]],lines:vertical(parts,p.block,0,true,true)}]
  const near=Math.cos((angle-(p.head||0))*rad)>0
  const x=near?20.05:13.45
  return [skin,{title:near?'Outer link and foot · USB side':'Inner link and foot · reversed',
    box:'-35 -29 70 35',lines:joint(x,0,false)}]
}

export function plan({parts,height,fit,gauge}){
  // Use real horizontal cuts just inside the level faces as orientation
  // aids. The margin is computed at the exact face, not at these cuts.
  const lines=[]
  function outline(p,z,color){
    const cuts=transverse(map(p.mesh,([x,y,h])=>[h,x,y]),z)
    if(cuts.length)lines.push({color,d:paths(cuts)})
  }
  for(const p of parts){
    if(p.key==='shell')outline(p,3.35,'#c7d4d3')
    if(p.key==='guard')outline(p,4.4,'#617781')
    if(p.kind==='print')outline(p,height-.01,p.key==='hub'||p.key==='rest'?'#186661':'#96b59a')
  }
  const {x=0,y,r}=gauge
  if(r)lines.push({circle:[x,-y,r],role:'face'})
  else lines.push({d:paths([[[-32.5,y-50],[32.5,y-50],[32.5,y+50],[-32.5,y+50]]]),role:'face'})
  for(const role of ['all','fixed']){
    const {hull}=fit[role]
    if(hull.length>2)lines.push({d:paths([hull]),role})
  }
  return {lines,mark:[x,-y],title:'Load centre and support outlines',box:'-49 -86 98 172'}
}
