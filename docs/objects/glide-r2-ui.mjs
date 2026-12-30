import {fit,glideReview,sections} from './glide-r2.mjs'
import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'

const $=id=>document.getElementById(id)
const modes={
  lift:['Lift',0,110,1,0,[['Flat',0],['Ramps',17],['Open',95]]],
  turn:['Turn',0,360,1,0,[['USB',0],['Photo',32],['Reverse',180]]],
  close:['Close',0,110,1,95,[['Raised',95],['Ramps',17],['Flat',0]]],
  walk:['Push along pin',-5,5,.05,5,[['Left',-5],['Centred',0],['Right',5]]],
  fit:['Fitting',0,5,1,2,fit.map(([name],i)=>[name,i])],
  mount:['Turn under disc',0,360,1,95,[['USB',0],['95°',95],['Reverse',180]]]
}

function cue({page,at}){
  if(page==='walk')return 'Off the case. R1 above can lose a bearing. R2 below limits sideways travel to ±0.25 mm with the key fixed. This is a geometric stop test.'
  if(page==='fit')return fit[at][1]+' Separate snapshots. Play the trial for the insertion path.'
  if(page==='mount')return 'The 56 mm disc rests on the closed grip and the fixed pad. Flatness and magnetic hold need a print. Remove the case for wireless charging.'
  if(page==='turn')return 'Hold the dummy by its edges. The carrier, pin and keeper turn together. This loose joint has no stand setting.'
  if(page==='close')return at>17?'Keep fingers out of the hinge. Lower the rim gently.':
    'Guide both heels down together towards USB. Stop if the hoop sits proud or the pin sticks.'
  return at<=17?'Slide low from the USB end. Both heels climb the ramps together while the steel pin slides.':
    'Hook under the rim. Take the edges before pulling. The pin can also slide back after the hoop clears the ramps.'
}

const canvas=document.querySelector('canvas'), slider=$('move')
let source,link,state
function fragment(){
  const {page,at,detail,plain}=state
  const p=new URLSearchParams()
  if(at!==modes[page][4])p.set('at',at)
  if(detail)p.set('detail','1')
  if(plain)p.set('plain','1')
  return [page,p]
}
function caption(){return modes[state.page][0]+' · '+$('position').value}
function drawSection(id,title,viewBox,rows){
  $(id+'Caption').textContent=title
  const svg=$(id==='post'?'posts':id)
  svg.setAttribute('aria-label',title)
  svg.setAttribute('viewBox',viewBox)
  svg.replaceChildren(...rows.map(([color,d])=>{
    const path=document.createElementNS('http://www.w3.org/2000/svg','path')
    path.setAttribute('fill',color)
    path.setAttribute('d',d)
    return path
  }))
}
function cuts(scene,{page,at}){
  // Cut each swivel in its own coordinates before applying the separation
  // used in the comparison. Both cuts have the same scale and X origin.
  if(page==='walk'){
    const through=sign=>sections({...scene,parts:scene.parts.filter(p=>sign*p.shift[1]>0)}).axis
    const lost=Math.abs(at)>=21-17.26
    const status=lost?(at>0?'Left cheek empty':'Right cheek empty'):'Both cheeks engaged'
    const shift=Math.max(-.25,Math.min(.25,at))
    const box='-28 -7 56 8'
    drawSection('axis','R1 filament · '+status,box,through(1))
    drawSection('post','R2 steel · '+shift.toFixed(2)+' mm · Both cheeks engaged',box,through(-1))
  }else{
    const {axis,posts}=sections(scene)
    const title=page==='fit'&&at===3?'Straight posts before staking':'Both keeper heads'
    drawSection('axis','Along the steel axle · Blind end at left','-23 -9 46 10',axis)
    drawSection('post','Through the right cheek · '+title,'-14 -7 27 8',posts)
  }
}
function paint(params,keep=false){
  const scene=source.pose(state)
  const {at,page,plain,detail}=state
  $('position').value=scene.value
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('cue').textContent=cue(state)
  $('detail').setAttribute('aria-pressed',String(detail))
  $('detail').textContent=detail?'Whole case':'Closer'
  $('colour').checked=plain
  $('detail').hidden=page==='walk'||page==='fit'
  $('sections').hidden=page==='fit'&&at<3
  if(!$('sections').hidden)cuts(scene,state)
  for(const button of $('ticks').children)
    button.setAttribute('aria-pressed',String(Number(button.value)===at))
  $('hint').textContent=page==='walk'?'Top · Rejected R1    /    Bottom · R2':
    page==='fit'?'R2 · Snapshot '+(at+1)+' of '+fit.length:'Drag to turn · Pinch to zoom'
  link.show(scene,params,keep&&link.hasCamera())
}
function adjust(change){
  state={...state,...change}
  paint(undefined,!('detail' in change)&&state.page!=='fit')
  link.replace()
}
function route(){
  const [name,...fields]=location.hash.slice(1).split('&')
  if(name&&!Object.hasOwn(modes,name)&&state)return
  const page=Object.hasOwn(modes,name)?name:'lift'
  const params=new URLSearchParams(fields.join('&'))
  const [label,min,max,step,start,ticks]=modes[page]
  const input=params.has('at')?Number(params.get('at')):start
  const at=Number.isFinite(input)?+Math.min(max,Math.max(min,Math.round(input/step)*step)).toFixed(2):start
  state={page,at,plain:params.get('plain')==='1',detail:params.get('detail')==='1'}
  for(const a of document.querySelectorAll('.guide nav a')){
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  $('action').textContent=label
  Object.assign(slider,{min,max,step})
  $('ticks').replaceChildren(...ticks.map(([name,n])=>{
    const button=document.createElement('button')
    button.value=n
    button.textContent=name
    button.onclick=()=>adjust({at:n})
    return button
  }))
  paint(params)
}
async function load(id){
  const r=await fetch(new URL('./'+id+'.json',import.meta.url))
  if(!r.ok)throw Error('Missing product data '+id)
  return r.json()
}
async function start(){
  source=glideReview(...await Promise.all(['glide-r2','pixel-three','pixel-pocket'].map(load)))
  link=linkView({name:'Glide R2',fragment,caption,usePlayer,usage:()=>source,
    reset(){paint();link.replace()}})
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
