import {arc} from './pixel-arc.mjs'
import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'

const $=id=>document.getElementById(id)
const modes={
  lift:['Lift',130,0,[['Flat',0],['Catch',16],['Through',105],['Past upright',130]]],
  turn:['Turn phone',360,0,[['Portrait',0],['Landscape',90],['Reverse',180],['Full turn',360]]],
  close:['Fold',130,105,[['Through',105],['Lower',30],['Park',0]]],
  mount:['56 mm disc',15,0,[['Aligned',0],['5°',5],['6°',6],['15°',15]]]
}
const canvas=document.querySelector('canvas'),slider=$('move')
let source,link,state
function cue({page,at}){
  if(page==='mount'){
    if(at>=6)return 'The red disc cuts into the grip here. Real parts would touch. Realign before checking the fit.'
    return at===5?'Only about 0.05 mm remains at 5°. Wear, print error or a small shift can use that up.':
      'Match the short lines above the swivel. The purple disc gauges space only. Magnetic hold and charging are untested.'
  }
  if(page==='turn')return 'Support the dummy with your other hand. Loosen the edge grip. Leave one finger through the raised bow and turn the case around it. A tight hold can block the turn.'
  if(page==='close')return at>30?'Support the dummy. Slide your finger out before guiding the bow down. Keep skin clear of the two arches.':
    'Point the bow towards USB. The two short marks should line up above the swivel. The scoop stays open below the bow.'
  return at<=16?'Point the bow towards USB. Steady the dummy and slide your middle finger low along the scoop. A high fingertip can ride over. Lift before turning.':
    at<=105?'Curl through the ring. Take the edges before lifting. The two little ends turn under the arches.':
    'The ring can swing past upright. Stop at resistance. It is a free hinge, with no stand setting.'
}

function fragment(){
  const {page,at,detail,plain}=state
  const p=new URLSearchParams()
  if(at!==modes[page][2])p.set('at',at)
  if(detail)p.set('detail','1')
  if(plain)p.set('plain','1')
  return [page,p]
}

function cuts(scene){
  for(const key of ['hinge','flange']){
    $(key).replaceChildren(...source.section(scene,key).map(({d,fill,key})=>{
      const path=document.createElementNS('http://www.w3.org/2000/svg','path')
      path.setAttribute('d',d)
      path.setAttribute('fill',fill)
      path.dataset.part=key
      return path
    }))
  }
}

function paint(params,keep=false){
  const scene=source.pose(state)
  const {at,page,plain,detail}=state
  $('position').value=scene.value
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('cue').textContent=cue(state)
  $('cue').classList.toggle('blocked',page==='mount'&&at>=6)
  $('detail').setAttribute('aria-pressed',String(detail))
  $('detail').textContent=detail?'Whole case':'Closer'
  $('colour').checked=plain
  $('sections').hidden=page==='mount'
  $('limit').hidden=page!=='mount'
  if(page!=='mount')cuts(scene)
  for(const button of $('ticks').children)
    button.setAttribute('aria-pressed',String(Number(button.value)===at))
  $('hint').textContent='Drag to turn · Pinch to zoom'
  link.show(scene,params,keep&&link.hasCamera())
}
function adjust(change){
  state={...state,...change}
  paint(undefined,!('detail' in change))
  link.replace()
}
function route(){
  const [name,...fields]=location.hash.slice(1).split('&')
  if(name&&!Object.hasOwn(modes,name)&&state)return
  const page=Object.hasOwn(modes,name)?name:'lift'
  const params=new URLSearchParams(fields.join('&'))
  const [label,max,start,ticks]=modes[page]
  const input=params.has('at')?Number(params.get('at')):start
  const at=Number.isFinite(input)?Math.min(max,Math.max(0,Math.round(input))):start
  state={page,at,plain:params.get('plain')==='1',detail:params.get('detail')==='1'}
  for(const a of document.querySelectorAll('.guide nav a')){
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  $('action').textContent=label
  slider.max=max
  $('ticks').replaceChildren(...ticks.map(([label,n])=>{
    const button=document.createElement('button')
    button.value=n
    button.textContent=label
    button.onclick=()=>adjust({at:n})
    return button
  }))
  paint(params)
}
async function start(){
  const response=await fetch(new URL('./pixel-arc.json',import.meta.url))
  if(!response.ok)throw Error('Missing Arc model')
  source=arc(await response.json())
  link=linkView({name:'Pixel Arc',fragment,caption:()=>modes[state.page][0]+' · '+$('position').value,
    usePlayer,usage:()=>source,reset(){paint();link.replace()}})
  slider.oninput=()=>adjust({at:+slider.value})
  $('colour').onchange=e=>adjust({plain:e.target.checked})
  $('detail').onclick=()=>adjust({detail:!state.detail})
  $('share').hidden=$('controls').hidden=document.querySelector('.guide nav').hidden=false
  route()
  addEventListener('hashchange',route)
  for(const a of document.querySelectorAll('#examples a[href^="#"]'))
    a.addEventListener('click',()=>document.querySelector('.product').scrollIntoView())
}
start().catch(e=>{
  console.error(e)
  $('controls').hidden=canvas.hidden=$('share').hidden=true
  $('poster').hidden=false
  $('hint').textContent='3D unavailable. See the inspection views and print record below.'
})
