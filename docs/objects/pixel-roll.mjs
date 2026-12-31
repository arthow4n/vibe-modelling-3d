// Share the full accessory solids, contact map and Arc comparison.
// Roll swings the opposite way. A closed crossbar opens it under a pad.
import {bridge} from './pixel-bridge.mjs'
import {transverse} from './sections.mjs'
import {action} from './use-sequence.mjs'
import {stock} from './solids.mjs'

export const grip=120.282
export const guide={
  name:'Roll · Pixel 11 Pro XL',notice:'Simulation only · Unprinted · Do not lift a real phone',
  steps:[
    {...action('lift','Press the crossbar',{page:'lift',detail:1},0,[
      [25,5,'Camera down in the pocket. Reach low from USB. Feel between the two arches with the middle pad. Press towards the glass.'],
      [90,5,'The bar rolls under the pad. Keep the dummy supported while the bow comes over the same finger. Hands are omitted.'],
      [grip,5,'Close the index and ring fingers on the sides of the bow. Brace the USB corner with the little finger.',{detail:0}]
    ]),scale:1000},
    action('carry','Test the hold',{page:'carry'},0,[
      [180,5,'Camera end down. The grey block represents the backing. The simulated grip takes the weight before leaving it.'],
      [0,4,'Return the dummy to support before easing the side grip. A missed corner can lose the hold.']
    ]),
    {...action('loosen','Ease the grip',{page:'lift',detail:1},grip,[
      [90,4,'Support the weight again. Open the three side contacts and ease the bow to upright.']
    ]),scale:1000},
    action('turn','Turn the case',{page:'turn'},0,[
      [90,4,'With support, slide the finger clear of the back and turn the case. A tight grip obstructs this move.'],
      [0,4,'Return to portrait. Feel for the two arches on the USB side.']
    ]),
    action('close','Fold to the stops',{page:'close'},90,[
      [30,4,'With the dummy supported, ease the pressure and guide the bow back towards the camera.'],
      [0,4,'Rest both arms on the stops. Stop for a proud pivot, a lifted plate or binding.',{detail:1}]
    ]),
    action('seat','Lower a power bank',{page:'seat'},0,[
      [24,5,'Lower the entire 65 × 100 mm face. Only the fixed green rails should touch.'],
      [24,4,'Check opposite corners. Reject any rocking. Lift the gauge off before using the ring.',{detail:1}]
    ])
  ]
}

export function roll(data,failed){
  const base=bridge(data,failed)
  const raised=a=>base.raised(-a)
  const leg=stock()
  leg.block(-80,80,-82,131,-45,-10)
  const block=leg.finish()
  function pose(state){
    const {page='bank',at=0}=state
    const carry=page==='carry'
    const frame=base.pose(carry?{page:'lift',at:0,plain:state.plain}:state)
    frame.alt=frame.alt.replace('Bridge','Roll')
    if(frame.support)return frame
    const fold=page==='turn'?90:carry?grip:at
    frame.parts.find(p=>p.key==='ring').mesh=raised(fold)
    if(carry){
      for(const p of frame.parts)
        p.mesh={...p.mesh,points:p.mesh.points.map(([x,y,z])=>[-x,at-y,z])}
      frame.parts.push({key:'leg',name:'Pocket backing',kind:'reference',mesh:block,color:'#abbaba'})
      frame.focus={target:[0,90,0],span:390,aspect:1}
      frame.eye=[.47,.035,1.4]
      frame.value=at+' mm withdrawal'
      frame.alt='Roll · '+frame.value
    }
    return {...frame,fold}
  }
  function section(scene,which){
    if(which!=='bar')return base.section(scene,which)
    const origin=data.pivot[1]
    return scene.parts.map(({mesh,color,key})=>{
      const d=transverse(mesh,.2137).map(loop=>
        'M'+loop.map(([y,z])=>+(y-origin).toFixed(3)+' '+(-z.toFixed(3))).join('L')+'Z').join(' ')
      return {key,d,fill:color}
    })
  }
  return {id:'pixel-roll',base:base.base,pose,section,guide,raised}
}
