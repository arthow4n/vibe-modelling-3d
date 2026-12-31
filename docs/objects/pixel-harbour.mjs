// The manual review and the video worker use the same fitted meshes and motion.
import {unpack} from './solids.mjs'
import {action} from './use-sequence.mjs'

const guide={
  name:'Harbour · Pixel 11 Pro XL',notice:'Rejected study · Keep the dummy supported · Skip printing',
  steps:[
    action('lift','Try the pickup',{page:'lift'},0,[
      [0,4,'Camera down in the pocket. The middle finger reaches from USB. The hand test cannot establish a first pull. Stop the pickup here.'],
      [30,4,'The next views impose motion with the phone supported. The folded grip has no separate release. The finger and pocket are omitted.',{detail:1}],
      [90,4,'Two shoulders run inside the back. A finger would have to enter the opening and take the load. This transfer remains unresolved.']
    ]),
    action('turn','Check the swivel',{page:'turn'},0,[
      [90,4,'With the phone still supported, turn the raised loop across the case. Pulling on one shoulder could make it bind.'],
      [0,3.5,'Return to the first angle. Release and withdrawal have no verified hand path.']
    ]),
    action('close','Fold back',{page:'close'},90,[
      [0,4,'Guide the loop down by hand. A level bank needs the entire ring to stay below the back in any folded position.']
    ]),
    action('seat','Try a whole bank',{page:'seat'},0,[
      [24,4,'Lay the supported case down. Lower a flat 65 × 100 mm test face. The fixed back carries it on both sides of the opening.'],
      [24,3.5,'Sight along the back. The ring is still attached and folded. This is the nominal shape.',{detail:1}],
      [0,3,'Lift the bank clear. The next test uses a smaller face and an uneven back.']
    ]),
    action('rock','Change the load',{page:'rock',detail:1},0,[
      [0,4,'A 0.20 mm crest sits under a 40 mm disc. A load towards USB tilts it by 0.573 degrees.'],
      [1,4,'Move the load towards the camera. The slope reverses. Both sides exceed the 0.5 degree limit. Reject the design.']
    ])
  ]
}
const rad=Math.PI/180
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const cross=([x,y],[u,v],[p,q])=>(u-x)*(q-y)-(v-y)*(p-x)
export const gauges={65:[65,100],60:[60,95],70:[70,110],40:[40,0],56:[56,0]}

// Keep the shared fixture math and split the back at all three ridge breaks.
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

// Put actual vertices on the profile breaks. A long original triangle
// would otherwise span the high strip in the middle of a flat land.
function warp(mesh){
  const points=[],faces=[]
  function cut(poly,y,sign){
    const out=[]
    for(const [i,p] of poly.entries()){
      const q=poly[(i+1)%poly.length]
      if(sign*(p[1]-y)>=0)out.push(p)
      if((q[1]-y)*(p[1]-y)<0){
        const t=(y-p[1])/(q[1]-p[1])
        out.push(p.map((v,j)=>v+t*(q[j]-v)))
      }
    }
    return out
  }
  for(const f of mesh.faces){
    let polys=[f.map(i=>mesh.points[i])]
    for(const y of [-15,5,25])polys=polys.flatMap(p=>
      p.some(v=>v[1]<y)&&p.some(v=>v[1]>y)?[cut(p,y,1),cut(p,y,-1)]:[p])
    for(const poly of polys){
      const base=points.length
      for(const [x,y,z] of poly)points.push([x,y,z-Math.max(0,(z-3.4)/3.6)*Math.min(.2,.01*Math.abs(y-5))])
      for(let i=2;i<poly.length;i++)faces.push([base,base+i-1,base+i])
    }
  }
  return {points,faces}
}

export function harbour(data){
  const base=unpack(data.meshes),tools=unpack(data.gauges)
  const {bearing,pivot:[,py,pz],plane}=data
  const names={back:'Fixed back',loop:'Hoop',floor:'Bearing floor',phone:'Reference phone',rim:'Flexible rim'}
  let crest,cache
  function pose(state) {
    const {page='bank',at=0,detail=false,plain=false}=state
    const bank=page==='bank',seat=page==='seat',rock=page==='rock'
    const showing=bank||seat||rock
    const fold=showing?0:page==='turn'||page==='room'?90:at
    const yaw=bank||page==='turn'?at:0
    const c=Math.cos(fold*rad),s=Math.sin(fold*rad)
    const u=Math.cos(yaw*rad),v=Math.sin(yaw*rad)
    function raised([x,y,z]){
      const arm=py-bearing+c*(y-py)+s*(z-pz)
      return [u*x-v*arm,bearing+v*x+u*arm,pz-s*(y-py)+c*(z-pz)]
    }
    const parts=Object.entries(base).map(([key,m])=>{
      let mesh=key==='loop'?map(m,raised):m
      if(rock&&key==='back')mesh=crest??=warp(m)
      if(!showing)mesh=map(mesh,([x,y,z])=>[-x,-y,z])
      return {key,mesh,name:names[key],color:plain&&key!=='phone'?'#598196':data.colors[key]}
    })
    let eye=detail?[.74,-.64,.52]:[.18,-.78,1.38]
    let focus={target:detail?[0,-bearing,11]:[0,0,4],span:detail?78:193,aspect:1}
    let value=page==='turn'?yaw+'° swivel':fold+'° open'
    const scene={parts,fold,yaw}
    if(page==='room'){
      // Reuse the faceted circular gauge at the exact diameter and span
      // tested by room.py. Only the exact solid comparison gives volumes.
      const probe=state.gauge
      const {diameter_mm:d,raise_mm:rise,degrees}=probe
      const b=degrees*rad,along=Math.cos(b),down=Math.sin(b)
      const mesh=map(tools[40],([x,y,z])=>{
        const w=z*4-18,h=-y*d/40
        return [-x*d/40,-py-along*w-down*h,pz+py-bearing+3.85+rise-down*w+along*h]
      })
      const hit=probe.loop_mm3+probe.back_mm3+probe.floor_mm3>.001
      parts.push({key:'probe',name:'Ø'+d+' mm test rod',kind:'reference',mesh,
        color:hit?'#b74e59':'#277e68'})
      value='Ø'+d+' · +'+rise.toFixed(2)+' mm · '+degrees+'°'
      focus={target:detail?[0,-py,13]:[0,0,4],span:detail?73:193,aspect:1}
      eye=detail?[1,.15,.18]:[.6,-.84,.85]
    }
    if(showing){
      const size=bank?+(state.size||65):rock?40:65
      const [width,length]=gauges[size]
      const x=bank?+(state.x||0):0
      const y=bank?+(state.y||0)+ +(state.base||0):rock?5:0
      const skew=bank&&length?+(state.skew||0):0
      const key=[size,x,y,skew].join('/')
      if(cache?.key!==key)cache={key,result:contact(data.sites,width,length,x,y,skew)}
      const tip=rock?(at===1?-1:1)*Math.atan(.01):0
      const lift=seat?24-at:bank&&state.above?18:0
      const z=plane+lift
      const a=Math.cos(skew*rad),b=Math.sin(skew*rad)
      const m=Math.cos(tip),n=Math.sin(tip)
      const mesh=map(tools[size],([i,j,k])=>[
        x+i*a-j*b,y+(i*b+j*a)*m-k*n,z+k*m+(i*b+j*a)*n])
      const label=length?width+' × '+length+' mm bank':'Ø'+width+' mm disc'
      parts.push({key:'gauge',name:label,kind:'reference',mesh,color:rock?'#b74e59':'#8875ac'})
      eye=detail?[1.5,-.001,.018]:[1.2,-.63,.69]
      focus={target:detail?[0,y,6+lift/2]:[0,-2,lift/2+3],span:detail?(rock?72:145):190,aspect:1}
      value=rock?(at?'Camera':'USB')+' · '+(Math.abs(tip)/rad).toFixed(3)+'°':
        seat?lift+' mm above back':at+'° folded swivel'
      Object.assign(scene,{support:rock?null:cache.result,label,lift,tip,z})
    }
    return {...scene,eye,focus,value,alt:'Harbour · '+(scene.label??'USB up')+' · '+value}
  }
  return {id:'pixel-harbour',guide,pose}
}
