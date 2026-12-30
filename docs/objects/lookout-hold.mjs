// One purchase through rocking, extraction and refitting. All positions
// use the product viewer's transform, including the loose part.
import {jointPath,reach} from './myoarm.mjs'
import {handParts} from './myohand.mjs'
import {forearm} from './palm.mjs'
import {stock,unpack} from './solids.mjs'
import {placement} from './lookout.mjs'

export const grip={start:0,acquire:18,raised:39,align:69,free:83,release:106,end:124}
const phases=[
  [12,'Reach down with the thumb on the near side and index finger on the far side.'],
  [18,'Close the pads onto opposite sides of the brush. Keep the left hand on the shoulders.'],
  [24,'Begin the lift. The tip rises as the whole brush rocks.'],
  [39,'Rock up to the rear stop. Keep the root seated.'],
  [60,'Bring it back to rest over the shoulders.'],
  [69,'Lift to 12°, just short of halfway.'],
  [83,'Hold that angle and lift up and back. Keep the other fingers clear.'],
  [97,'Keep the same pinch. Slide down towards the nose until the pivots are in the eye.'],
  [106,'Rock forwards onto the stop before letting go.'],
  [112,'Open the pinch. The brush rests on the inclined seat.'],
  [124,'Lift the right hand clear. The left hand still braces the shoulders.']
]
function smooth(t){return t*t*(3-2*t)}

export function handle(data,posture){
  const {body,tail}=unpack(data.parts)
  const pose=jointPath(posture.turn),rise=jointPath(posture.lift),approach=jointPath(posture.reach)
  const centre=posture.centre
  const support=reach('l',posture.left,centre)
  const fixed={name:'Shoulder hand',mesh:forearm(support,220),color:'#e4b79b'}
  const desk=stock()
  desk.block(-450,450,-80,225,-25,0)
  const bench={name:'Table',mesh:desk.finish(),color:'#c7c3b4'}
  function atFrame(at){
    const t=Math.min(at,grip.end-at)
    const fingers=posture.fingers.slice()
    if(t<grip.acquire){
      const blend=smooth(Math.min(1,(grip.acquire-t)/6))
      posture.open.forEach((v,i)=>{fingers[i]+=(v-fingers[i])*blend})
      const wrist=approach(smooth(Math.max(0,1-t/12)))
      return {page:'lift',at:0,q:[...wrist,...fingers]}
    }
    const a=at<=24?8*smooth((at-18)/6):
      at<=39?8+(data.arc-8)*smooth((at-24)/15):
      at<=60?data.arc*(1-smooth((at-39)/21)):
      at<=69?data.release*smooth((at-60)/9):
      at<=97?data.release:data.release*(1-smooth((at-97)/9))
    const draw=at>=69&&at<=97?smooth(1-Math.abs(at-83)/14):0
    const wrist=draw?rise(draw):pose(a/data.arc)
    return {page:draw?'remove':'lift',at:draw?1+draw:a,q:[...wrist,...fingers]}
  }
  return function frame(at,{side=false,arms=false,close=false}={}){
    const state=atFrame(at),right=reach('r',state.q,centre)
    const {turn,shift,angle,distance}=placement(data,state.page,state.at)
    const parts=[
      {name:'Body',mesh:body,color:'#a05a38'},
      {name:'Tail',mesh:{points:tail.points.map(turn),faces:tail.faces},shift,color:'#e0a045'},
      fixed,{name:'Tail hand',mesh:forearm(right,220),color:'#dbab90'},bench
    ]
    const hands={'Shoulder hand':support,'Tail hand':right}
    if(arms)for(const h of Object.values(hands)){
      const shape={...h.arm.upper,name:h.side==='l'?'Left arm':'Right arm',i:27}
      parts.push(...handParts({shapes:[shape]},{color:'#597986'}))
    }
    const eye=arms?side?[-.82,.74,.91]:[.22,-.58,1.7]:
      side?[-.25,1,.43]:[.25,-1,.73]
    const focus={target:arms?[15,-155,113]:[0,0,49],span:arms?929:close?180:373,aspect:1.04}
    const text=phases.find(([end])=>at<=end)[1]
    return {at,parts,hands,eye,focus,angle,distance,text,
      alt:'The left hand holds the shoulders. The right thumb and index finger work the tail.'}
  }
}
