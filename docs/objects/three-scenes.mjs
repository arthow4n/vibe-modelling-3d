import {oval} from './solids.mjs'
import {map} from './pocket-use.mjs'
import {scenes as baseline} from './pocket.mjs'
import {forearm} from './palm.mjs'
import {reaching} from './three-hand.mjs'
import {grip,braced,closed} from './three-hold.mjs'
import {product,turn,types,names,spanLimit,centre,ridge,cam,shifted} from './three-model.mjs'
import {gauges,seats,standoff} from './three-seating.mjs'
import {assembly} from './three-build.mjs'

const hand=h=>({key:'hand',name:'Hand',kind:'hand',color:'#dc966c',mesh:forearm(h,144)})
const view=(parts,eye,target,span,aspect,alt)=>({parts,eye,focus:span?{target,span,aspect}:null,alt})
const pointOf=p=>p.point||[p.x,p.y,p.z+5]
const simple=(type,value,angle=0)=>type==='span'?
  {angle,usb:Math.min(value,spanLimit),camera:Math.max(0,value-spanLimit)}:{angle,fold:value}
export function size(type,p){
  if(type==='span')return 'Sleeve '+ridge(p.usb||0,p.camera||0).z.toFixed(1)+' mm high'
  const shift=type==='glide'?' · slide '+cam(p.fold||0).s.toFixed(1)+' mm':''
  return Math.round(p.fold||0)+'°'+shift
}

function reach(kit,track,at,look,plain){
  const p=track.poses[at]
  const parts=[...kit.model(p,{plain}),hand(reaching(p))]
  const alt='Right hand reaching from USB, '+(p.contact?'touching the '+p.contact:'between contacts')
  const target=pointOf(p)
  const eye=turn([1,.57,.30],p.head||0)
  const pose=look==='whole'?view(parts,[.58,1,1.42],null,null,1,alt):
    look==='tips'?view(parts,[.08,1,.32],[0,-37,14],147,1.28,alt):
    look==='rear'?view(parts,[.04,-.26,1],[0,-24,8],171,1.08,alt):
    look==='side'?view(parts,turn([1,.0001,.004],p.head||0),[0,-33,12],142,1.36,alt):
    view(parts,eye,[target[0]*.6,target[1]*.70-9,target[2]*.74+3],82,1.3,alt)
  return {...pose,state:p}
}

function hold(kit,mode,at,look,plain){
  const {type}=kit
  const side=mode==='left'
  const pressure=mode==='brace'?braced(type):mode==='edge'?closed[type]:{}
  const {state,handPose}=grip(type,at/20,side,pressure)
  const parts=[...kit.model(state,{plain}),hand(handPose)]
  const sign=side?-1:1
  const alt='Phone in the '+(side?'left':'right')+' hand'
  if(look==='whole')return view(parts,[-.12*sign,-.46,1],null,null,1,alt)
  if(look==='landscape'){
    const turned=parts.map(p=>({...p,mesh:map(p.mesh,q=>turn(q,-90*sign))}))
    return view(turned,[.10*sign,-.37,1.5],[-10*sign,16,5],226,1.2,alt)
  }
  return view(parts,look==='screen'?[-.07*sign,1,-2.62]:look==='side'?[.68*sign,-1,.29]:
    [-.14*sign,-.49,1.37],[-17*sign,-7,4],212,1.04,alt)
}

function face(kit,rotate,gauge,angle,at,look,plain){
  const fit=rotate(angle)(gauge)
  const height=standoff(kit,angle,gauge,fit)
  const {x=0,y,r}=gauge
  const w=r||32.5,h=r||50,z=height+at
  const plate=oval(2,[[z,x,y,w,h],[z+5,x,y,w,h]],128,r?1:.02)
  const parts=kit.model({angle},{plain})
  parts.push({name:'Flat gauge',kind:'reference',color:'#c49360',mesh:plate})
  const side=look==='side'
  const shot=view(parts,side?[1,.003,.021]:[.6,-.6,.68],[0,0,6],side?186:180,1.15,
    'Flat gauge '+gauge.name+' at the centre of the phone')
  return {...shot,gauge,fit,height}
}

export function studies(data,ref,reaches){
  const kits=Object.fromEntries(types.map(k=>[k,product(k,data,ref)]))
  const rotation=Object.fromEntries(types.map(k=>[k,seats(kits[k])]))
  const old=baseline(ref)
  function compare(at,angle,look,plain){
    const groups=[
      old({key:'case',at:at*.95,angle:angle+180,plain}).parts.map(p=>({...p,mesh:shifted(p.mesh,[0,0,3.4])})),
      ...types.map(t=>kits[t].model(simple(t,at*(t==='span'?.322:.95),angle),{plain}))]
    const side=look==='side'
    const pitch=at>0?52:32
    const parts=groups.flatMap((kit,i)=>kit.map(p=>({...p,
      name:(['Plate',...names][i])+' · '+p.name,shift:side?[0,0,(1.5-i)*pitch]:[(i-1.5)*93,0,0]})))
    const alt='Original broad plate, Bow, Glide and Span at the same scale'
    return side?view(parts,[1,-.0001,.003],[0,0,at?12:0],192,at?.9:1.35,alt):
      view(parts,[0,-.26,1],[0,0,3],382,1.82,alt)
  }
  return function scene({page,v,at,angle=0,look,plain=false,path}){
    const kit=kits[v]
    switch(page){
      case 'compare':return compare(at,angle,look,plain)
      case 'cut':
      case 'pickup':return reach(kit,reaches[v][path],at,look,plain)
      case 'hold':return hold(kit,path,at,look,plain)
      case 'mount':return face(kit,rotation[v],gauges[Number(path)],angle,at,look,plain)
      case 'build':return assembly(kit,at,plain)
      default:{
        const state=simple(v,at,angle)
        const parts=kit.model(state,{plain})
        const desc=names[types.indexOf(v)]+' on the Pixel 11 Pro XL'
        const target=[0,centre(v)[1]-7,v==='span'?9:12]
        const shot=look==='joint'?view(parts,[.39,-1,.77],target,108,1.17,desc):
          look==='side'?view(parts,[1,.002,.024],[0,0,7],192,1.50,desc):
          look==='rear'?view(parts,[0,-.001,1],[0,0,0],123,.61,desc):
          view(parts,[.46,-.78,1.22],[0,0,2],178,1.06,desc)
        return {...shot,state}
      }
    }
  }
}
