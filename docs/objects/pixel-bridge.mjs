// One set of actual review surfaces for manual inspection and both players.
import {arc} from './pixel-arc.mjs'
import {unpack} from './solids.mjs'
import {action} from './use-sequence.mjs'

const rad=Math.PI/180
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const cross=([x,y],[u,v],[p,q])=>(u-x)*(q-y)-(v-y)*(p-x)

export const gauges={65:[65,100],60:[60,95],70:[70,110],40:[40,0],56:[56,0]}
export const guide={
  name:'Bridge · Pixel 11 Pro XL',notice:'Unprinted · Hold an inert dummy over padding',
  steps:[
    action('lift','Hook from below',{page:'lift',detail:1},0,[
      [15,4.5,'Camera end down. Brace the screen side. Reach low from USB with your middle finger. A high fingertip can ride over.'],
      [105,5,'Curl through the ring. Close the same hand around both edges before lifting. Keep a catch under the dummy.',{detail:0}]
    ]),
    action('turn','Turn the phone',{page:'turn'},0,[
      [90,4.5,'Support the dummy. Ease your edge grip. Leave one finger through and turn to landscape.'],
      [0,4,'Turn back to portrait. Point the bow towards USB for the next pickup.']
    ]),
    action('close','Fold over the scoop',{page:'close'},105,[
      [30,4,'Support the dummy and slide your finger out towards USB. Guide the ring down.'],
      [0,4,'Rest both arms on the small stops. Stop for a proud pivot, a lifted back or binding.',{detail:1}]
    ]),
    action('seat','Lower a power bank',{page:'seat'},0,[
      [24,5,'Lower the whole 65 × 100 mm test face. The fixed green lands take the load with the ring still attached.'],
      [24,4,'Check opposite corners. Reject any rocking. Remove the gauge before lifting the ring.',{detail:1}]
    ])
  ]
}

// A convex support span is different from the area that touches. Show both.
function contact(sites,width,length,x,y,skew) {
  const c=Math.cos(rad*skew),s=Math.sin(rad*skew)
  const points=sites.filter(([u,v])=>{
    u-=x
    v-=y
    return length?Math.abs(u*c+v*s)<=width/2-.5&&Math.abs(v*c-u*s)<=length/2-.5:
      Math.hypot(u,v)<=width/2-.5
  }).sort((a,b)=>a[0]-b[0]||a[1]-b[1])
  function chain(list){
    const out=[]
    for(const p of list){
      while(out.length>=2&&cross(out.at(-2),out.at(-1),p)<=0)out.pop()
      out.push(p)
    }
    out.pop()
    return out
  }
  const hull=chain(points).concat(chain(points.slice().reverse()))
  if(hull.length<3)throw Error('Insufficient contact sites')
  const margin=Math.min(...hull.map((a,i)=>{
    const b=hull[(i+1)%hull.length]
    return cross(a,b,[x,y])/Math.hypot(a[0]-b[0],a[1]-b[1])
  }))
  const load=length?8:4
  return {points,hull,margin,load,reserve:margin-load,width,length,x,y,skew}
}

export function bridge(data,failed) {
  const trial=arc(data),prior=arc(failed),tools=unpack(data.gauges)
  function pose(state) {
    const {page='bank',at=0,detail=false,plain=false}=state
    const old=page==='failure',bank=page==='bank',seat=page==='seat'
    const showing=old||bank||seat
    const scene=(old?prior:trial).pose(showing?{page:'mount',at:bank?at:0,plain}:state)
    scene.parts=scene.parts.filter(p=>p.key!=='gauge')
    for(const part of scene.parts)if(part.key==='shield'&&!old)part.name='Inner back'
    scene.alt='Bridge · '+scene.value
    if(!showing)return scene

    const size=bank?+(state.size||65):65
    const [width,length]=gauges[size]
    const x=bank?+(state.x||0):0
    const y=bank?+(state.y||0)+(length?+(state.base||0):0):0
    const skew=bank&&length?+(state.skew||0):0
    const support=contact(old?data.failedSites:data.sites,width,length,x,y,skew)
    // On the old assembly, find the opposing lip after first touch.
    // Tangency on the 1.14 mm arch fillet and on the level camera rim
    // at the two side edges of the rectangle. Check the same poses in CAD.
    // Static illustration, without inertia or magnetic force.
    const rimY=54.70-Math.sqrt(14.81**2-10.05**2)
    const span=24.89+rimY,offset=7.50-5.20-1.14
    const limit=Math.atan2(offset,span)+Math.asin(1.14/Math.hypot(offset,span))
    const tip=old?limit*at/100:0
    const lift=seat?24-at:bank&&state.above?18:0
    const z=old?7.50-24.89*Math.tan(tip)+1.14*(1/Math.cos(tip)-1):data.plane+lift
    const c=Math.cos(skew*rad),s=Math.sin(skew*rad),u=Math.cos(tip),v=Math.sin(tip)
    const mesh=map(tools[size],([i,j,k])=>[
      x+i*c-j*s,y+(i*s+j*c)*u+k*v,z+k*u-(i*s+j*c)*v])
    const label=length?width+' × '+length+' mm bank':'Ø'+width+' mm disc'
    scene.parts.push({key:'gauge',name:label,kind:'reference',mesh,
      color:old?'#be4858':'#7865aa'})
    scene.eye=detail?[1.55,-.015,.035]:[1.2,-.63,.69]
    scene.focus={target:detail?[0,y-3,6]:[0,-2,lift/2+3],span:detail?137:190,aspect:1}
    const value=old?(tip/rad).toFixed(2)+'° tip':seat?lift+' mm above lands':at+'° folded swivel'
    return {...scene,support,tip,lift,z,value,label,alt:(old?'Arc':'Bridge')+' · '+label+' · '+value}
  }
  return {id:'pixel-bridge',guide,pose,section:trial.section,base:trial.base,raised:trial.raised}
}
