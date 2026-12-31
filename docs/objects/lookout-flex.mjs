// Flex shares Lookout's body mesh and Flick's 17 measured frame labels.
// Keep the body fixed. Open the brush before turning the stem into the slot.
import {flickReview} from './flick.mjs'
import crouch from './flick-flex.json' with {type:'json'}
import sculpture from './bramble.json' with {type:'json'}
import {action} from './use-sequence.mjs'

const degrees=Math.PI/180
const clamp=x=>Math.min(1,Math.max(0,x))

function guide(film,name){
  const step=(page,title,cues)=>({...action(page,title,{page,look:'side'},0,cues),scale:100})
  return {name,notice:'Unprinted PETG · Guide and support the brush by hand',steps:[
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

// The movie worker opens the family, then reads the selected stance
// from each action. Manual inspection selects the same mesh at startup.
export async function loadFlex(variant,read){
  const [tail,lookout]=await Promise.all([read('lookout-flex'),read('lookout')])
  return flexReview(tail,lookout,variant)
}

export function flexReview(tail,lookout,variant='lookout-flex'){
  if(!['lookout-flex','flick-flex','bramble'].includes(variant))throw Error('Unknown Flex body')
  const bramble=variant==='bramble',sitting=variant==='flick-flex'
  const alternatives=new Map()
  const [points,faces]=(bramble?sculpture:sitting?crouch:lookout).parts.body,[vertex,xyz]=tail.elbow
  const body=[points.slice(),faces]
  if(variant==='lookout-flex')body[0].splice(vertex*3,3,...xyz)
  const data={...tail,parts:{body,...tail.parts}}
  const base=flickReview(data)
  const [x,,z]=data.pivot
  function pose(state={}){
    if(state.stance&&state.stance!==variant){
      const key=state.stance
      if(!alternatives.has(key))alternatives.set(key,flexReview(tail,lookout,key))
      return alternatives.get(key).pose(state)
    }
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
    if(bramble&&look==='face'){
      scene.eye=[-.94,-1,.21]
      scene.focus={target:[-32,-5,25],span:60,aspect:1.04}
    }else if(bramble&&page==='off'){
      scene.focus={target:[-12,0,23],span:103,aspect:1.22}
    }
    if(root)scene.focus={target:[24+dx*.5,0,18+dz*.46],span:43+dz,aspect:1.04}
    return {...scene,angle,draw,dx,dz,t}
  }
  const tour=guide(base.guide.steps[0],bramble?'Bramble':sitting?'Flick Flex':'Lookout Flex')
  if(bramble)tour.notice='Study only · Do not print · Guide and support the brush by hand'
  for(const step of tour.steps)step.view={...step.view,stance:variant}
  return {...base,id:'lookout-flex',variant,pose,guide:tour}
}
