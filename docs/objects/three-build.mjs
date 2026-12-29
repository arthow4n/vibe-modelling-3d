// Assembly snapshots. No motion is interpolated between these steps.
import {oval} from './solids.mjs'
import {map} from './pocket-use.mjs'
import {around,centre,ridge,spanLimit} from './three-model.mjs'
import {rotate} from './myohand.mjs'

const mount=[
  ['Frame','Pass the raised grip through the circular mouth from the dotted side. Seat the wide flange in the recess. The frame is shown lifted away.'],
  ['Shield','Look from the board side. Lay the flat shield over the joint. The smooth face goes against the board.'],
  ['Backed','Tape the frame edges to a smooth rigid dummy. Leave the grip free. The dummy here measures 81 × 167 × 10 mm.']]
const loops=[
  ['Carrier','Set the PETG carrier on its broad flange. Face the short end of the opening towards you.'],
  ['Hoop','Lower the hoop between the cheeks with its broad flat face up and the curve towards USB.'],
  ['Axle','Feed a straight 42 mm piece of 1.75 mm PETG filament from one side through the loop and the far cheek. Centre both ends.'],
  ['Check','Swing the hoop past upright. Hold the pin centred until the frame covers its ends.']]
const arch=[
  ['Rails','Start with the back of the carrier facing you. Clear all four slots of strings. Keep the circular sheet to hand.'],
  ['Feed','Push each eye up from behind. Point the closer pair of studs outwards and the wider pair inwards. Both sets run under the sloped rails.'],
  ['Feet','Keep the four studs under their rails. Back the feet on a smooth sheet, slide them inwards and lean the eyes together.'],
  ['Sleeve','Hold the sleeve between the inner eyes. Form one head on a 47 mm piece of straight 1.75 mm PETG filament. Practise on scrap first.'],
  ['Pin','Thread the plain end through all four eyes and the sleeve. The trailing head is already formed. Protect the eye with a thin metal shim.'],
  ['Heads','Form the other end. Aim for heads about 3.1 mm wide and 0.5 mm thick. Leave about 0.5 mm total side play. Reject cracks or a fused joint.']]

export function instructions(type){
  const seq=type==='span'?[...arch]:[...loops]
  if(type==='glide'){
    seq[0]=['Carrier','Dry fit the bare carrier first. Two thin corners of the fixed pad can catch. If needed, file just those overhangs flush with the round boss. Leave the flange, ramps and frame intact.']
    seq[1]=['Hoop','Face the ramps towards USB. Lower both little followers onto their low ends. The fixed centre pad comes through the loop.']
    seq[2]=['Axle','At the USB end of the slots, pass 42 mm of straight 1.75 mm PETG filament through the first cheek, the loop and the far cheek. Centre it.']
    seq[3]=['Slide','Push the outer curve away. Both heels should climb together. The pin can travel 3.6 mm. Check the pin returns as you close. Try a light draw towards the free end if it sticks.']
  }
  seq.push(mount[0])
  if(type==='glide')seq.push(['Rest','Seat the oblong support from the board side with its broad foot facing you. Keep the printed top facing out.'])
  seq.push(mount[1],mount[2])
  return seq
}

export function assembly(kit,at,plain){
  const {type}=kit
  const tag=instructions(type)[at][0]
  const archway=type==='span'
  const state=archway?{usb:spanLimit,camera:spanLimit}:{fold:90}
  const axis=centre(type)
  const parts=[]
  const add=(name,pose={},offset)=>{
    const part=kit.item(name,pose,plain)
    if(offset)part.shift=offset
    parts.push(part)
    return part
  }
  const task=['Frame','Rest','Shield','Backed'].includes(tag)
  const ready=tag==='Backed'
  const aroundBack=['Rails','Feed','Rest','Shield'].includes(tag)
  const front=tag==='Frame'
  const pin=tag==='Axle'||tag==='Pin'
  const eye=aroundBack?[.25,.78,-1.2]:front?[1,.12,.43]:
    ready?[.27,-.63,1.3]:tag==='Feet'?[.64,-.83,.47]:[.30,-.85,.78]
  const view={parts,eye,alt:instructions(type)[at][1],focus:{
    target:[pin?8:0,ready?-4:task?-27:axis[1]-(archway?0:8),task?8:archway?10:4],
    span:ready?198:task?152:pin?102:archway?90:78,aspect:1.04}}
  const pose=ready?{}:state
  if(task){
    for(const key of Object.keys(kit.local))add(key,pose)
    add('frame',{},front?[0,0,33]:null)
    if(tag==='Shield'||ready)add('shield',{},ready?null:[13,0,-16])
    if(type==='glide'&&!front)add('rest',{},tag==='Rest'?[0,0,-12]:null)
    if(ready)parts.unshift({name:'Rigid dummy',kind:'reference',color:'#c6b8a4',
      mesh:oval(2,[[-10,0,0,40.5,83.5],[0,0,0,40.5,83.5]],128,.14)})
    return view
  }
  add('hub')
  if(!archway){
    const test=tag==='Check'?state:tag==='Slide'?{fold:17}:{}
    if(at>=1)add('ring',test,at===1?[0,0,8]:null)
    if(at>=2)add('axle',test,pin?[21,0,0]:null)
    return view
  }
  if(at===0)return view
  const stand=tag==='Feed'||tag==='Feet'
  for(const name of ['inner','inner_l','outer','outer_l']){
    const link=add(name,stand?{}:state)
    if(stand){
      const sign=name.startsWith('inner')?1:-1
      const axisAt=[0,axis[1]+sign*21.3,2.75]
      const tilt=rotate([1,0,0],-sign*Math.atan2(21.3,2.65))
      link.mesh=map(link.mesh,p=>around(p,axisAt,tilt))
      link.shift=[0,-sign*(at===1?11.3:spanLimit),at===1?-17:0]
    }
  }
  if(at>=3)add('roller',state,at===3?[0,0,9]:null)
  if(tag==='Pin'){
    const z=ridge(spanLimit,spanLimit).z
    const row=(x,r)=>[x,axis[1],z,r,r]
    const rod=add('axle',state,[19,0,0])
    rod.mesh=oval(0,[row(-23.5,.875),row(21.88,.875),row(21.88,1.55),row(22.40,1.55)])
  }
  if(tag==='Heads')add('axle',state)
  return view
}
