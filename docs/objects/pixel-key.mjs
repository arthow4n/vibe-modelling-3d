// Use the complete Bridge comparison tools and Arc control. The key
// follows the pin tangent and turns with the wheel at every angle.
import {bridge} from './pixel-bridge.mjs'
import {transverse} from './sections.mjs'
import {action} from './use-sequence.mjs'
import {stock} from './solids.mjs'

export const guide={
  name:'Key · Pixel 11 Pro XL',notice:'Rejected study · Support the dummy throughout · Do not print',
  steps:[
    action('lift','Press the centre',{page:'lift',detail:1},0,[
      [25,5,'Camera down. Reach from USB. The middle pad presses the yellow button. The pins lift the orange loop. The reversed start blocks this finger.'],
      [94,5,'The button travels 1.68 mm. Keep the dummy supported. The middle finger loses contact on its way to the arch. Hands are omitted.']
    ]),
    action('carry','Test the withdrawal',{page:'carry'},0,[
      [180,5,'Attempted motion only. The grip cannot balance the load. The grey block models backing. An external support must carry the dummy.'],
      [0,4,'Return the supported dummy. Release the side grip before turning the case.']
    ]),
    action('turn','Turn with support',{page:'turn'},0,[
      [90,4,'The phone turns around the raised loop. This view shows joint motion. It does not establish a secure handhold.'],
      [0,4,'Bring the supported case back. Keep the finger clear of the guides.']
    ]),
    action('close','Guide the loop down',{page:'close'},94,[
      [0,5,'Support the dummy. Lower the loop towards the camera. The pins push the key up. There is no return spring.']
    ]),
    action('seat','Lower a whole bank',{page:'seat'},0,[
      [24,5,'Lower the entire 65 × 100 mm flat comparison face onto the folded case. Only the fixed lands reach it.'],
      [24,4,'Nominal surfaces only. The short ridge test fails. Lift off the accessory before attempting another pickup.',{detail:1}]
    ])
  ]
}
const move=(m,fn)=>({points:m.points.map(fn),faces:m.faces})
const rad=Math.PI/180
export const stroke=a=>1.20*(.50-Math.sin((30-a)*rad))
export const rockAngle=camera=>camera?-Math.atan(.2/29.4):Math.asin(.2/55)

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
      for(const [x,y,z] of poly)points.push([x,y,z-Math.max(0,(z-3.4)/4.2)*Math.min(.2,.01*Math.abs(y-5))])
      for(let i=2;i<poly.length;i++)faces.push([base,base+i-1,base+i])
    }
  }
  return {points,faces}
}
export function keyStudy(data,failed){
  const base=bridge(data,failed)
  const {bearing,pivot:[,py]}=data
  const rotate=angle=>{
    const c=Math.cos(angle*rad),s=Math.sin(angle*rad)
    return ([x,y,z])=>[x*c-(y-bearing)*s,bearing+x*s+(y-bearing)*c,z]
  }
  const leg=stock()
  leg.block(-80,80,-131,82,-45,-10)
  const backing=leg.finish(),ridge=warp(base.base.plate)
  function pose(state){
    const {page='bank',at=0,detail=false}=state
    if(page==='failure')return base.pose(state)
    const rock=page==='rock',turn=page==='turn',carry=page==='carry',jam=page==='jam'
    const folded=page==='bank'||page==='seat'||rock
    const a=folded?0:turn||carry?94:at
    const swivel=jam?180:page==='bank'?at:0
    const scene=base.pose(rock?{page:'bank',at:0,detail}:folded?state:{...state,page:'lift',at:0})
    for(const part of scene.parts){
      if(part.key==='key'){
        part.name='Guided button'
        part.mesh=move(base.base.key,([x,y,z])=>[x,y,z-stroke(a)])
      }
      if(part.key==='ring')part.mesh=base.raised(-a)
      if(part.key==='rotor')part.mesh=base.base.rotor
      if(['key','rotor','ring'].includes(part.key)){
        if(swivel)part.mesh=move(part.mesh,rotate(swivel))
      }else if(turn)part.mesh=move(part.mesh,rotate(-at))
    }
    if(rock){
      const t=rockAngle(at===1)
      scene.parts.find(p=>p.key==='plate').mesh=ridge
      const face=scene.parts.find(p=>p.key==='gauge')
      face.mesh=move(face.mesh,([x,y,z])=>[x,5+(y-5)*Math.cos(t)-(z-7.6)*Math.sin(t),
        7.6+(y-5)*Math.sin(t)+(z-7.6)*Math.cos(t)])
      face.color='#b44152'
      scene.value=(100*Math.abs(Math.sin(t))).toFixed(3)+' mm end difference'
      scene.cue='Load 8 mm towards '+(at?'the camera. This exceeds the 0.65 mm limit.':'USB. Compare the opposite load.')+
        ' The raised back drops 0.20 mm either side of a high line at Y = 5 mm.'
      scene.eye=[1.5,-.02,.011]
      scene.focus={target:[0,0,6],span:detail?123:190,aspect:1}
      delete scene.support
    }else if(!folded){
      scene.value=turn?at+'° supported turn':carry?at+' mm trial':at+'° · '+stroke(a).toFixed(2)+' mm travel'
      scene.focus={target:detail?[0,bearing,9]:turn?rotate(-at)([0,0,3]):[0,0,3],span:detail?83:190,aspect:1}
      if(jam)scene.cue='Reversed start. The button is still reachable, but the rising bow crosses the same middle finger. The hand is omitted.'
      if(carry){
        scene.parts.push({name:'Pocket backing',key:'leg',kind:'reference',mesh:backing,color:'#a7b3b0'})
        for(const part of scene.parts)part.mesh=move(part.mesh,([x,y,z])=>[-x,(part.key==='leg'?0:at)-y,z])
        scene.focus={target:[0,90,2],span:435,aspect:1}
      }
    }
    return {...scene,fold:a,alt:'Key · '+scene.value}
  }
  function section(scene,which){
    const x={bar:11.124,hinge:19.4837,flange:4.5137}[which]
    const origin=which==='hinge'?py:which==='bar'?bearing:bearing+30.2
    return scene.parts.map(({mesh,color,key})=>{
      const d=transverse(mesh,x).map(loop=>
        'M'+loop.map(([y,z])=>+(y-origin).toFixed(3)+' '+(-z.toFixed(3))).join('L')+'Z').join(' ')
      return {d,fill:color,key}
    })
  }
  return {id:'pixel-key',guide,pose,section,base:base.base}
}
