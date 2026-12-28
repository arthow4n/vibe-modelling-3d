import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {scenes} from './pocket.mjs'
import {last} from './pocket-use.mjs'
import {padMotion,section} from './pocket-sections.mjs'
const $=id=>document.getElementById(id)
const fold={range:['Fold',5.85,76,.05],at:5.85,buttons:[['Down',5.85],['Part open',25],['Raised',73]]}
const pages={
  case:{...fold,turn:true,follow:['pickup','Try pickup']},
  pickup:{at:2,range:['Reach',0,last,1],variants:['Straight','Diagonal','Other side','Hinge first'],
    buttons:[['Approach',0],['Find',2],['Lift',12],['Hook',last]],follow:['entry','Try other angles']},
  entry:{at:0,range:['Turn from the curve',0,180,5],variants:['14 mm pad','18 mm pad'],
    buttons:[['Curve',0],['Side',90],['Hinge',180]],follow:['pad','Slide in section']},
  pad:{at:12,range:['Slide',0,30,.1],variants:['14 mm pad','18 mm pad'],
    buttons:[['Before',0],['Start lift',12],['Pass under',26]],follow:['entry','Turn under pad']},
  hold:{at:0,variants:['Right hand','Left hand'],follow:['case','Turn the ring']},
  inside:{at:0,buttons:[['Carrier',0],['Ring',1],['Key',2],['Shield',3],['Trial',4]],follow:['joint','Cut through the hinge']},
  joint:{...fold,follow:['inside&at=2','Fit the key']},
  face:{at:0,turn:true,variants:['56 mm disc','65 × 100 mm','40 mm disc'],
    buttons:[['At contact',0],['Lift away',16]],follow:['case&side=1','Edge profile']}
}
const steps=[
  'Hold the flange towards you. The straight groove is at the bottom and the two bearing bridges point away.',
  'Push the closed loop through the U from this side, flat face away. Leave the straight shaft in its groove.',
  'Raise the loop a little. Feed the key shoulders first, with its crossbar under the shaft. Its flat base sits level with the flange.',
  'Set the flange inside the trial frame, then lay the thin TPU shield over it. Only the shield and joint are shown here.',
  'Hold a rigid board firmly against the shield and frame in place of the phone. Keep it there when you turn the joint over.'
]
function describe({key,variant,at,side},shot){
  switch(key){
  case 'case':return ['Fold and turn separately',
    'The orange feet set the lowest angle. Three flexible pads bear on the green carrier to slow the turn. There is no release to press.',
    'At the lower stop the ring projects 10.53 mm. The assembled case is about 24 mm thick there. A flat mount cannot sit against it.']
  case 'pickup':return [variant===3?'Over the hinge':'From the USB end',
    variant===3?'A straight slide stops at the axle. Follow the finger over it, down between the legs and under the far curve.':
      'The phone sits camera first in the pocket. The middle finger approaches the back, catches the curved end and curls through.',
    'These are posed movements with one side of the pocket cut away. The skin and rounded contact model differ. Fabric can still prevent a lift.']
  case 'entry':{
    const m=shot.lever
    const heading=m==='fixed'?'The base blocks the pad':m==='axle'?'Shaft first':
      m===0?'Almost no leverage':m<0?'The pad pushes down':'The pad pushes upwards'
    const text=typeof m==='number'?
      'A 1 N push perpendicular to the rim gives '+m.toFixed(2)+' N·mm of opening moment. '+
        (m<=0?'A straight slide stalls here. Try a sideways sweep.':'A small positive value may still be too little to lift the ring.'):
      'A straight pass cannot lift here. Try moving across the back or follow the hinge-first pickup.'
    return [heading,text,'First touch only. The pad slides from the USB end against a pressed ring at 4.4°. Friction, fabric and finger compression can change the outcome.']
  }
  case 'pad':return ['Can a fingertip start the lift?',
    'Slide a round pad along the back, from left to right. The section shows the lowest ring angle that clears it. The pad has no nail.',
    'This is a centre cut, 0.04 mm above the back. It leaves out friction and fabric. A broadside push can stall. The hinge-first path needs a curl.']
  case 'hold':return [side?'Reach across the screen':'Holding the phone',
    side?'The thumb reaches the centreline about 20 mm below mid-screen. The other hand is free.':
      'The middle finger threads through the ring. Swap hands to see the grip move around the same low pivot.',
    'The estimated camera views stay clear. The balance check is sensitive to how firmly the fingers settle. Try turning to landscape with the thumb lifted over padding.']
  case 'inside':return [['Phone side','Thread the ring','Close the bearings','Protect the phone','Try the backed joint'][at],steps[at],
    'Green, cream and orange are all PETG. The case and shield are TPU 95A. The loose pieces can fall out until backed.']
  case 'joint':return ['Two cuts through the joint',
    'The green bridge captures the cream axle above the orange key. The same key supports the loop at the lower stop. Lift to see the foot separate from the leg.',
    'At the left, the broad flange sits under the dark TPU ledge. The thin shield separates the joint from the phone. These cuts show the hinge area only.']
  case 'face':return ['A flat mount stands off',
    'Rotate the folded ring beneath the test face. At this angle the grip reaches about '+shot.standoff.toFixed(1)+' mm into the footprint above the case back.',
    'The circles assume a centred coil. The larger rectangular face extends farther towards USB. Geometry alone cannot predict charging or magnetic hold.']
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
function start(data,entries){
  const scene=scenes(data,entries),pad=padMotion(scene)
  let state,title
  const link=linkView({name:'Pixel 11 Pro XL',caption:()=>title,reset:()=>{draw();link.replace()},
    fragment:()=>{
      const {key,at,variant,angle,plain,side}=state
      const p=new URLSearchParams()
      if(variant)p.set('variant',variant)
      if(state.track!==1)p.set('track',state.track)
      if(at!==pages[key].at)p.set('at',at)
      if(angle!==180)p.set('angle',angle)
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
    $('follow').href='#'+url+(key==='hold'?'&at=67&angle='+(variant?241:119):
      variant&&(key==='pad'||key==='entry')?'&variant=1':'')
    $('follow').textContent=label
    active('actions',at)
    active('variants',variant)
    active('tracks',state.track)
    let read=at+'°'
    if(key==='pickup')read=(at+1)+' / '+(last+1)+' · '+shot.fold+'°'
    if(key==='pad'){
      const r=variant===1?9:7
      const result=pad(at-40,r)
      read=at.toFixed(1)+' mm · '+result.fold.toFixed(1)+'°'
      drawCut('upper','topLabel','USB end  →  Camera    ·    '+(r*2)+' mm pad','-52 -25 72 35',result.lines)
      $('hint').textContent='First contact after '+(40+result.first).toFixed(1)+' mm of travel'
    }else if(key==='joint'){
      const v=scene({key:'case',at,angle:0})
      drawCut('upper','topLabel','Across the shaft and bearing','-38 -12 54 17',section(v,9.31))
      drawCut('lower','bottomLabel','Across the leg and foot','-38 -12 54 17',section(v,14.96))
      $('hint').textContent='Orange key · Green carrier · Cream ring'
    }else $('hint').textContent=key==='entry'?'From USB · 0° faces the pad':'Drag to turn · Tap a surface to mark it'
    if(page.range){
      const [name,min,max,step]=page.range
      $('label').textContent=name
      Object.assign($('travel'),{min,max,step,value:at})
      $('travel').setAttribute('aria-valuetext',read)
      $('readout').textContent=read
    }
    const labelParts=[heading,page.variants?.[variant],page.range?read:null,page.turn?angle+'° turn':null,
      key==='entry'?((state.track-1)*12)+' mm offset':null]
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
    const track=key==='entry'?numeric(p,'track',0,2,1):1
    state={key,at,angle,variant,track,plain:orbit&&p.get('plain')==='1',side:orbit&&p.get('side')==='1'}
    const parent=key==='joint'?'inside':key==='entry'?'pad':key
    for(const tab of $('steps').children){
      if(tab.hash==='#'+parent)tab.setAttribute('aria-current','page')
      else tab.removeAttribute('aria-current')
    }
    choices('variants',page.variants?.map((t,i)=>[t,i]),variant=>change({variant},key!=='hold'))
    choices('tracks',key==='entry'?[['−12 mm',0],['Centre',1],['+12 mm',2]]:[],track=>change({track}))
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
Promise.all([load('pixel-pocket.json'),load('pocket-entry.json')])
  .then(([data,entries])=>start(unpack(data),entries)).catch(error=>{
  console.warn(error)
  for(const id of ['steps','share','controls','tools','cuts'])$(id).hidden=true
  document.querySelector('canvas').hidden=true
  $('poster').hidden=false
  $('message').textContent='Showing stills. The pickup sequence and print instructions are below.'
})
