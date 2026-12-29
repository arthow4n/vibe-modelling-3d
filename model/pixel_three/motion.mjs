// Inverse kinematics for the three proposed pickups. We choose joint
// postures, steering, the axis of approach and a mechanical branch.
// Contact with the *full* posed skin fixes the remaining translation.
import {add} from '../../docs/objects/myohand.mjs'
import {subtract} from '../../docs/objects/solids.mjs'
import {camLimit,centre,turn,spanLimit} from '../../docs/objects/three-model.mjs'
import {meet,above} from './contact.mjs'

const clamp=t=>Math.max(0,Math.min(1,t))
export function lane(type,state,{head=0,angle=0,offset=0}={}){
  const axis=centre(type)
  const [x,y]=add(axis,turn([1.66+offset,state.y-axis[1],0],head))
  return {...state,x,y,head,angle}
}

function through(type,p,opts){
  const {head=0}=opts
  return meet(type,lane(type,p,opts),turn([0,1,0],head))
}

// Move over the USB edge and follow the actual terrain. An elevated
// starting pad is an offset from that terrain, not a smaller finger.
export function lead(type,initial,opts,steps){
  const {head=0,gap=0,level=false}=opts
  const axis=centre(type)
  const y1=axis[1]+turn(subtract([initial.x,initial.y,0],axis),-head)[1]
  const y0=axis[1]+(-84-axis[1])/Math.cos(head*Math.PI/180)
  return Array.from({length:steps},(_,i)=>{
    const y=y0+(y1-y0)*i/steps
    const p=lane(type,{...initial,y},opts)
    const deck=above(type,p)
    p.z=Math.max(initial.z,deck.z+.01+(level?0:gap),y<(type==='span'?-53:-65)?3.41+gap:0)
    return {state:p}
  })
}

export function hoop(type,fold,opts={}){
  const {gap=0}=opts
  // Pad runs lightly along the floor, then the wrist rises, the finger
  // straightens to pass the crossbar, then bends again to take hold.
  const path=fold<6?.41+fold*(.296/6):
    fold<12?.706+(fold-6)*(1.28/6):
    fold<25?1.986+(fold-12)*.235:
    fold<40?5.041+(fold-25)*.21:
    8.191+(fold-40)*.07-Math.max(0,fold-81)*.2
  const z=path+gap*clamp(1-fold/28)
  const p={y:-52.1,z,fold,
    curl:Math.max(0,fold-81)/25,ext:clamp((fold-55)/36)}
  if(opts.level)p.z=Math.max(3.41,path)
  if(opts.low){
    const t=clamp((70-fold)/25)
    p.open=7*t
    p.wrist=(2-2*clamp(fold/40))*t
    p.thumb=[.30,-.375,-.2,0]
    p.bend=8+3*clamp(1-fold/50)
    p.bank=5*t
  }
  return through(type,p,opts)
}

export function arch(opts={}){
  const {head=0,angle=0,gap=0,roll=0,fan=0}=opts
  const backwards=Math.cos((angle-head)*Math.PI/180)<0
  const feet=(a,b)=>backwards?{usb:b,camera:a}:{usb:a,camera:b}
  function push(a){
    const path=a<4?.41+.08*a:.73+.301*(a-4)
    const p={...feet(a,0),roll,fan:fan*clamp((a-5)/10),y:-22.35,z:path+gap*clamp(1-a/6),second:backwards}
    if(opts.low){
      const t=clamp((spanLimit-a)/5)
      p.open=7*t
      p.wrist=2*t
      p.thumb=[.2+.1*t,-.25-.125*t,-.2,0]
      p.bend=8+3*t
      p.bank=5*t
    }
    // A lateral correction is an explicit movement of the hand. It
    // starts after contact and moves back to the middle of the lane.
    const offset=opts.realign?opts.offset*clamp((6.4-a)/6):opts.offset
    return through('span',p,{...opts,offset})
  }
  // At the first end stop the hand is already touching the underside.
  // Exchange the unknown from forward travel to normal travel. Start at
  // the *same* position in both solutions and advance across the sleeve.
  const end=push(spanLimit)
  if(!end)return ()=>null
  const axis=centre('span')
  const y0=axis[1]+turn(subtract([end.state.x,end.state.y,0],axis),-head)[1]
  function carry(t,far){
    const p={...feet(spanLimit,far),y:y0+(1.5-y0)*t,z:0,roll,
      second:!backwards,fan:fan*clamp(2-t*2),ext:clamp(t*1.6),spread:t}
    if(opts.long)Object.assign(p,{bank:9*t,tilt:2-8*t})
    else Object.assign(p,{bank:4*t,tilt:2+4*t,thumb:[.2+.1*t,-.25-.125*t,-.2,0]})
    return meet('span',lane('span',p,opts.realign?{...opts,offset:0}:opts),[0,0,1])
  }
  // With the hand above the screen plane, the contact can cease
  // driving the far pair before the inner stop. Stop at that limit.
  let travel=spanLimit
  if(!opts.long){
    let lo=0,hi=spanLimit
    if(carry(1,hi).drive<0){
      if(carry(1,0).drive<=0)throw Error('No positive far-foot contact')
      for(let k=0;k<14;k++){
        const mid=(lo+hi)/2
        if(carry(1,mid).drive>0)lo=mid
        else hi=mid
      }
      travel=lo
    }
  }
  // The second half of a is a path parameter, not extra foot travel.
  return a=>{
    if(a<=spanLimit)return push(a)
    const t=(a-spanLimit)/spanLimit
    return carry(t,travel*t)
  }
}

export function sequence(type,opts={},density=1){
  const archway=type==='span'
  const solve=archway?arch(opts):a=>hoop(type,a,opts)
  const stops=archway?[[0,0],[.4,3],[2,4],[4,4],[8,5],[spanLimit,8],[spanLimit*2,16]]:
    [[0,0],[6,3],[12,3],[camLimit,3],[25,4],[40,6],[55,5],[81,9],[95,6]]
  const steps=[0]
  for(let i=1;i<stops.length;i++){
    const [max,n]=stops[i],base=stops[i-1][0]
    for(let j=1;j<=n*density;j++)steps.push(j===n*density?max:base+(max-base)*j/(n*density))
  }
  const moving=steps.filter(s=>s>=(opts.start??0)).map(solve)
  if(moving.some(row=>!row))throw Error(type+' misses on the prescribed lane')
  if(opts.hook)settle(moving,density,opts.long)
  return [...lead(type,moving[0].state,opts,(archway?18:12)*density),...moving]
}

// The hand has passed under Span. Curl without further forward travel.
// The sleeve can now push the far feet OUT. Solve for their new position
// as well as the hand height. Remain just on the driving side of neutral
// work. This branch is for free-running tracks, without static friction.
function settle(rows,density,long){
  const start=rows.at(-1).state
  const side=start.second?'camera':'usb'
  const hold=(curl,value)=>meet('span',{...start,z:0,curl,[side]:value},[0,0,1])
  const first=long?.16:.005,last=long?.72:.50
  for(let i=1;i<=4*density;i++)rows.push(hold(first*i/(4*density),start[side]))
  for(let i=1;i<=14*density;i++){
    const curl=first+(last-first)*i/(14*density)
    let upper=rows.at(-1).state[side],lower=upper-1.6
    let row=hold(curl,upper)
    if(row.drive>=0||hold(curl,lower).drive<=0)throw Error('Missing far-foot balance')
    for(let k=0;k<12;k++){
      const mid=(upper+lower)/2
      const step=hold(curl,mid)
      if(step.drive<0){
        upper=mid
        row=step
      }else lower=mid
    }
    const inward=start.second?row.near:row.far
    if(inward<=0||row.drive<-.001)throw Error('Unstable arch at '+curl)
    rows.push(row)
  }
}
