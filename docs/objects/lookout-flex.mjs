// Flex shares Lookout's body mesh and Flick's 17 measured frame labels.
// Keep the body fixed. Open the brush before turning the stem into the slot.
import {flickReview} from './flick.mjs'
import {action} from './use-sequence.mjs'

const degrees=Math.PI/180
const clamp=x=>Math.min(1,Math.max(0,x))

function guide(film){
  const step=(page,title,cues)=>({...action(page,title,{page,look:'side'},0,cues),scale:100})
  return {name:'Lookout Flex',notice:'Unprinted PETG · Guide and support the brush by hand',steps:[
    film,
    step('remove','Open, rock and lift',[
      [1,2.4,'Brace the shoulders. Open all three bends to the print pose so the tip clears the ears.'],
      [2,2.7,'Hold below the first ring. Rock the stem 21° towards the ears to line up the slot.'],
      [2.28,1.8,'Keep that angle. Follow the flats up and back, 21° from vertical.'],
      [3,2.2,'Hold the brush clear. To put it away, lay it flat. Hands and set-down are omitted.']
    ]),
    step('refit','Slide in and seat',[
      [.72,2.2,'Hold the open brush by the stem. Face left. Aim the slot down towards the nose.'],
      [1,1.8,'Slide down and forwards until both flat-sided pivots reach the eye. Stop if they catch.'],
      [2,2.7,'Rock the stem away from the ears. Stop at contact and keep fingers clear of the seam.'],
      [3,2.4,'Guide the three bends back over the shoulders. Carry by the body.',{look:'portrait'}]
    ])
  ]}
}

export function flexReview(tail,lookout){
  const [points,faces]=lookout.parts.body,[vertex,xyz]=tail.elbow
  const body=[points.slice(),faces]
  body[0].splice(vertex*3,3,...xyz)
  return mounted(tail,body)
}

function mounted(tail,body){
  const data={...tail,parts:{body,...tail.parts}}
  const base=flickReview(data)
  const [x,,z]=data.pivot
  function pose(state={}){
    const {page='flick',at=0,look,plain}=state
    const moving=page==='remove'||page==='refit'
    const t=moving?Math.min(3,Math.max(0,page==='remove'?+at:3-at)):0
    const bends=data.print.map(a=>a*clamp(t))
    const scene=base.pose(moving?{page:'bend',bends,plain,look}:state)
    const angle=clamp(t-1)*data.unlock,draw=clamp(t-2)*data.draw
    const dx=draw*Math.cos(data.incline*degrees),dz=draw*Math.sin(data.incline*degrees)
    const c=Math.cos(angle*degrees),s=Math.sin(angle*degrees)
    const root=look==='root',side=look==='side'
    if(angle||draw){
      for(const part of scene.parts.slice(1)){
        const {points,faces}=part.mesh
        part.mesh={faces,points:points.map(([u,y,v])=>[
          x+(u-x)*c-(v-z)*s+dx,y,z+(u-x)*s+(v-z)*c+dz])}
      }
    }
    if(moving){
      scene.eye=root?[.77,-1,.27]:side||look==='back'?scene.eye:[.45,-1,.22]
      scene.focus={target:[6,0,45+12*clamp(t-2)],span:136+12*clamp(t-2),aspect:1.04}
      scene.value=draw?+draw.toFixed(2)+' mm out':angle?+angle.toFixed(2)+'° towards ears':
        t===1?'Open':t?'Opening the brush':'Seated'
      if(page==='refit'&&t>0&&t<1)scene.value='Folding back'
    }else if(page!=='off'){
      scene.focus=side?{target:[6,0,54],span:133,aspect:1.015}:
        {target:[5,0,scene.focus.target[2]],span:Math.max(124,scene.focus.span),aspect:1.04}
    }
    if(root)scene.focus={target:[24+dx*.5,0,18+dz*.46],span:43+dz,aspect:1.04}
    return {...scene,angle,draw,dx,dz,t}
  }
  return {...base,id:'lookout-flex',pose,guide:guide(base.guide.steps[0])}
}

// Bramble supplies its complete sculpt. Lookout’s elbow correction
// belongs only to the older display mesh in flexReview.
export function brambleReview(tail,sculpt){
  const base=mounted(tail,sculpt.parts.body)
  const guide={...base.guide,name:'Bramble',notice:'Study only · Reference socket · Do not print'}
  function pose(state={}){
    const scene=base.pose(state)
    if(state.look==='face'){
      scene.eye=[-.94,-1,.21]
      scene.focus={target:[-32,-5,25],span:60,aspect:1.04}
    }else if(state.page==='off'&&state.look!=='root'){
      scene.focus={target:[-12,0,23],span:103,aspect:1.22}
    }
    return scene
  }
  return {...base,id:'bramble',guide,pose}
}
