// Camera up, USB down. The phone turns around the grip, so both hands
// and movie exports can use the same world location for a held loop.
import {unpack} from './solids.mjs'
import {transverse} from './sections.mjs'
import {action} from './use-sequence.mjs'

const radians=Math.PI/180
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const names={plate:'Rigid back',rotor:'Swivel',ring:'Ring and pivots',sleeve:'Soft rim',
  shield:'Cover',dummy:'Inert dummy',gauge:'56 mm gauge'}

export const guide={
  name:'Arc · Pixel 11 Pro XL',notice:'Unprinted · Support a dummy over padding',
  steps:[
    action('lift','Hook from USB',{page:'lift',detail:1},0,[
      [16,4.5,'Support the dummy. Slide your middle finger low along the scoop from USB. A high fingertip can ride over.'],
      [105,5,'Raise the bow and curl through. Take the edges before lifting. Keep skin clear of the two arches.',{detail:0}]
    ]),
    action('turn','Turn for a photo',{page:'turn'},0,[
      [90,5,'Support the dummy with your other hand. Relax the edge grip, keep a finger through and turn to landscape.'],
      [0,4,'Turn back to portrait. Line up the two short marks above the swivel.']
    ]),
    action('close','Fold towards USB',{page:'close'},105,[
      [30,4,'Keep the dummy supported. Slide your finger out towards USB. Guide the bow down.'],
      [0,4.5,'Fold flat over the scoop. Stop if it catches, a pivot lifts or the back moves in the rim.',{detail:1}]
    ])
  ]
}

export function arc(data){
  const base=unpack(data.meshes),colors=data.colors
  const {bearing,pivot:[,py,pz]}=data
  function raised(angle){
    if(!angle)return base.ring
    const c=Math.cos(angle*radians),s=Math.sin(angle*radians)
    return map(base.ring,([x,y,z])=>[x,py+(y-py)*c+(z-pz)*s,pz-(y-py)*s+(z-pz)*c])
  }
  function spin(angle){
    const c=Math.cos(angle*radians),s=Math.sin(angle*radians)
    return ([x,y,z])=>[x*c-(y-bearing)*s,bearing+x*s+(y-bearing)*c,z]
  }
  function pose({page='lift',at=0,detail=false,plain=false}){
    const turn=page==='turn',mount=page==='mount',fold=turn?105:mount?0:at
    const rotate=spin(-at)
    const parts=Object.entries(base).filter(([key])=>mount||key!=='gauge').map(([key,obj])=>{
      const moving=key==='ring'||key==='rotor'
      const ref=key==='dummy'||key==='gauge'
      let mesh=key==='ring'?raised(fold):obj
      if(turn&&!moving&&at%360)mesh=map(mesh,rotate)
      if(mount&&moving&&at)mesh=map(mesh,spin(at))
      const warn=mount&&key==='gauge'&&at>=6
      return {key,mesh,name:names[key],kind:ref?'reference':'print',
        color:warn?'#b64651':plain&&!ref?'#537374':colors[key]}
    })
    let eye=detail?[.77,-1,.80]:[.40,-.66,1.32]
    let focus=detail?{target:[0,-35,7],span:90}:{target:turn?rotate([0,0,3]):[0,0,3],span:187}
    if(mount){
      eye=detail?[1,-.38,.26]:[.15,-.31,1.40]
      if(detail)focus={target:[0,-20,3],span:87}
    }
    focus.aspect=1
    const value=mount?at+'° off centre':turn?at+'° phone turn':fold+'° lift'
    return {parts,eye,focus,value,fold,alt:'Arc · '+value}
  }

  // The actual displayed meshes, cut at a journal and across the outer
  // flange. Section planes avoid vertices exactly on the slicing plane.
  function section(scene,which){
    const pivot=which==='hinge'
    const x=pivot?19.4837:4.5137
    const origin=pivot?py:bearing+24.6
    return scene.parts.map(({mesh,color,key})=>{
      const d=transverse(mesh,x).map(loop=>
        'M'+loop.map(([y,z])=>+(y-origin).toFixed(3)+' '+(-z.toFixed(3))).join('L')+'Z').join(' ')
      return {d,fill:color,key}
    })
  }
  return {id:'pixel-arc',pose,guide,section,base,raised}
}
