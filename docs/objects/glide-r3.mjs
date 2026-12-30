// Service with a rigid dummy. Displacements are mm from the fitted R3 case.
// The front screws park past the ends before the rim moves sideways.
// Lift the dummy clear of the rails before moving it off to the other side.
import {oval,unpack} from './solids.mjs'
import {transverse} from './sections.mjs'
import {hingeMesh,slide} from './glide-r2.mjs'

const order=['tr','bl','tl','br']
const rad=Math.PI/180
const axes=[25.75+14.95/Math.SQRT2,68.85+14.95/Math.SQRT2]
const colours={tray:'#385669',rim:'#546c80',shield:'#73afa5',rest:'#bb7140',
  phone:'#a1aeb3',nut:'#ab5790',trap:'#ab5790',back:'#e49530',front:'#e49530',
  hub:'#1f7673',ring:'#c0da9c',keeper:'#bd355f',axle:'#e6872d',disc:'#dea555'}
const names={tray:'Rigid tray',rim:'Screen rim',shield:'Shield and camera surround',rest:'Separate rest',
  phone:'Rigid dummy',nut:'Rear square nut',trap:'Corner square nut',back:'3 mm rear screw',front:'10 mm front screw',
  hub:'Rotating carrier',ring:'R2 hoop',keeper:'PETG pin keeper',axle:'2 × 40 mm steel axle',disc:'56 mm seating gauge'}
const span=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a)))
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})

export function release(at,station){
  const u=at-50*order.indexOf(station),thread=span(u,0,26)
  const x=station[1]==='r'?axes[0]:-axes[0],y=station[0]==='t'?axes[1]:-axes[1]
  return {x,y,angle:-1260*thread,shift:[0,Math.sign(y)*17*span(u,40,50),-1.4*thread-16.6*span(u,26,40)]}
}

function motion(t,key,base){
  if(key==='rim')return {mesh:base,shift:[-91*span(t,245,300),0,-17*span(t,200,245)]}
  if(key==='phone')return {mesh:base,shift:[91*span(t,350,400),0,-24*span(t,300,350)]}
  if(key.startsWith('front_')){
    const {x,y,angle,shift}=release(t,key.slice(-2))
    const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
    const mesh=angle?map(base,([a,b,z])=>[x+c*(a-x)-s*(b-y),y+s*(a-x)+c*(b-y),z]):base
    return {mesh,shift}
  }
  return {mesh:base}
}

function flip(mesh,t){
  const a=span(t,400,500)*Math.PI,c=Math.cos(a),s=Math.sin(a)
  return map(mesh,([x,y,z])=>[c*x+s*z,y,c*z-s*x])
}

export function progress({page,at}){
  return page==='remove'?at:page==='refit'?500-at:0
}

function stage(t,refit){
  if(t===0)return 'Seated'
  if(t<200){
    const n=(refit?200-t:t)/50
    // At a caption hold the previous screw is already parked or seated.
    if(Number.isInteger(n))return n+' of 4 '+(refit?'in':'out')
    return 'Screw '+Math.ceil(n)+' of 4'
  }
  if(t===200)return 'Screws out'
  if(t<300)return 'Screen rim'
  if(t===300)return 'Rim off'
  if(t<400)return 'Dummy'
  return t===500?'Back alone':'Empty back'
}

export async function loadRetained(read){
  return retainedGlide(...await Promise.all(['glide-r3','glide-r2','pixel-pocket'].map(read)))
}

export function retainedGlide(caseData,releaseData,reference){
  const back=unpack(caseData),swivel=unpack(releaseData)
  const {phone}=unpack({phone:reference.phone})
  const dummy=map(phone,([x,y,z])=>[x,y,z+3.4])
  const disk=oval(2,[[6.1,0,0,28,28],[11.1,0,0,28,28]],128)
  const flat={}
  for(const key of ['hub','ring','axle','keeper'])flat[key]=hingeMesh(swivel[key],key,0,0,0)
  function pose({page='lift',at=0,detail=false,plain=false}){
    const t=progress({page,at}),service=page==='remove'||page==='refit'
    const turn=page==='turn',disc=page==='mount'
    const fold=service||disc?0:turn?95:at
    const travel=slide(fold),angle=disc||turn?at:0
    const pieces={...back,phone:dummy}
    for(const key of Object.keys(flat))
      pieces[key]=fold||angle?hingeMesh(swivel[key],key,fold,travel,angle):flat[key]
    if(disc)pieces.disc=disk
    const parts=Object.entries(pieces).map(([key,original])=>{
      const tag=key.split('_')[0],reference=tag==='phone'||tag==='disc'
      const hardware=['front','back','nut','trap','axle'].includes(tag)
      const part=motion(t,key,original)
      // Only the retained group turns over. Everything set aside has
      // already cleared its sweep. Keep sections in the tray's frame.
      if(t>400&&!part.shift)part.mesh=flip(part.mesh,t)
      return {...part,key,name:names[tag],kind:reference?'reference':hardware?'hardware':'print',
        color:plain&&!reference?colours.tray:colours[tag]}
    })
    let eye=disc?[.84,-.14,.36]:detail?[.54,-1,.71]:[.46,-.78,1.22]
    let focus=detail?{target:[0,-26,11],span:86}:{target:[0,0,2],span:196}
    let value=turn||disc?angle+'° swivel':fold+'° · '+travel.toFixed(2)+' mm slide'
    if(service){
      value=stage(t,page==='refit')
      eye=[.16,.52,-1.65]
      focus={target:[0,0,-8],span:232+86*span(t,215,315)}
      if(detail){
        const a=span(t,400,500)*Math.PI
        focus={target:[axes[0]*Math.cos(a),76,-axes[0]*Math.sin(a)-5],span:55}
        eye=[.48,.65,-1]
      }
    }
    focus.aspect=1
    return {parts,eye,focus,value,fold,travel,angle,alt:'Glide R3 · '+value}
  }

  // Follow the circular short-screw post and the diagonal corner slot.
  // Clip in the SVG, so a moving head can leave its seat and the picture.
  const cuts=new Map()
  function section(t,corner){
    const pieces=corner?['tray','shield','trap_tr','rim','front_tr','phone']:
      ['tray','shield','nut_tr','back_tr','rim','phone']
    const rows=[]
    for(const key of pieces){
      if(key==='phone'&&t>=350||key==='rim'&&t>=245||key==='front_tr'&&t>=40)continue
      const variable=key==='front_tr'&&t>0||key==='phone'&&t>300||key==='rim'&&t>200
      const k=key+corner
      if(!variable&&cuts.has(k)){rows.push(cuts.get(k));continue}
      const {mesh,shift=[0,0,0]}=motion(t,key,back[key]||dummy)
      const plane=map(mesh,([x,y,z])=>{
        x+=shift[0];y+=shift[1];z+=shift[2]
        if(!corner)return [x-22.95,y-76,z]
        x-=25.75;y-=68.85
        return [(y-x)/Math.SQRT2,(x+y)/Math.SQRT2-14.95,z]
      })
      const d=transverse(plane,.00001).map(loop=>
        'M'+loop.map(([a,b])=>+a.toFixed(3)+' '+(+b.toFixed(3))).join('L')+'Z').join(' ')
      const row={key,d,fill:colours[key.split('_')[0]]}
      if(!variable)cuts.set(k,row)
      rows.push(row)
    }
    return rows
  }
  return {id:'glide-r3',pose,section}
}
