import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'
import {load as loadCove} from './dental-cove.mjs'
import {load as loadRail} from './dental-rail.mjs'

const $=id=>document.getElementById(id)
const descriptions={
  compare:['Cove and Rail','Cove is above Rail. Move the slider to compare the same stage at the same scale.'],
  cove:['Cove','Press near the centre, then lift at the ledge. The attached lid opens flat.'],
  rail:['Rail','Hold the end loop and slide the cover left. Lift it away after 30 mm.']
}
const stops=[['Packed',0],['Press',10],['Past catch',24],['Open',68],['Tube out',98],['Both out',132]]
const nav=document.querySelector('.guide nav')
const slider=$('move'),angles=[...document.querySelectorAll('[data-look]')]
let state,sources,link
const selected=()=>state.page==='rail'?sources.rail:sources.cove

function explain({page,at,gauge}){
  if(gauge){
    const box=gauge==='short'?'Measured tube box and spacer.':'Larger trial box with the spacer removed.'
    return box+' Both use a 255 mm brush gauge. The 30 mm handle hits the resting jaws on the way in. Check that they spread and recover after seating.'
  }
  const t=Math.min(at,264-at)
  if(at>132){
    if(t>98)return 'Guide the dry handle back between the jaws. Keep the bristles and button up.'
    if(t>68)return 'Return the capped tube. The open spacer takes up the spare length beside it.'
    if(t>10)return 'Guide the cover back by hand. Watch for the button to return. Check both long edges.'
    return 'Try each end gently without pressing. Stop if it lifts or slides free.'
  }
  if(t===0)return 'The air slots sit over the bristles. Choose Side or End to compare the seams and controls.'
  if(t<=24)return page==='compare'?'Both need two hands. The front button clears the lid in Cove and releases a sideways stop in Rail.':
    page==='cove'?'Support the base. One thumb presses the front pad and the other lifts the ledge on its right.':
    'Brace the end loop with one hand, press with the other and shift the cover left until the tracks separate.'
  if(t<68)return 'The opening motion assumes that the catch can flex. Steady the base and support the cover through the change of grip.'
  if(t===68)return 'The gold spacer is removable. Leave it out to check a longer tube. Two posts keep the brush shoulder away from the head end.'
  if(t<=98)return 'Hold the tube near the cap and lift. The space it leaves gives your thumb room beside the handle.'
  if(t<119)return 'Hold between the two seats. Lift straight up without touching the button. Jaw movement is illustrative.'
  return 'Set the brush down with bristles clear. Wash and dry the parts separately. Continue the slider to repack.'
}

function fragment(){
  const {page,at,look,plain,gauge}=state
  const p=new URLSearchParams()
  if(at)p.set('at',at)
  if(look!=='angle')p.set('look',look)
  if(plain)p.set('plain','1')
  if(gauge)p.set('gauge',gauge)
  return [page,p]
}

function paint(params,keep=false){
  const {page,at,plain,look}=state
  const scene=selected().pose(state)
  const [title,intro]=descriptions[page]
  document.body.dataset.case=page
  $('sceneName').textContent=title
  $('intro').textContent=intro
  $('size').textContent={compare:'Cove 125.8 mm wide · Rail 114.8 mm',
    cove:'Packed 264 × 125.8 × 50 mm',rail:'Packed 264 × 114.8 × 52 mm'}[page]
  $('position').value=page==='compare'?(stops.find(pair=>pair[1]===at)?.[0]||
    (at<68?'Opening':at<=132?'Unpacking':'Returning')):scene.value
  $('move').value=at
  $('kit').value=state.gauge||''
  if(state.gauge)$('position').value='Rigid size check'
  slider.setAttribute('aria-valuetext',$('position').value)
  $('cue').textContent=explain(state)
  $('colour').checked=plain
  for(const a of nav.children){
    const target=a.hash.slice(1).split('&')[0]
    const q=fragment()[1]
    if(['catch','seat'].includes(look))q.delete('look')
    a.hash=target+(q.size?'&'+q:'')
    if(target===page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  for(const a of document.querySelectorAll('#useTools [data-case]'))
    a.hidden=a.dataset.case!==(page==='rail'?'rail':'cove')
  for(const button of $('stops').children)
    button.setAttribute('aria-pressed',String(+button.value===at))
  for(const button of angles)
    button.setAttribute('aria-pressed',String(button.dataset.look===look))
  link.show({...scene,alt:title+' · '+scene.value},params,keep&&link.hasCamera())
}
function adjust(change){
  state={...state,...('at' in change?{gauge:''}:{}),...change}
  paint(undefined,!('look' in change))
  link.replace()
}
function route(){
  const [key,...fields]=location.hash.slice(1).split('&')
  if(key&&!Object.hasOwn(descriptions,key)&&state)return
  const page=Object.hasOwn(descriptions,key)?key:'compare'
  const q=new URLSearchParams(fields.join('&'))
  const n=Number(q.get('at')),angle=q.get('look')
  const at=Number.isFinite(n)?Math.min(264,Math.max(0,Math.round(n))):0
  const look=angles.some(b=>b.dataset.look===angle)||['catch','seat'].includes(angle)?angle:'angle'
  const gauge=at===68&&['short','large'].includes(q.get('gauge'))?q.get('gauge'):''
  state={page,at,look,gauge,plain:q.get('plain')==='1'}
  paint(q)
}
async function start(){
  const [cove,rail]=await Promise.all([loadCove(),loadRail()])
  sources={cove,rail}
  link=linkView({name:'Dental travel cases',fragment,usage:selected,usePlayer,
    caption:()=>descriptions[state.page][0]+' · '+$('position').value,
    reset:()=>adjust({look:'angle'})})
  for(const [text,n] of stops){
    const b=document.createElement('button')
    b.value=n
    b.textContent=text
    b.onclick=()=>adjust({at:n,...(['catch','seat'].includes(state.look)?{look:'angle'}:{})})
    $('stops').append(b)
  }
  slider.oninput=()=>adjust({at:+slider.value})
  $('kit').onchange=e=>adjust({at:68,look:'top',gauge:e.target.value})
  $('colour').onchange=e=>adjust({plain:e.target.checked})
  for(const b of angles)b.onclick=()=>adjust({look:b.dataset.look})
  $('share').hidden=$('controls').hidden=nav.hidden=false
  route()
  addEventListener('hashchange',route)
  for(const a of document.querySelectorAll('a[href^="#"]')){
    if(Object.hasOwn(descriptions,a.hash.slice(1).split('&')[0])&&!a.closest('nav'))
      a.addEventListener('click',()=>document.querySelector('.product').scrollIntoView())
  }
}
start().catch(e=>{
  console.error(e)
  $('poster').hidden=false
  $('hint').textContent='3D unavailable. See the two packed layouts and design record below.'
})
