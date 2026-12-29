import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {scenes} from './pocket.mjs'
import {paths} from './pocket-motion.mjs'
const last=paths[0].length-1
import {fingertip,section,linkage} from './pocket-sections.mjs'
const $=id=>document.getElementById(id)
const fold={range:['Fold',0,105,.5],at:0,buttons:[['Flat',0],['Part open',25],['Upright',90]]}
const reach={at:6,range:['Reach',0,last,1],buttons:[['Approach',0],['Touch',6],['Lift',14],['Under',19],['Hook',last]]}
const pages={
  case:{...fold,turn:true,follow:['face','Set a charger down']},
  pickup:{...reach,variants:['Flat','Diagonal','Part open','At an angle'],follow:['pad','See inside']},
  pad:{...reach,variants:['Flat','Diagonal','Part open','At an angle'],follow:['pickup','See the whole hand']},
  hold:{at:0,variants:['Right hand','Left hand'],range:['Adjust grip',0,10,1],
    buttons:[['Reading',0],['Photo',10]],follow:['case','Turn the ring']},
  // Keep the old #inside&at=3…6 links on their original parts.
  inside:{at:0,buttons:[['Carrier',0],['Ring',1],['Pin',2],['Frame',7],['Plate',3],['Support',4],['Shield',5],['Trial',6]],follow:['joint','Cut through the hinge']},
  joint:{...fold,follow:['inside&at=2','Thread the pin']},
  face:{at:0,turn:true,variants:['56 mm disc','65 × 100 mm','40 mm disc'],
    buttons:[['At contact',0],['Lift away',16]],follow:['case&side=1','Edge profile']}
}
const steps=[
  'Start with the wide flange on the table. The long bearing runs across the carrier.',
  'Lay the ring between the bearings, flat face up. The curve goes towards the open end. Hold it level while threading the pin.',
  'Thread 58 mm of straight 1.75 mm PETG filament through both bearings and the ring. Centre it so neither end protrudes.',
  'Keep the frame and carrier face down. Drop in the plate from behind, flat underside towards you. Fit the small tabs in the slots nearest the curved end.',
  'Drop the thin support into the other pair of slots. Its longer end points towards the hinge pin. Check that the support lies flush with the flange.',
  'Lay the round shield across the flange. Hold a smooth, rigid board firmly against it before turning the trial over.',
  'Keep the board against the shield. Slide a finger along the back towards the curved end of the ring.',
  'Support the frame by its edges, large recess up. Leave space below the hole. Turn the carrier over and lower it ring first. Stop if it binds at the three brake pads.'
]
const assemblySteps=['ring','ring','pin','plate','support','shield','shield&sample=10','frame']
function contact(pose,at,variant){
  const skew=variant===1||variant===3?'22°':null
  const path=skew?'The swivel starts '+skew+' across the path of the finger.':'The free end faces the USB port.'
  if(at<6)return [variant<2?'Approach from USB':'Start partly open',path+
    (variant<2?' The ring stays flat until the finger meets the plate.':' The ring starts at an assumed 28°.')]
  if(pose.bandX!==null){
    if(pose.plateX!==null)return ['The finger meets both parts',
      'The back of the finger now supports the arch. As the pad passes the support edge, the finger rocks the plate back down.']
    return ['Curl through',
      'The finger has left the plate. The back of the finger keeps lifting the ring as the hand moves in.']
  }
  if(at===6)return ['Touch the outside edge',path+' The pad reaches the green plate before it meets the ring.']
  return [at<14?'Slide along the back':'Keep sliding',
    'The finger presses the plate against a straight support underneath. The opposite edge lifts the ring beside the hinge.'+
    (variant>=2?' This example assumes the ring stays open until the plate catches up.':'')]
}
function describe({key,variant,at,side},shot){
  switch(key){
  case 'case':return ['Fold and turn separately',
    'The free end points towards USB at 180°. The pale green plate sits just outside the cream ring. Both sit level with the carrier.',
    'The hinge is 6.7 mm off the turn axis. The folded grip adds 1.36 mm to the case back.']
  case 'pickup':return [...contact(shot,at,variant),
    'The same hand surface drives the plate and ring. Fabric pressure, friction and play can prevent a lift. A reversed ring can miss the finger.']
  case 'pad':return [...contact(shot,at,variant),
    'The upper cut follows the contact on the middle finger. The lower cut passes through one ring leg and the fixed support.']
  case 'hold':return [side?'Reach across the screen':'From reading to a photo',
    side?'The thumb reaches the lower part of the screen in this example. It lifts as the phone turns.':
      'The carrier turns 32° and the hinge follows a short arc. The middle finger stays through the ring. Try the same movement with the other hand.',
    'Both poses clear the estimated main and ultrawide views. Check the real viewfinder at 0.5×. Finger size and grip pressure can change both balance and reach.']
  case 'inside':return [['Outside up','Seat the ring','Thread the hinge pin','Fit the lifting plate','Add the flat support','Cover the joint','Try the backed joint','Fit the carrier into the frame'][at],steps[at],
    'Use one 58 mm filament pin. The plate and support are loose until the shield and backing are in place.']
  case 'joint':return ['Inside the hinge',
    'One filament pin carries the ring. The ring can swing up freely while the plate stays on its support.',
    'The broad flange pulls against a continuous TPU ledge. A thin shield separates the rotating parts from the phone.']
  case 'face':return ['A level contact surface',
    (variant===2?'This smaller face relies on the ring being down. ':variant===0?'At some turns this disc needs the folded ring for support. ':'The flat face can rest across the carrier. ')+
    'Turn the folded ring underneath. The contact plane is '+(3.4+shot.standoff).toFixed(2)+' mm from the phone’s rear glass.',
    'The coil location is estimated. A flat face can land here in CAD. Magnetic attachment and charging need real tests.']
  }
}
function drawCut(id,label,caption,box,lines){
  const svg=$(id)
  $(label).textContent=caption
  svg.setAttribute('aria-label',caption)
  svg.setAttribute('viewBox',box)
  svg.replaceChildren(...lines.map(({d,color,outline})=>{
    const p=document.createElementNS(svg.namespaceURI,'path')
    p.setAttribute('fill',color)
    p.setAttribute('d',d)
    if(outline){p.style.fillRule='nonzero';p.style.stroke='none'}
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
      if(angle!==180&&pages[key].turn)p.set('angle',angle)
      if(plain)p.set('plain',1)
      if(side)p.set('side',1)
      return [key,p]
    }})
  function draw(params,keep=false){
    const {key,at,variant,side,angle,plain}=state
    const page=pages[key],cut=key==='joint'||key==='pad'
    const shot=key==='pad'?scene({key:'pickup',at,variant}):cut?null:scene(state)
    const [heading,text,note]=describe(state,shot)
    $('heading').textContent=heading
    $('description').textContent=text
    $('note').textContent=note
    $('cuts').hidden=!cut
    $('second').hidden=!cut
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
    if(key==='hold')suffix='&at=95&angle='+(variant?260+3.2*at:100-3.2*at)
    if(key==='pickup'||key==='pad'){
      const v=variant
      suffix='&at='+at+(v?'&variant='+v:'')
    }
    $('follow').href='#'+url+suffix
    $('follow').textContent=label
    $('hint').hidden=key==='inside'
    $('assemblyGuide').hidden=key!=='inside'
    if(key==='inside')$('assemblyGuide').hash='view='+assemblySteps[at]
    active('actions',at)
    active('variants',variant)
    let read=at+'°'
    if(key==='hold')read=+(3.2*at).toFixed(1)+'°'
    if(key==='pickup'||key==='pad')read=(at+1)+' / '+(last+1)+' · '+(+shot.fold.toFixed(1))+'°'
    if(key==='pad'){
      const tag=shot.bandX!==null?'ring contact':shot.plateX!==null?'plate contact':'approach'
      const wide=shot.fold>34||at<3
      drawCut('upper','topLabel','Middle finger at '+tag,
        wide?'-70 -32 100 40':'-48 -20 65 26',fingertip(shot))
      drawCut('lower','bottomLabel','Through the leg and support',
        shot.fold>40?'-37 -29 62 34':'-35 -19 57 23',linkage(shot))
      $('hint').textContent='USB end on the left · Cream ring · Green plate'
    }else if(key==='joint'){
      const v=scene({key:'case',at,angle:180})
      drawCut('upper','topLabel','Along the pin and its two bearings','-42 -3.2 84 17',section(v,0,true))
      const box=at>15?'-42 -30 84 40':'-42 -11 84 22'
      drawCut('lower','bottomLabel','Through a leg and the support',box,section(v,14.45))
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
    link.show(!cut&&shot?{...shot,alt:title}:null,params,keep)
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
    const angle=page.turn?numeric(p,'angle',0,360,180):180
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
