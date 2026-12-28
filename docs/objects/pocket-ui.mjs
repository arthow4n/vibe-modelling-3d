import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {scenes} from './pocket.mjs'
import {last} from './pocket-use.mjs'
import {fingertip,section} from './pocket-sections.mjs'
const $=id=>document.getElementById(id)
const fold={range:['Fold',0,105,.5],at:0,buttons:[['Flat',0],['Part open',25],['Upright',90]]}
const reach={at:6,range:['Reach',0,last,1],buttons:[['Approach',0],['Find',6],['Lift',12],['Hook',last]]}
const pages={
  case:{...fold,turn:true,follow:['face','Set a charger down']},
  pickup:{...reach,variants:['Flat','Diagonal','Part open','At an angle'],follow:['pad','See inside']},
  pad:{...reach,variants:['Flat','Part open'],follow:['pickup','See the whole hand']},
  hold:{at:0,variants:['Right hand','Left hand'],range:['Adjust grip',0,10,1],
    buttons:[['Reading',0],['Photo',10]],follow:['case','Turn the ring']},
  inside:{at:0,buttons:[['Carrier',0],['Ring',1],['Pin',2],['Seated',3],['Shield',4],['Trial',5]],follow:['joint','Cut through the hinge']},
  joint:{...fold,follow:['inside&at=2','Thread the pin']},
  face:{at:0,turn:true,variants:['56 mm disc','65 × 100 mm','40 mm disc'],
    buttons:[['At contact',0],['Lift away',16]],follow:['case&side=1','Edge profile']}
}
const steps=[
  'Start with the flat outside face up. The wide flange goes inside the case. The two small ledges support the curve when folded.',
  'Lower the loop into the carrier with its broad flat face up. Line up the three holes along the straight side.',
  'Slide a straight 60 mm length of 1.75 mm PETG filament through from the side. Use smooth, square ends.',
  'Centre the pin with both ends recessed. The loop should fold freely. Keep the pin in place as you pick up the carrier.',
  'From inside the trial frame, lower the carrier through the opening. Lay the thin round TPU shield over the flange.',
  'Press a rigid board firmly against the shield in place of the phone. Keep it there when turning the frame over to try the grip.'
]
function describe({key,variant,at,side},shot){
  switch(key){
  case 'case':return ['Fold and turn separately',
    'The cream loop folds level with the green carrier. The hinge pin passes through the swivel centre, 62.4 mm from the USB end. Watch its midpoint as you turn it.',
    'Folded, the grip adds 1.16 mm above the case back. The whole phone measures 14.56 mm here and 14.9 mm at the camera guard in CAD.']
  case 'pickup':return [variant<2?'From flat in the pocket':'Under a moving ring',
    variant<2?'The middle finger comes from the USB end, passes over the hinge and curls into the opening. The camera end is deeper in the pocket.':
      'This time the curve meets the finger first. The ring starts at 20°. The hand slides under it as it lifts.',
    'The hand and ring follow prescribed poses. Fabric pressure and skin contact will decide whether the first curl works.']
  case 'pad':return ['Where the finger can reach',
    'The darker outline is the posed hand. The lighter one is a second estimate of the fingertip on the same bones. These poses show how closely the fingertip can approach the band.',
    'The curved band is 2.2 mm thick with 2 mm open underneath. The movement is posed. The real question is whether a single curl starts the lift under fabric pressure.']
  case 'hold':return [side?'Reach across the screen':'From reading to a photo',
    side?'The thumb reaches the lower part of the screen in this example. It lifts as the phone turns.':
      'The carrier turns 40° around one spot. The middle finger stays through the ring. Try the same movement with the other hand.',
    'Both poses clear the estimated main and ultrawide views. Check the real viewfinder at 0.5×. Finger size and grip pressure can change both balance and reach.']
  case 'inside':return [['Outside up','Seat the loop','Thread the pin','Fold flat','Cover the joint','Try the backed joint'][at],steps[at],
    'The ring, carrier and blue pin are PETG. The case and shield are TPU 95A. The ledge can stretch under a sideways pull. Test over padding.']
  case 'joint':return ['Inside the hinge',
    'The pin spans the ring and both sides of the green carrier. The surrounding case limits how far the pin can slide. Below, watch the ring lift off one of its two shelves.',
    'The broad flange pulls against a continuous TPU ledge. A thin shield separates the rotating parts from the phone.']
  case 'face':return ['A level contact surface',
    (variant===2?'This smaller face relies on the ring being down. ':'The flat face can rest across the carrier and closed loop. ')+
    'Turn the folded ring underneath. The contact plane is '+(3.4+shot.standoff).toFixed(2)+' mm from the phone’s rear glass.',
    'The coil location is estimated. A flat face can land here in CAD. Magnetic attachment and charging need real tests.']
  }
}
function drawCut(id,label,caption,box,lines){
  const svg=$(id)
  $(label).textContent=caption
  svg.setAttribute('aria-label',caption)
  svg.setAttribute('viewBox',box)
  svg.replaceChildren(...lines.map(({d,color})=>{
    const p=document.createElementNS(svg.namespaceURI,'path')
    p.setAttribute('fill',color)
    p.setAttribute('d',d)
    return p
  }))
}
function choices(id,items,choose){
  $(id).replaceChildren(...(items||[]).map(([label,id])=>{
    const b=document.createElement('button')
    b.textContent=label
    b.value=id
    b.onclick=()=>choose(id)
    return b
  }))
}
function active(id,at){
  for(const b of $(id).children)b.setAttribute('aria-pressed',String(+b.value===at))
}
function numeric(params,name,lo,hi,initial,step=1){
  const raw=params.get(name),v=Number(raw)
  if(!raw||!Number.isFinite(v)||v<lo||v>hi)return initial
  return +(lo+Math.round((v-lo)/step)*step).toFixed(2)
}
function start(data){
  const scene=scenes(data)
  let state,title
  const link=linkView({name:'Pixel 11 Pro XL',caption:()=>title,reset:()=>{draw();link.replace()},
    fragment:()=>{
      const {key,at,variant,angle,plain,side}=state
      const p=new URLSearchParams()
      if(variant)p.set('variant',variant)
      if(at!==pages[key].at)p.set('at',at)
      if(angle!==0)p.set('angle',angle)
      if(plain)p.set('plain',1)
      if(side)p.set('side',1)
      return [key,p]
    }})
  function draw(params,keep=false){
    const {key,at,variant,side,angle,plain}=state
    const page=pages[key],cut=key==='joint'||key==='pad'
    const shot=cut?null:scene(state)
    const [heading,text,note]=describe(state,shot)
    $('heading').textContent=heading
    $('description').textContent=text
    $('note').textContent=note
    $('cuts').hidden=!cut
    $('second').hidden=key!=='joint'
    $('motion').hidden=!page.range
    $('rotate').hidden=!page.turn
    $('edge').hidden=$('plain').hidden=cut
    $('plain').textContent=plain?'Part colours':'One colour'
    $('edge').textContent=key==='hold'?(side?'Show grip':'See screen'):
      key==='inside'?(side?'Face on':'Oblique'):(side?'See the back':'Edge view')
    $('angle').value=angle
    $('azimuth').textContent=angle+'°'
    const [url,label]=page.follow
    let suffix=''
    if(key==='hold')suffix='&at=95&angle='+(variant?260+4*at:100-4*at)
    if(key==='pickup'||key==='pad'){
      const v=key==='pickup'?Math.floor(variant/2):2*variant
      suffix='&at='+at+(v?'&variant='+v:'')
    }
    $('follow').href='#'+url+suffix
    $('follow').textContent=label
    active('actions',at)
    active('variants',variant)
    let read=at+'°'
    if(key==='hold')read=4*at+'°'
    if(key==='pickup')read=(at+1)+' / '+(last+1)+' · '+shot.fold+'°'
    if(key==='pad'){
      const pose=scene({key:'pickup',at,variant:variant*2})
      read=(at+1)+' / '+(last+1)+' · '+pose.fold+'°'
      drawCut('upper','topLabel','USB end  →  Camera    ·    through the middle finger',
        '-49 -33 98 44',fingertip(pose))
      $('hint').textContent='Pale area · 14 mm round pad estimate'
    }else if(key==='joint'){
      const v=scene({key:'case',at,angle:0})
      drawCut('upper','topLabel','Along the pin and its two bearings','-42 -3.2 84 17',section(v,0,true))
      const box=at>15?'-42 -30 84 40':'-42 -11 84 22'
      drawCut('lower','bottomLabel','Through the leg and its shelf',box,section(v,14.04))
      $('hint').textContent='Blue pin · Green carrier · Cream ring'
    }else $('hint').textContent='Drag to turn · Tap a surface to mark it'
    if(page.range){
      const [name,min,max,step]=page.range
      $('label').textContent=name
      Object.assign($('travel'),{min,max,step,value:at})
      $('travel').setAttribute('aria-valuetext',read)
      $('readout').textContent=read
    }
    const labelParts=[heading,page.variants?.[variant],page.range?read:null,page.turn?angle+'° turn':null]
    title=labelParts.filter(Boolean).join(' · ')
    link.show(shot?{...shot,alt:title}:null,params,keep)
  }
  function change(values,keep=true){
    Object.assign(state,values)
    draw(null,keep&&link.hasCamera())
    link.replace()
  }
  function route(initial=false){
    let [key,...rest]=location.hash.slice(1).split('&')
    if(key==='entry')key='pad' // Previous first-contact links
    if(!Object.hasOwn(pages,key)){
      if(!initial)return
      key='case'
    }
    const p=new URLSearchParams(rest.join('&')), page=pages[key]
    const variant=numeric(p,'variant',0,(page.variants?.length||1)-1,0)
    const angle=page.turn?numeric(p,'angle',0,360,0):0
    let at=page.at
    if(page.range){
      const [,min,max,step]=page.range
      at=numeric(p,'at',min,max,at,step)
    }else if(page.buttons?.some(([,v])=>String(v)===p.get('at')))at=+p.get('at')
    const orbit=key!=='joint'&&key!=='pad'
    state={key,at,angle,variant,plain:orbit&&p.get('plain')==='1',side:orbit&&p.get('side')==='1'}
    const parent=key==='joint'?'inside':key
    for(const tab of $('steps').children){
      if(tab.hash==='#'+parent)tab.setAttribute('aria-current','page')
      else tab.removeAttribute('aria-current')
    }
    choices('variants',page.variants?.map((t,i)=>[t,i]),variant=>change({variant},key!=='hold'))
    choices('actions',page.buttons,at=>change({at},key!=='inside'))
    $('steps').hidden=$('controls').hidden=$('share').hidden=false
    draw(p)
  }
  $('travel').oninput=e=>change({at:+e.target.value})
  $('angle').oninput=e=>change({angle:+e.target.value})
  $('edge').onclick=()=>change({side:!state.side},false)
  $('plain').onclick=()=>change({plain:!state.plain})
  document.addEventListener('click',event=>{
    const a=event.target.closest('a[href^="#"]')
    if(!a||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey||event.button!==0)return
    if(!Object.hasOwn(pages,a.hash.slice(1).split('&')[0]))return
    if(a.hash===location.hash)route()
    if(a.closest('#evidence')||a.id==='follow'||$('steps').getBoundingClientRect().top<0)
      document.querySelector('.product').scrollIntoView()
  })
  window.addEventListener('hashchange',()=>route())
  route(true)
}

async function load(file){
  const r=await fetch(new URL(file,import.meta.url))
  if(!r.ok)throw Error('Missing viewing data')
  return r.json()
}
load('pixel-pocket.json').then(data=>start(unpack(data))).catch(error=>{
  console.warn(error)
  for(const id of ['steps','share','controls','tools','cuts'])$(id).hidden=true
  document.querySelector('canvas').hidden=true
  $('poster').hidden=false
  $('message').textContent='Showing stills. The pickup sequence and print instructions are below.'
})
