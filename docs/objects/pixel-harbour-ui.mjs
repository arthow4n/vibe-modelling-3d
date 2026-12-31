import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'
import {harbour} from './pixel-harbour.mjs'

const $=id=>document.getElementById(id)
const modes={
  bank:['Folded swivel',360,0,[['USB',0],['Across',90],['Reverse',180],['Full turn',360]]],
  seat:['Lower the bank',24,0,[['Clear',0],['Halfway',12],['Seated',24]]],
  rock:['Load position',1,0,[['4 mm to USB',0],['4 mm to camera',1]]],
  room:['Finger room',16,4,[['Ø20',1],['Ø22 low',2],['Ø22 raised',4],['Ø23',10],['Ø24',15]]],
  lift:['Opening',90,0,[['Flat',0],['First turn',15],['Lost contact',55],['Upright',90]]],
  turn:['Swivel',360,0,[['Along',0],['Across',90],['Reverse',180],['Full turn',360]]],
  close:['Fold',90,90,[['Upright',90],['Lower',30],['Flat',0]]]
}
const controls={size:[65,60,70,40,56],base:[0,-15],x:[0,-5,5],y:[0,-5,5],skew:[0,-5,5]}
const slider=$('move'),canvas=document.querySelector('canvas')
let source,link,state,probes
function cue(page,scene){
  if(page==='rock')return 'A 0.20 mm ridge tips the disc past 0.5° in both directions. The loaded side bears on the slope. The opposite edge rises.'
  if(page==='bank'||page==='seat')return scene.lift?
    'Gauge clear. The map shows where the whole face would land. Look inside the grip or lower the gauge.':
    'Nominal flat back. The ring sits 0.90 mm below the plane. Try the uneven print to see why the level result is insufficient.'
  if(page==='room'){
    const q=probes[state.at]
    const hits=[['back',q.back_mm3],['loop',q.loop_mm3],['floor',q.floor_mm3]]
      .filter(([,volume])=>volume>.001).map(([name,v])=>name+' '+v.toFixed(2)+' mm³')
    return (hits.length?'Interference with '+hits.join(', ')+'. ':'Clear at this position. ')+
      'The 36 mm rod models a straight finger. Try another height or angle. A clear position alone cannot show comfort.'
  }
  if(page==='lift')return 'Camera down, USB up. The middle finger would have to start the motion here. This slider forces the turn. No continuous pickup was verified.'
  if(page==='turn')return 'Two ends move around the same circular channel. No hand is carrying the phone here. Off-centre load and wear could change the turn.'
  return 'The supported loop folds into the back. The fitted phone traps the floor under both ends. Play assembly to look inside.'
}
function fragment(){
  const {page,at,detail,plain,above}=state
  const p=new URLSearchParams()
  if(at!==modes[page][2])p.set('at',at)
  if(detail)p.set('detail','1')
  if(plain)p.set('plain','1')
  if(page==='bank'){
    for(const [key,[initial]] of Object.entries(controls))if(state[key]!==initial)p.set(key,state[key])
    if(above)p.set('above','1')
  }
  return [page,p]
}

function diagram(scene){
  const {points,hull,margin,load,reserve,width,length,x,y,skew}=scene.support
  const color=reserve<2?'#b93449':'#14685d'
  const footprint=length?`<rect x="${-width/2}" y="${-length/2}" width="${width}" height="${length}"/>`:
    `<circle r="${width/2}"/>`
  // Use only bounded numeric geometry from the selected model and presets.
  $('map').innerHTML=`<g transform="scale(1 -1)">
    <rect x="-40.65" y="-83.75" width="81.3" height="167.5" rx="14.85" fill="#fff" stroke="#90a5a4"/>
    <rect x="-36.3" y="40.75" width="72.6" height="29.4" rx="14.7" fill="#d2dfdf"/>
    <circle cx="0" cy="-35" r="19.65" fill="#d2dfdf"/>
    <g transform="translate(${x} ${y}) rotate(${skew})" fill="#ded6f5" stroke="#7865aa">${footprint}</g>
    <polygon points="${hull.map(p=>p.join(',')).join(' ')}" fill="${color}" fill-opacity=".12" stroke="${color}" stroke-width="1.1"/>
    <path d="${points.map(([a,b])=>'M'+a+' '+b+'h.12').join('')}" stroke="${color}" stroke-width=".89" stroke-linecap="round"/>
    <circle cx="${x}" cy="${y}" r="${load}" fill="#f3be6c" stroke="#8c5518" stroke-width=".9"/>
    <circle cx="${x}" cy="${y}" r="1.7" fill="#372618"/>
  </g>`
  $('what').textContent=scene.label
  $('balance').textContent=reserve.toFixed(2)+' mm spare'
  $('balance').classList.toggle('blocked',reserve<=2)
  $('explain').textContent='Dots show fixed contact. The outline spans them. Spare margin allows '+load+' mm of load shift inside the yellow disc.'
}

function paint(params,keep=false){
  const scene=source.pose(state.page==='room'?{...state,gauge:probes[state.at]}:state)
  const {at,page,plain,detail,above,size}=state
  const bank=page==='bank',rock=page==='rock'
  $('position').value=scene.value
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('cue').textContent=cue(page,scene)
  $('detail').setAttribute('aria-pressed',String(detail))
  $('detail').textContent=scene.label?(detail?'Oblique view':'Sight along face'):(detail?'Whole case':'Closer')
  $('above').hidden=!bank
  $('above').setAttribute('aria-pressed',String(above))
  $('above').textContent=above?'Seat gauge':'Lift gauge'
  $('colour').checked=plain
  $('contact').hidden=!scene.support
  $('choose').hidden=!bank
  $('section').hidden=!rock
  $('intro').textContent=page==='room'?'Does the opening stay usable on the phone? Green rods clear. Red rods intersect the grip or back.':rock?'A ridge one print layer high tips a small charger. Switch the load to see both extremes.':
    scene.label?'Test a bank over the attached grip. Shift it, change its size or lift it to see the folded loop.':
    'A ring with no separate swivel plate. The hand test could not establish a blind pickup.'
  if(scene.support)diagram(scene)
  if(rock){
    // True 0.40 mm difference over 40 mm. Enlarge the vertical axis 40 times.
    const d=at?-52:52
    $('tilted').setAttribute('d','M25 '+(69+d)+' L285 '+(69-d))
    $('load').setAttribute('transform','translate('+(at?181:129)+' 55.4)')
    $('tiltNote').textContent=(at?'Camera':'USB')+' end loaded · 0.573°'
  }
  for(const key of Object.keys(controls)){
    $(key).value=state[key]
    $(key).disabled=size<=56&&key==='skew'
  }
  for(const button of $('ticks').children)
    button.setAttribute('aria-pressed',String(Number(button.value)===at))
  $('hint').textContent='Drag to turn · Pinch to zoom'
  link.show(scene,params,keep&&link.hasCamera())
}
function adjust(change){
  state={...state,...change}
  if(state.size<=56)state.skew=0
  paint(undefined,!('detail' in change))
  link.replace()
}
function route(){
  const [name,...fields]=location.hash.slice(1).split('&')
  if(name&&!Object.hasOwn(modes,name)&&state)return
  const page=Object.hasOwn(modes,name)?name:'bank'
  const params=new URLSearchParams(fields.join('&'))
  const [label,max,start,ticks]=modes[page]
  const input=params.has('at')?Number(params.get('at')):start
  const at=Number.isFinite(input)?Math.min(max,Math.max(0,Math.round(input))):start
  state={page,at,plain:params.get('plain')==='1',detail:params.get('detail')==='1',
    above:page==='bank'&&params.get('above')==='1'}
  for(const [key,allowed] of Object.entries(controls)){
    const value=params.has(key)?Number(params.get(key)):allowed[0]
    state[key]=allowed.includes(value)?value:allowed[0]
  }
  if(state.size<=56)state.skew=0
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
  // The manual review uses the case and rods only. The video worker
  // selects this same pose source from the workshop's model registry.
  async function read(file){
    const response=await fetch(new URL(file,import.meta.url))
    if(!response.ok)throw Error('Could not load '+file)
    return response.json()
  }
  const [data,room]=await Promise.all([read('pixel-harbour.json'),read('pixel-harbour-room.json')])
  source=harbour(data)
  probes=room
  link=linkView({name:'Pixel Harbour',fragment,caption:()=>modes[state.page][0]+' · '+$('position').value,
    usePlayer,usage:()=>source,reset(){paint();link.replace()}})
  slider.oninput=()=>adjust({at:+slider.value})
  $('colour').onchange=e=>adjust({plain:e.target.checked})
  $('detail').onclick=()=>adjust({detail:!state.detail})
  $('above').onclick=()=>adjust({above:!state.above})
  for(const key of Object.keys(controls))$(key).onchange=e=>adjust({[key]:+e.target.value})
  $('share').hidden=$('controls').hidden=document.querySelector('.guide nav').hidden=false
  route()
  addEventListener('hashchange',route)
  for(const a of document.querySelectorAll('a[href^="#"]')){
    if(Object.hasOwn(modes,a.hash.slice(1).split('&')[0])&&!a.closest('nav'))
      a.addEventListener('click',()=>document.querySelector('.product').scrollIntoView())
  }
}
start().catch(e=>{
  console.error(e)
  $('controls').hidden=canvas.hidden=$('share').hidden=true
  $('poster').hidden=false
  $('hint').textContent='3D unavailable. See the inspection views and print record below.'
})

// Longitudinal sections through the experimental envelopes. Geometry follows
// edge.py, withdraw.py, pressure.py and threshold.py. No unseen drive added.
function experiment(){
  const design=$('principle').value
  const stop={edge:9,slide:6,floor:4,gate:4,return:4}[design]
  const slider=$('phase')
  slider.max=stop
  const i=+slider.value,t=i/stop
  let text='',parts=''
  const color='#ce7343',plate='#e4b342',back='#597987'
  const rect=(y,z,w,h,fill)=>'<rect x="'+y+'" y="'+z+'" width="'+w+'" height="'+h+'" fill="'+fill+'"/>'
  const circle=(y,z,r,fill)=>'<circle cx="'+y+'" cy="'+z+'" r="'+r+'" fill="'+fill+'"/>'
  const projected=(y,z,q,h)=>'<line x1="'+y+'" y1="'+z+'" x2="'+q+'" y2="'+h+'" stroke="#b25631" stroke-width=".58" stroke-dasharray="1.6 1.2"/>'
  const arrow=(y,z,a)=>'<g transform="translate('+y+' '+z+') rotate('+a+')">'+
    '<path d="M-11 -.4H-3V-1.6L0 0 -3 1.6V.4H-11Z" fill="#72364e"/></g>'
  const eye=(y,z)=>projected(y-15.8,z,y+15.8,z)+circle(y-15.8,z,1.8,color)+circle(y+15.8,z,1.8,color)
  const base=(l,r,h)=>rect(l,-10,r-l,10+h,back)
  $('stage').textContent=Math.round(100*t)+'%'
  const study=$('study')
  study.href=study.href.replace(/(loads|second-search)\.md.*$/,'loads.md')
  if(design==='edge'){
    const a=90*t* Math.PI/180
    const gaps=[3.13,3.31,3.41,3.42,3.34,3.18,2.99,2.68,2.48,2.37]
    parts=base(-83.5,-18,0)+base(-18,-10,7)+rect(-59,0,10,6,'#364657')
    const y=-55.9-31.6*Math.cos(a),z=4.2+31.6*Math.sin(a)
    const b=(28-49.5*t)*Math.PI/180
    parts+=projected(-55.9,4.2,y,z)+circle(-55.9,4.2,1.8,color)+circle(y,z,1.8,color)
    parts+=arrow(y-2.2*Math.cos(b),z-2.2*Math.sin(b),28-49.5*t)
    text=(10*i)+'° imposed opening. At the 24° approach the visible pad still misses by '+gaps[i].toFixed(2)+' mm. Swivelling the ring sideways removes the exposed lip.'
  }else if(design==='slide'){
    const drive=[-.03,-.06,-.10,-.12,-.11,-.06,.04]
    parts=base(-83.5,-78,7)+base(-78,-15,.7)+base(-15,-10,7)
    const y=-37-18*t,z=4.2+18*(.07*t+.29*t*t)
    const beta=[71,67,64,60,55,47,38][i]
    parts+=eye(y,z)+arrow(y-15.8+2.2*Math.cos(beta*Math.PI/180),z+2.2*Math.sin(beta*Math.PI/180),180+beta)
    text=(18*t).toFixed(0)+' mm travel. Net drive per unit pad force is '+drive[i].toFixed(2)+' with assumed guide friction 0.30. The initial push cannot overcome it.'
  }else if(design==='floor'){
    parts=base(-83.5,-73,7)+base(-73,-23,.6)+base(-23,-10,7)
    parts+=rect(-60.8,.6,25.6,5.4-4.2*t,plate)+eye(-48,4.2+8*t)+arrow(-48,6.3-4.2*t,-90)
    text=(4.2*t).toFixed(2)+' mm press for '+(8*t).toFixed(1)+' mm rise. The finger must keep pressing while it curls. The sustained contact is unverified.'
    study.href=study.href.replace('loads.md','second-search.md')
  }else{
    const a=87*t,sign=design==='return'?-1:1
    parts=base(-83.5,-10,.7)+rect(-74,4.7-3.8*t,56.5,1.3,plate)
    parts+='<g transform="translate(-39 4) scale('+sign+' 1) rotate('+a+')">'+rect(23,-2,4,4,color)+'</g>'
    parts+=projected(-39,4,-39+sign*25*Math.cos(a*Math.PI/180),4+25*Math.sin(a*Math.PI/180))
    parts+=circle(-39,4,1,'#34445c')+arrow(-58,6.5-3.8*t,-90)
    text=sign===1?a.toFixed(2)+'° requested. The finger must depress the long plate before entering the raised arch. Its drive is hypothetical.':
      'Reversed start. The folded crown occupies 130 mm³ of the same volume as the plate. The raised views are unreachable by that route.'
  }
  $('testRig').innerHTML='<g transform="translate(409,157) scale(4,-4)">'+parts+'</g>'+
    '<text x="15" y="214" font-size="12">USB</text><text x="345" y="214" font-size="12" text-anchor="end">To camera</text>'
  $('reading').textContent=text
}
$('principle').onchange=()=>{$('phase').value=0;experiment()}
$('phase').oninput=experiment
experiment()
