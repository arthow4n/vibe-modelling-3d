import {loadRetained,progress} from './glide-r3.mjs'
import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'

const $=id=>document.getElementById(id)
const modes={
  remove:['Take apart',500,0,[['Fitted',0],['Screws out',200],['Rim off',300],['Empty',400],['Turn over',500]]],
  refit:['Refit',500,0,[['Inside up',100],['Dummy in',200],['Rim on',300],['Fitted',500]]],
  lift:['Lift',110,0,[['Flat',0],['Ramps',17],['Open',95]]],
  turn:['Turn',360,0,[['USB',0],['Photo',32],['Reverse',180]]],
  close:['Close',110,95,[['Raised',95],['Ramps',17],['Flat',0]]],
  mount:['Seating gauge',360,95,[['USB',0],['95°',95],['Reverse',180]]]
}

function cue({page,at}){
  if(page==='remove'){
    if(at<200)return 'Support the folded case screen up. Undo only the four long screws with a hand PH1. Leave the six short rear screws in place.'
    if(at<300)return 'Lift the rim straight up, then set it aside. Support the dummy before lifting it.'
    if(at<400)return 'Lift the dummy clear of the keys and camera surround. The green shield should stay inside the tray.'
    return 'Turn the empty back over low above padding. The hinge, separate rest and four corner nuts should all stay put.'
  }
  if(page==='refit'){
    if(at<100)return 'Inspect the empty back. Stop for a raised screw tip, loose hardware, split plastic or a sticking swivel.'
    if(at<200)return 'Lower a smooth dummy straight in. Check that the camera island and buttons clear.'
    if(at<300)return 'Match the USB openings. Rest the rim on the tray without bending it.'
    return 'Centre the nuts. Start each 10 mm screw by hand, alternating corners. Snug evenly and check the lip sits flat.'
  }
  if(page==='mount')return 'The 56 mm disc rests on the closed grip and the fixed pad. Hold and charging are untested. Remove the case before wireless charging.'
  if(page==='turn')return 'Hold the edges. Only the grip turns. Watch the six rear screw heads. Stop if a witness mark moves or a seam opens. There is no stand setting.'
  if(page==='close')return at>17?'Keep fingers out of the hinge. Lower the rim gently.':
    'Guide both heels down together towards USB. Stop for a proud edge or any keeper movement.'
  return at<=17?'Brace the dummy. Slide low from USB with your middle finger. Both heels climb the ramps together while the steel pin slides.':
    'Hook under the rim. Take the edges before pulling. The pin can also slide back after the hoop clears the ramps.'
}

const canvas=document.querySelector('canvas'),slider=$('move')
let source,link,state
function fragment(){
  const {page,at,detail,plain}=state
  const p=new URLSearchParams()
  if(at!==modes[page][2])p.set('at',at)
  if(detail)p.set('detail','1')
  if(plain)p.set('plain','1')
  return [page,p]
}
function cuts(t){
  for(const id of ['corner','post']){
    const rows=source.section(t,id==='corner')
    $(id).replaceChildren(...rows.map(({fill,d,key})=>{
      const path=document.createElementNS('http://www.w3.org/2000/svg','path')
      path.setAttribute('fill',fill)
      path.setAttribute('d',d)
      path.dataset.key=key
      return path
    }))
  }
  $('cornerTitle').textContent=t<26?'Long screw · Rim on':t<245?'Long screw · Released':'Tab blocks the nut'
}
function paint(params,keep=false){
  const scene=source.pose(state)
  const {at,page,plain,detail}=state
  const service=page==='remove'||page==='refit'
  $('position').value=scene.value
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('cue').textContent=cue(state)
  $('detail').setAttribute('aria-pressed',String(detail))
  $('detail').textContent=detail?'Whole case':service?'Corner close-up':'Closer'
  $('colour').checked=plain
  $('sections').hidden=!service
  if(service)cuts(progress(state))
  for(const button of $('ticks').children)
    button.setAttribute('aria-pressed',String(Number(button.value)===at))
  $('hint').textContent=service&&detail?'Camera corner · Drag to turn':'Drag to turn · Pinch to zoom'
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
  const page=Object.hasOwn(modes,name)?name:'remove'
  const params=new URLSearchParams(fields.join('&'))
  const [label,max,start,ticks]=modes[page]
  const input=params.has('at')?Number(params.get('at')):name===page?start:500
  const at=Number.isFinite(input)?Math.min(max,Math.max(0,Math.round(input))):start
  state={page,at,plain:params.get('plain')==='1',detail:params.get('detail')==='1'}
  for(const a of document.querySelectorAll('.guide nav a')){
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  $('action').textContent=label
  slider.max=max
  $('ticks').replaceChildren(...ticks.map(([name,n])=>{
    const button=document.createElement('button')
    button.value=n
    button.textContent=name
    button.onclick=()=>adjust({at:n})
    return button
  }))
  paint(params)
}
async function start(){
  source=await loadRetained(async id=>{
    const r=await fetch(new URL('./'+id+'.json',import.meta.url))
    if(!r.ok)throw Error('Missing product data '+id)
    return r.json()
  })
  link=linkView({name:'Glide R3',fragment,caption:()=>modes[state.page][0]+' · '+$('position').value,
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
  $('hint').textContent='3D unavailable. See the inspection views and bench guide below.'
})
