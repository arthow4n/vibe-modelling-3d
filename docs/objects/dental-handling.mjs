// Fixed examples of hand positions. No implicit seating, force or elastic solve.
// Share the transforms between the orbit view and the model's clearance check.
import {add, apply, hand, product, rotate} from './myohand.mjs'
import {forearm} from './palm.mjs'
import {subtract, unpack} from './solids.mjs'
import {contents, seat} from './dental-cup.mjs'
import {grip} from './dental-holds.mjs'

const {min,max,sin,cos}=Math
const X=[1,0,0], Z=[0,0,1], O=[0,0,0], rad=degrees=>degrees*Math.PI/180
const isPaste=name=>['cap','paste','seal'].includes(name)
const isBrush=name=>['handle','joint','neck','power','fibres'].includes(name)
const tone={
  brush_case:'#19546b',paste_case:'#216780',brush_lid:'#58a1b4',paste_lid:'#72b5c3',
  sleeve:'#bf633d',pad:'#bf633d',back:'#23574e',face:'#67a790',heel:'#bf633d',band:'#e99b46'
}
const remap=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})

function fullSize(wrap) {
  // Undo the slight lean of the stand's handle. Retain the same measured
  // items and the tuft detail, base elevations as in both assembly plans.
  const h=wrap?4.56:3.60
  const p=contents(0,30,160,wrap?27:0,wrap?2:0)
  return p.map(part=>({...part,mesh:remap(part.mesh,([x,y,z])=>isPaste(part.name)?
    [x-seat.x+(wrap?-19.5:61.6),wrap?2-(y-seat.y):y-seat.y,h+(wrap?160-(z-seat.z):z-seat.z)]:
    [x+1.5*(z-1.98)/94,y+1.7*(z-1.98)/94,z-3.98+h])}))
}

// A shared rigid motion keeps the grip and its article together.
function motion(offset=O,degrees=0,centre=O,axis=Z) {
  const turn=rotate(axis,rad(degrees))
  const point=p=>add(add(centre,offset),apply(turn,subtract(p,centre)))
  return {
    move:g=>({...g,wrist:point(g.wrist),R:product(turn,g.R)}),
    mesh:mesh=>remap(mesh,point)
  }
}

function open(g,p,sign) {
  // Relax the thumb and all four fingers before drawing the wrist away.
  const f=min(1,p*4),d=max(0,(p-.25)/.75)
  const q=g.q.slice()
  q[3]+=.018*f
  q[4]+=min(.08,.779-q[4])*f
  q[5]+=.124*f
  for(const i of [7,11,15,19]){
    q[i]-=min(.16,q[i]-.015)*f
    q[i+2]-=.16*f
    q[i+3]-=max(0,min(.08,q[i+3]-.01))*f
  }
  return {...g,q,wrist:add(g.wrist,[52*sign*d,-17*d,8*d])}
}

function lid(tall,t) {
  // Six 60° strokes. Between them only the hand turns back.
  const step=min(5,Math.floor(max(0,t)/100))
  const stroke=max(0,t-100*step),returning=step<5&&stroke>60
  const angle=60*step+min(60,stroke)
  const release=t<0?-t/25:returning?min(1,(stroke-60)/10,(100-stroke)/10):0
  const back=returning?max(0,min(60,3*(stroke-70))):0
  const lift=max(0,t-560)*(tall?1.6:.66)
  const delta=[0,0,angle*9.6/360+lift],axis=[tall?0:61.6,0,0]
  const g=open(tall?grip.tall:grip.short,release,1)
  const arm=motion(delta,min(60,stroke)-30-back,axis).move(g)
  const text=t<0?'Reach':returning?'Regrip':lift?'Lift '+Math.round(lift)+' mm':
    'Turn '+angle+'° of 360°'
  return {arm,text,part:tall?'brush_lid':'paste_lid',move:motion(delta,angle,axis)}
}

function takeFromPod(brush,t) {
  const g=brush?grip.handle:grip.seal
  const p=max(0,-t/40),f=min(1,p*6),d=max(0,(p-.16)/.84)
  const lead=brush?[52,-16,19]:[14,3,65],spread=brush?O:[3,1,4]
  const approach=apply(rotate(Z,rad(brush?-145:-53)),lead.map((v,i)=>v*d+spread[i]*f))
  const q=g.q.slice()
  q[4]+=(brush?.102:.068)*f
  q[7]-=.111*f*(brush?1:.4)
  q[9]-=.064*f*(brush?1:.4)
  q[5]+=.057*f
  return {...g,q,wrist:add(g.wrist,approach)}
}

function pullBrush(t) {
  const up=1.5*min(1,t/5)
  const a=min(5,max(0,t-5)/4)
  const height=up+min(28,max(0,t-25))
  const forward=max(0,t-53)
  return motion([0,-height*sin(rad(a))-forward,height*cos(rad(a))],a,[27,2,12.56],X)
}

function pullPaste(tip,t) {
  const a=tip?t:6,s=tip?0:min(17,t),out=tip?0:max(0,t-17)
  return motion([0,-s*sin(rad(a))-out,s*cos(rad(a))],a,[-19.5,.95,4.56],X)
}

export function handling(family,data) {
  const wrap=family==='wrap'
  const body=Object.entries(unpack(data)).map(([name,mesh])=>({name,mesh,color:tone[name]}))
  const loaded=body.concat(fullSize(wrap))
  return function pose(key,t) {
    let parts=loaded.slice(),hands=[],text='',focus={target:[wrap?0:30,0,132],span:322}
    let eye=wrap?[-.47,-1,.38]:[.48,-1,.38]
    const hide=(...names)=>{parts=parts.filter(p=>!names.includes(p.name))}
    function shift(pick,change) {
      parts=parts.map(p=>pick(p.name)?{...p,mesh:change.mesh(p.mesh)}:p)
    }
    function hold(working,steady){
      hands=[working,steady].map(({side,q,R,wrist})=>hand(side,q,R,wrist))
    }
    if(key==='empty'||key==='open'){
      parts=key==='empty'?body:loaded
      if(wrap)hide('band','face')
      else hide('brush_lid','paste_lid')
      if(key==='empty'&&!wrap)focus={target:[31,0,52],span:216}
      if(key==='empty')eye=[.44,-1,1.42]
    }else if(key==='tall'||key==='short'){
      const state=lid(key==='tall',t)
      shift(name=>name===state.part,state.move)
      hold(state.arm,grip.narrow)
      text=state.text
      eye=[-.56,-1,.39]
      const extra=max(0,t-560)*(key==='tall'?1.6:0)
      focus={target:[23,0,133+extra/2],span:368+extra}
    }else if(!wrap&&(key==='brush'||key==='paste')){
      const brush=key==='brush',height=max(0,t)
      hide(brush?'brush_lid':'paste_lid')
      const lift=motion([0,0,height])
      shift(brush?isBrush:isPaste,lift)
      hold(lift.move(takeFromPod(brush,t)),brush?grip.steady:grip.narrow)
      eye=brush?[.35,1,.41]:[-.32,-1,.38]
      const extra=brush?height:max(0,height-90)
      focus={target:[25,0,132+extra/2],span:348+extra}
      text=t<0?'Reach':t===0?'Pinch':'Lift '+height+' mm'
    }else if(key==='band'){
      const up=max(0,t)
      // Prescribed extension across both flats. Relax above the bead.
      // Compare with the fixed-width B-rep trial in the assembly player.
      const d=1.3*max(0,min(1,up/1.2,(32-up)/3))
      shift(n=>n==='band',{mesh:m=>remap(m,([x,y,z])=>[x+d*min(1,max(-1,x/45)),y,z+up])})
      hold(motion([-d,0,up]).move(open(grip.band,max(0,-t/25),-1)),grip.clamp)
      text=t<0?'Reach':t===0?'Under the lip':'Up '+up+' mm'
      focus={target:[0,0,130+up/3],span:341+.48*up}
      eye=[.5,-1,.42]
    }else if(wrap&&key!=='closed'){
      hide('band')
      const s=max(0,t),reach=max(0,-t)
      let change,g
      if(key==='front'){
        change=motion([0,-s,0])
        shift(n=>n==='face',change)
        g=grip.front
        text='Out '+s+' mm'
      }else{
        hide('face')
        if(key==='brush'){
          parts=parts.filter(p=>!isPaste(p.name))
          change=pullBrush(s)
          shift(isBrush,change)
          g=grip.brush
          text=s<5?'Lift '+(.3*s).toFixed(1)+' mm':s<=25?'Tip '+(s-5)/4+'°':
            s<53?'Lift '+(s-25)+' mm':'Out '+(s-53)+' mm'
        }else{
          const tip=key==='tip'
          change=pullPaste(tip,s)
          shift(isPaste,change)
          g=tip?grip.tip:grip.cap
          text=tip?'Tip '+s+'°':s<=17?'Lift '+s+' mm':'Out '+(s-17)+' mm'
        }
      }
      if(reach>0&&(key==='brush'||key==='paste')){
        // A rigid pinch dragged in from the front strikes the far side
        // of the cap or handle. Close thumb and index in the last 5 mm.
        const q=g.q.slice(),p=min(1,reach/2)
        q[4]+=.032*p
        g={...g,q,wrist:add(g.wrist,[-2.2*p,0,0])}
      }
      hold(change.move(motion([0,-reach*2.5,0]).move(g)),grip.support)
      if(reach)text='Reach'
      eye={tip:[.82,-1,.6],front:[-1,-.31,.53],brush:[-.65,-1,.32],paste:[-.42,-1,.25]}[key]
      focus={target:[0,-12,134],span:359}
    }
    return {parts,hands,text,focus,eye}
  }
}

export function display(pose,alt,reverse=false) {
  const {focus,eye,parts,hands}=pose
  const skin=hands.map(h=>({
    name:h.side==='l'?'Left hand':'Right hand',
    mesh:forearm(h,225),color:h.side==='l'?'#dca482':'#d49c7a'
  }))
  return {alt,focus,eye:reverse?[-eye[0],-eye[1],eye[2]]:eye,
    parts:parts.map(p=>({...p,name:p.name.replaceAll('_',' ')})).concat(skin)}
}
