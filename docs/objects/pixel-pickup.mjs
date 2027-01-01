// A passive test article. Only the probe received a command in the simulation.
// The film and manual view read identical stored samples, including contact loss.
import {stock, oval, unit, cross, dot, subtract, unpack} from './solids.mjs'
import {action} from './use-sequence.mjs'
import {standalone} from './use-video.mjs'

const rad=Math.PI/180
const plus=(p,q)=>p.map((x,i)=>x+q[i])
const scale=(p,k)=>p.map(x=>x*k)
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const upright=([x,y,z])=>[x,z,-y] // USB up, camera down
const colour={body:'#375e65',guide:'#a6b8b2',loop:'#e39630',probe:'#4788be',
  mark:'#cf4053',axis:'#773944',fill:'#6a9c92',bank:'#967bb4'}

function block([a,b,c],[x=0,y=0,z=0]=[]){
  const solid=stock()
  solid.block(x-a,x+a,y-b,y+b,z-c,z+c)
  return solid.finish()
}
function rotate([w,x,y,z],p){
  const q=[x,y,z],t=scale(cross(q,p),2)
  return plus(plus(p,scale(t,w)),cross(q,t))
}
function frame(p,delta){
  const z=unit(delta),x=unit(cross(Math.abs(z[2])>.94?[0,1,0]:[0,0,1],z)),y=cross(z,x)
  return ([a,b,c])=>p.map((v,i)=>v+a*x[i]+b*y[i]+c*z[i])
}
function capsule(radius,stem){
  const length=Math.hypot(...stem),rows=[]
  for(const end of [0,1])for(let i=0;i<=8;i++){
    const t=(i/8-1+end)*Math.PI/2
    const r=radius*Math.max(.0001,Math.cos(t))
    rows.push([end*length+radius*Math.sin(t),0,0,r,r])
  }
  return map(oval(2,rows,32),frame([0,0,0],stem))
}
function shaft(a,b,r){
  const d=plus(b,scale(a,-1))
  return map(oval(2,[[0,0,0,r,r],[Math.hypot(...d),0,0,r,r]],16),frame(a,d))
}

// The rig uses a chain of capsules. Join their visible centreline stations
// here. Contacts and forces come from the stored solve, never this drawing.
function hoop({radius:R,tube:r},sectors){
  const points=[],faces=[],n=20
  for(let i=0;i<sectors;i++){
    const a=2*Math.PI*i/sectors
    for(let j=0;j<n;j++){
      const b=2*Math.PI*j/n,d=R+r*Math.cos(b)
      points.push([d*Math.cos(a),d*Math.sin(a)-R,r*Math.sin(b)])
      const k=i*n+j,l=(i+1)%sectors*n+j,m=(i+1)%sectors*n+(j+1)%n,o=i*n+(j+1)%n
      faces.push([k,l,m],[k,m,o])
    }
  }
  return {points,faces}
}

// A soft contact can stop carrying force while the two surfaces still
// overlap. Measure the signed gap independently from the recorded pose.
// The closest points on two finite segments lie either on a boundary of
// [0,1]² or at the common perpendicular of the two infinite lines.
function probeGap(tip,{trial,stem},g,ring){
  const clamp=x=>Math.max(0,Math.min(1,x))
  const a=dot(stem,stem)
  let start=ring([0,0,0]),best=Infinity
  for(let i=1;i<=trial.facets;i++){
    const theta=i*2*Math.PI/trial.facets
    const end=ring([g.radius*Math.sin(theta),g.radius*(Math.cos(theta)-1),0])
    const v=subtract(end,start),w=subtract(tip,start)
    const b=dot(stem,v),c=dot(v,v),d=dot(stem,w),e=dot(v,w),det=a*c-b*b
    function check(s,t){
      best=Math.min(best,Math.hypot(...w.map((x,j)=>x+s*stem[j]-t*v[j])))
    }
    check(0,clamp(e/c))
    check(1,clamp((e+b)/c))
    check(clamp(-d/a),0)
    check(clamp((b-d)/a),1)
    if(det>1e-12*a*c){
      const s=(b*e-c*d)/det,t=(a*e-b*d)/det
      if(s>0&&s<1&&t>0&&t<1)check(s,t)
    }
    start=end
  }
  return best-trial.radius-g.tube
}

export function nearest(frames,ms){
  let k=0
  frames.forEach(([t],i)=>{if(Math.abs(ms-t)<Math.abs(ms-frames[k][0]))k=i})
  return k
}
export function events({frames,result,trial}){
  const tick=ms=>nearest(frames,ms)
  const list=[['Start',0]]
  if(result.first)list.push(['Touch',tick(result.first.time_s*1000)])
  if(trial.control==='draw'){
    list.push(['Curl',tick(800)])
    if(result.free_at_s)list.push(['Clear',tick(result.free_at_s*1000)])
    if(result.first_loss_s){
      list.push(['Lost',tick(result.first_loss_s*1000)])
      const spans=result.interruptions
      if(spans[0].resumed_ms!=null)list.push(['Force back',tick(spans[0].resumed_ms)])
      if(trial.diagonal)list.push(['Gap',tick(1660)],['Downforce',tick(1683.6)])
      if(spans[0].lost_ms<1850&&spans.at(-1).lost_ms>1850)list.push(['1.85 s',tick(1850)])
      if(spans.length>1){
        list.push(['Last loss',tick(spans.at(-1).lost_ms)])
        if(spans.at(-1).resumed_ms!=null)list.push(['Last catch',tick(spans.at(-1).resumed_ms)])
      }
    }
    if(trial.returning)list.push(['Hold',tick(2550)],['Back',tick(4000)])
  }
  list.push(['End',frames.length-1])
  return list
}

function walkthrough(trials){
  const step=(id,title,cues)=>action(id,title,{page:id},0,cues.map(([ms,seconds,text,detail])=>
    [nearest(trials[id].frames,ms),seconds,text,{detail:detail?1:0}]))
  // Opposed loads have two separate static equilibria. Cut directly
  // between them at the cue boundary, keeping the side view throughout.
  const reversal=(id,title,seconds,first,last)=>action(id,title,{page:id},1,[
    [1,seconds,first,{at:0}],[1,seconds,last,{at:1}]
  ],'detail')
  return {name:'Pixel · Pickup fixture',notice:'DENY · Traces INVALID for human pocket pickup',
    steps:[
      step('lever','Check the opening sign',[
        [47,3,'Only the blue probe is driven. It starts beneath an already raised rim. The red bands mark the hinge.',true],
        [300,3,'The 24.25 mm lever arm opens the ring. This checks direction only. The block stays on the stop.',true]
      ]),
      step('hang','Check the load reading',[
        [1000,3.8,'Start already hooked. No guides. The probe supports the 300 g block at 2.943 N after settling.']
      ]),
      step('miss','Remove the contact',[
        [125,2.6,'Move the probe 35 mm sideways. The unrestrained block falls. The probe carries zero load.']
      ]),
      step('flat','Start flat',[
        [661.2,4,'At 0.6612 s the probe stem points toward the camera. A hand would reach from the USB end.'],
        [800,3.4,'At touch the ring feels a closing moment. It stays shut. Watch the block remain on its stop.',true],
        [1600,2.6,'Withdrawing the probe leaves the block behind. The flat start fails.']
      ]),
      step('slight','Try a slight tilt',[
        [630.4,2.7,'With a 5° start the first touch gives a small opening moment.',true],
        [800,2.7,'Within 15 ms the average moment has reversed. The hoop closes.',true]
      ]),
      {...action('map','Sweep the swivel',{page:'map',route:'inside',tilt:0,diagonal:0,detail:1},0,[
        [355,5.2,'Separate first contacts, 5° apart. Normal pressure alone never opens the flat hoop under this round probe.']
      ]),scale:.2},
      step('reverse','Reverse the hinge',[
        [800,3.8,'Start again at 15° with the hinge toward USB. The hoop swings to about 47°.',true],
        [1800,3,'The probe clears the rim without taking the weight. Opening alone is insufficient.']
      ]),
      step('across','Try a quarter turn',[
        [1523.6,4.2,'At 90° the swivel turns under load. Contact breaks while the block is still inside the guides.'],
        [1627,2.4,'A brief recontact ends in a drop. The guides are still in reach.']
      ]),
      step('carry','Watch the weight transfer',[
        [1582,4.1,'Start at 10°. The hoop supplies 3.20 N on average during withdrawal. Guide drag opposes the lift.'],
        [2700,3.8,'The hoop swings through 27.6° near the end. The probe also touches the backing.']
      ]),
      step('return','Try returning to the guides',[
        [616.4,3.6,'New trial. Start at 10°. Friction turns the first closing normal moment into a small opening moment.',true],
        [1582,4.2,'The ring and block move passively. The last corner clears the guides. The probe can also bear on the back.'],
        [2700,3.4,'The block swings, still on the probe. No static hold or blind entry has been established.'],
        [4800,4.4,'Reverse the probe. The block returns to the guides. Force and overlap spikes leave this reset unresolved.']
      ]),
      step('slip','Lose the load',[
        [1585,4,'New trial. Begin at 15° with friction set to 0.4. The entire block clears.'],
        [1799,2.8,'The first break in contact is at 1.799 s. The block is still moving up.',true],
        [1850,3.8,'The force falls to zero and returns repeatedly. At 1.850 s the hoop gives 6.83 N upward.',true],
        [1918,3.3,'The last contact breaks at 1.918 s. The guide and probe both carry zero load.'],
        [1981,2.8,'Stop the calculation after a 20 mm fall from the peak.']
      ]),
      step('catch','Change only friction',[
        [2700,4.5,'At 0.5 the block stays up briefly. Neither coefficient was measured on the real grip.']
      ]),
      step('diagonal','Approach diagonally',[
        [1643.6,4.2,'New 15° start. On a diagonal pull the force goes to zero. The solver still has 0.034 mm of overlap.'],
        [1660,3.2,'At 1.660 s there is now a 4.24 mm gap between the probe and hoop.',true],
        [1683.6,3.2,'The probe hits the hoop again, pushing 3.07 N downward. It cannot support the block at this instant.',true],
        [2700,3.8,'This run catches again. Other numerical settings drop the block. The diagonal remains unresolved.']
      ]),
      action('bank','Try the solid fill',{page:'bank',size:1,base:-15,above:1},0,[
        [180,3,'Separate coupon. Turn the folded hoop under a full 65 × 100 mm bank shifted 15 mm toward USB.'],
        [180,3,'The bank seats on this ideal plane. The fill exceeds the material allowance and blocks the recorded path.',{above:0}]
      ]),
      reversal('disc','Check a small face',2.8,
        'A 40 mm disc on a 0.20 mm ridge tips by 0.573°, even with support under both halves.',
        'Reverse the pressure on the same gauge. The slope changes sign.'),
      reversal('full','Load the full bank',3.4,
        'New back with 0.20 mm of height variation. Load the bank toward USB. Its face rises 0.351 mm.',
        'Press toward the camera. The bank rises 0.690 mm across its face. The limit is 0.65 mm.'),
      reversal('shift','Move to the small disc',3.4,
        'The shifted 40 mm disc tips 0.955° under a USB load. The recessed rim leaves grasp access unverified.',
        'Reverse the load. The disc tips the other way. Both slopes exceed 0.5°. Skip printing.')
    ]}
}

export function fixture(data){
  const {geometry:g,trials,contacts,support:s}=data
  const body=block(g.half,g.mid),guides=g.guides.map(([key,size,centre])=>[key,block(size,centre)])
  const tube=hoop(g,32),smooth=hoop(g,96)
  const probes=Object.fromEntries(Object.entries(trials).map(([k,t])=>[k,capsule(t.trial.radius,t.stem)]))
  const fills=unpack(data.fills)
  const witness=s.witnesses
  const gauges=[[60,95],[65,100],[70,110],[40,0],[56,0],[70.6,102],[70.6,104],[72,103]]
  function pose(state){
    const {page,at,detail=false}=state,parts=[],pins=[]
    const trial=trials[page],survey=page==='map',seat=!trial&&!survey
    let yaw=0,tilt=0,offset=[0,0,0],q=[1,0,0,0],probe,tip,contact,reading,value
    function add(key,name,mesh,color,position=p=>p){
      const point=seat?([x,y,z])=>[y,-x,z]:upright
      parts.push({key,name,color,mesh:map(mesh,p=>point(position(p)))})
    }
    const local=p=>plus(offset,rotate(q,p))
    if(trial){
      const f=trial.frames[at]
      offset=f.slice(1,4)
      q=f.slice(4,8)
      yaw=f[8]
      tilt=f[9]
      tip=f.slice(10,13)
      probe=probes[page]
      contact=f[19]
      value=(f[0]/1000).toFixed(4)+' s · '+tilt.toFixed(1)+'°'
      reading=f
      if(['draw','lever'].includes(trial.trial.control)){
        for(const [key,mesh] of guides)add(key,'Fixed guide · '+key,mesh,colour.guide)
      }
    }else if(survey){
      const {route='inside',diagonal=0}=state
      yaw=at
      tilt=state.tilt??0
      reading=contacts.find(d=>d.tilt===tilt&&d.route===route&&d.diagonal===diagonal).rows[at/5]
      tip=reading.slice(3,6)
      contact=reading.slice(6,9)
      probe=capsule(6.75,[0,0,.001])
      value=at+'° · '+reading[0].toFixed(2)+' mm'
    }else if(page==='bank')yaw=at
    const a=rad*yaw,b=rad*tilt,c=Math.cos(a),u=Math.sin(a)
    const ring=([x,y,z])=>{
      const v=g.radius+y*Math.cos(b)+z*Math.sin(b)
      return local([c*x-u*v,g.centre+u*x+c*v,g.pivot-y*Math.sin(b)+z*Math.cos(b)])
    }
    add('body','Test block',body,colour.body,local)
    if(!seat){
      pins.push({point:upright(ring([0,0,0])),text:'Free hinge',color:colour.axis})
      if(contact){
        const torque=survey?reading[0]:reading[16]
        const transfer=trial&&(reading[18]>0&&trial.trial.control==='draw'||trial.trial.control==='hang')
        const text=transfer?'Hoop '+(reading[13]>=.005?'+':'')+reading[13].toFixed(2)+' N':
          Math.abs(torque)<1e-6?'Contact':torque>0?'Opening push':'Closing push'
        pins.push({point:upright(contact),text,color:(transfer?reading[13]:torque)>0?'#006050':'#a13645'})
      }else if(trial?.result.first&&trial.trial.control==='draw'&&reading[0]+1e-6>=1000*trial.result.first.time_s){
        // No compression-weighted centre is defined. Point at the probe.
        const lost=reading[0]+1e-6>=1000*(trial.result.first_loss_s??Infinity)
        pins.push({point:upright(tip),text:lost?'Lost · 0.00 N':'Hoop 0.00 N',color:'#a13645'})
      }else if(!detail){
        pins.push({point:upright(local([0,-g.half[1],0])),text:'USB end',color:colour.body})
      }
    }
    add('ring','Free hoop',survey?smooth:tube,colour.loop,ring)
    for(const sign of [-1,1]){
      add('axis'+sign,'Hinge mark',shaft([sign*2,0,0],[sign*4,0,0],2.42),colour.axis,ring)
    }
    if(tip){
      add('probe',survey?'Spherical tip':'Driven probe',probe,colour.probe,p=>plus(p,tip))
      if(contact)add('contact','Contact centre',capsule(1.05,[0,0,.001]),colour.mark,p=>plus(p,contact))
    }
    let eye=detail?[1,.47,.33]:[.86,1.52,.68]
    let target=upright(local(detail?[0,g.centre,12]:[0,-3,3])),span=detail?68:218
    // Sight down the stem so it cannot hide the gap on the diagonal draw.
    if(detail&&page==='diagonal'){
      eye=upright(trial.stem)
      span=54
    }
    if(seat){
      const flat=page==='bank',test=witness[page]
      const [width,length]=flat?gauges[state.size??1]:[test.width,test.length]
      const x=flat?(state.x??0):0
      const y=flat?(state.base??0)+(state.y??0):test.centre_y
      const skew=flat&&length?(state.skew??0):0
      const angle=flat?0:rad*test.states[at].tilt_deg
      const lift=flat&&state.above?48:0
      const crest=flat?0:test.crest
      const top=s.top_mm
      const tool=length?block([width/2,length/2,4.5],[0,0,4.5]):
        oval(2,[[0,0,0,width/2,width/2],[9,0,0,width/2,width/2]],96)
      const gauge=([i,j,k])=>{
        const w=i*Math.sin(rad*skew)+j*Math.cos(rad*skew)+y-crest
        return [x+i*Math.cos(rad*skew)-j*Math.sin(rad*skew),
          crest+w*Math.cos(angle)-k*Math.sin(angle),top+lift+w*Math.sin(angle)+k*Math.cos(angle)]
      }
      add('fill','Fixed land above 3.40 mm',fills[page],colour.fill)
      add('gauge','Complete rigid gauge',tool,colour.bank,gauge)
      if(flat){
        const [i,j,k]=gauge([0,0,9])
        pins.push({point:[j,-i,k],text:length?width+' × '+length+' mm':'Ø'+width+' mm',color:'#624d86'})
        if(!detail){
          const [i,j,k]=ring([0,-2*g.radius,g.tube])
          pins.push({point:[j,-i,k],text:'Folded hoop',color:'#874707'})
        }
      }
      if(!flat){
        const {load_y:load}=test.states[at]
        const z=top+(load-crest)*Math.tan(angle)+9/Math.cos(angle)
        const arrow=oval(2,[[z,0,load,.09,.09],[z+5,0,load,2.7,2.7],
          [z+5.01,0,load,1,1],[z+16,0,load,1,1]],18)
        add('load','Normal load position',arrow,colour.mark)
        const measure=length?test.states[at].rise_mm.toFixed(3)+' mm':Math.abs(test.states[at].tilt_deg).toFixed(3)+'°'
        pins.push({point:[load,0,z+16],text:(at?'Camera':'USB')+' · '+measure,color:'#923746'})
        pins.push({point:[crest,-test.arm,top],text:'Ridge below',color:colour.body})
      }
      reading={width,length,x,y,skew,angle,lift,test}
      value=flat?at+'° swivel':(at?'Camera':'USB')+' · '+test.states[at].rise_mm.toFixed(3)+' mm'
      eye=detail?[.001,-1,.008]:[.65,-1.05,1.3]
      target=detail?[y,0,10+lift/2]:[0,0,6+lift/2]
      span=detail?Math.max(length+20,95):198
    }
    const gap=trial?probeGap(tip,trial,g,ring):null
    return {parts,pins,eye,focus:{target,span,aspect:1},reading,value,tilt,yaw,gap,
      alt:'Pixel pickup fixture · '+page+' · '+value}
  }
  return {id:'pixel-pickup',pose,guide:walkthrough(trials),data,gauges}
}

export const load=standalone(import.meta.url,async()=>{
  const response=await fetch(new URL('./pixel-pickup.json',import.meta.url))
  if(!response.ok)throw Error('Missing fixture traces')
  return fixture(await response.json())
})
