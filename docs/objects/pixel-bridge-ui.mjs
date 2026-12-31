import {roll,grip} from './pixel-roll.mjs'
import {keyStudy,rockAngle} from './pixel-key.mjs'
import {bridge} from './pixel-bridge.mjs'
import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'

const $=id=>document.getElementById(id)
const rolling=document.body.dataset.model==='roll'
const keyed=document.body.dataset.model==='key'
const title=keyed?'Key':rolling?'Roll':'Bridge'
const model=title.toLowerCase()
const modes={
  bank:['Folded swivel',360,0,[['USB',0],['6°',6],['Across',90],['Reverse',180],['One turn',360]]],
  failure:['Arc · tip from first contact',100,0,[['First touch',0],['Halfway',50],['Tipped',100]]],
  seat:['Lower the bank',24,0,[['Clear',0],['Halfway',12],['Seated',24]]],
  lift:['Lift',130,0,[['Flat',0],['Catch',15],['Through',105],['Past upright',130]]],
  turn:['Turn phone',360,0,[['Portrait',0],['Landscape',90],['Reverse',180],['One turn',360]]],
  close:['Fold',130,105,[['Through',105],['Lower',30],['Park',0]]]
}
if(rolling){
  modes.lift=['Press',130,0,[['Flat',0],['Start',25],['Upright',90],['Grip',grip],['Limit',130]]]
  modes.close=['Fold',130,90,[['Upright',90],['Lower',30],['Park',0]]]
  modes.drift=['Missed pickup',180,180,[['Aligned',0],['Quarter',90],['Reversed',180]]]
  modes.carry=['Withdrawal',180,0,[['Grasp',0],['Partial',90],['Out',180]]]
}
if(keyed){
  modes.lift=['Press',94,0,[['Flat',0],['Start',25],['Raise',60],['Open',94]]]
  modes.jam=['Reversed press',94,25,[['Flat',0],['Blocked',25],['Through finger',40],['End',94]]]
  modes.close=['Fold',94,94,[['Open',94],['Lower',30],['Park',0]]]
  modes.carry=['Trial',180,0,[['Grasp',0],['Partial',90],['Out',180]]]
  modes.rock=['Shift load',1,1,[['USB',0],['Camera',1]]]
}
const controls={size:[65,60,70,40,56],base:[0,-15],x:[0,-5,5],y:[0,-5,5],skew:[0,-5,5]}
const slider=$('move'),canvas=document.querySelector('canvas')
let source,link,state
function cue({page,at},scene){
  if(keyed){
    if(page==='lift')return 'Press the yellow key. Each little pin lifts one arm. The middle finger loses contact before reaching the inside of the loop. Hand omitted.'
    if(page==='carry')return 'External support required. The four simulated contacts cannot carry the load. The grey block represents the backing.'
    if(page==='turn')return 'Supported turn with the loop held open. The wheel and button stay together. A loaded turn remains unverified.'
    if(page==='close')return 'Support the dummy. Guide the loop down towards the camera. Both pins lift the key on the way down.'
  }
  if(page==='failure')return at===0?
    'Arc stops on the moving arches. The centre of the bank is 25.5 mm outside the first support span. Choose Tipped to see the camera end drop.':
    'The bank pivots on the arches until it reaches the camera rim. The end-to-end difference is '+(100*Math.sin(scene.tip)).toFixed(2)+' mm here. The map shows first contact.'
  if(page==='bank')return state.above?
    'The face is raised 18 mm to expose the supports. The map shows where it will touch when lowered.':
    'Only the fixed lands touch. The nearest obstruction is at least 1.10 mm below the plane in nominal CAD. Compare folded positions with the bank removed between checks.'
  if(page==='seat')return at<24?'The purple block has an uninterrupted 65 × 100 mm underside. Lower it over the folded ring.':
    'Check opposite corners of the real accessory. Stop if the bank clicks, rocks or rests on the ring.'
  if(page==='carry')return 'The backing stays fixed while the dummy moves towards USB. Five finger contacts take the load. The hand and cloth are omitted.'
  if(rolling&&page==='close')return 'Support the dummy and guide the bow towards the camera. Rest both arms on the small stops before setting down a flat gauge.'
  if(rolling&&page==='lift')return at<=25?
    'Feel between the two arches from USB. Press the central bar towards the glass with the pad of the middle finger. The short stroke needs a physical test.':
    at<=grip?'The bow rolls back over that finger. Squeeze both flanks and brace the USB corner before lifting.':
      'Past the simulated grip. Stop for resistance. The mechanism is shown without the hand.'
  if(page==='turn')return 'Support the dummy. Loosen the edge grip, leave a finger through the bow and turn the case around it. A tight hold can block the turn.'
  if(page==='close')return at>30?'Support the dummy. Withdraw your finger and guide the bow down. Keep clear of the arches.':
    'The two little stops set the folded height. Park over the USB scoop for pickup. A flat accessory needs no swivel alignment.'
  return at<=15?'Reach from USB with a low middle finger. Aim under the rounded edge. A high fingertip can ride over.':
    at<=105?'Curl through and take both edges with the same hand. Keep a catch under the dummy.':
    'The bow swings past upright. Stop at resistance. Try the 105° grip before going further.'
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

function cuts(scene){
  for(const key of rolling||keyed?['bar','hinge','flange']:['hinge','flange']){
    $(key).replaceChildren(...source.section(scene,key).map(({d,fill,key})=>{
      const path=document.createElementNS('http://www.w3.org/2000/svg','path')
      path.setAttribute('d',d)
      path.setAttribute('fill',fill)
      path.dataset.part=key
      return path
    }))
  }
}

function diagram(scene){
  const {points,hull,margin,load,reserve,width,length,x,y,skew}=scene.support
  const old=state.page==='failure'
  const color=old?'#b93449':'#116561'
  const footprint=length?`<rect x="${-width/2}" y="${-length/2}" width="${width}" height="${length}"/>`:
    `<circle r="${width/2}"/>`
  // Use only bounded numeric geometry from the selected model and presets.
  $('map').innerHTML=`<g transform="scale(1 -1)">
    <rect x="-39" y="-82" width="78" height="164" rx="12" fill="#fff" stroke="#90a5a4"/>
    <rect x="-35" y="42" width="70" height="26" rx="13" fill="#d2dfdf"/>
    <g transform="translate(${x} ${y}) rotate(${skew})" fill="#ded6f5" stroke="#7865aa">${footprint}</g>
    <polygon points="${hull.map(p=>p.join(',')).join(' ')}" fill="${color}" fill-opacity=".12" stroke="${color}" stroke-width="1.1"/>
    <path d="${points.map(([a,b])=>'M'+a+' '+b+'h.12').join('')}" stroke="${color}" stroke-width=".89" stroke-linecap="round"/>
    <circle cx="${x}" cy="${y}" r="${load}" fill="#f3be6c" stroke="#8c5518" stroke-width=".9"/>
    <circle cx="${x}" cy="${y}" r="1.7" fill="#372618"/>
  </g>`
  $('what').textContent=scene.label
  $('balance').textContent=old?Math.abs(margin).toFixed(1)+' mm outside':reserve.toFixed(2)+' mm spare'
  $('balance').classList.toggle('blocked',old)
  $('explain').textContent=old?
    'The centre misses the red span. Even the original bank alone can tip.':
    'Green marks contact and its span. The yellow disc covers a '+load+' mm load shift in any direction. The margin includes that shift.'
}

function paint(params,keep=false){
  const trial=state.page==='drift'
  const scene=source.pose(trial?{...state,page:'bank'}:state)
  if(trial){
    // Hold the camera-down case fixed and turn the entire folded grip.
    // No hand shown here. Retain the failed contact trials in the study.
    scene.parts=scene.parts.filter(p=>p.key!=='gauge')
    delete scene.support
    const down=([x,y,z])=>[-x,-y,z]
    for(const p of scene.parts)p.mesh={...p.mesh,points:p.mesh.points.map(down)}
    scene.focus={target:[0,state.detail?36:0,4],span:state.detail?100:190,aspect:1}
    scene.eye=[.36,.16,1.4]
    scene.cue='Camera down. At 180° the same middle pad misses by 0.29 mm while the rigid fingertip crosses the bow by 1.08 mm. The attempted return also fails. Hands omitted.'
    scene.alt='Roll · '+scene.value+' · USB up'
  }
  const {at,page,plain,detail,above,size}=state
  const old=page==='failure',bank=page==='bank'
  $('captionTag').hidden=!scene.support||params?.get('play')==='use'
  if(scene.support){
    $('poseLabel').textContent=old?'Arc · '+scene.value:scene.label.replace(' mm bank','')+' · '+(scene.lift?scene.lift+' mm up':'seated')
    $('other').textContent=old?'Compare '+title:'Compare Arc'
    $('other').href=(old?'#bank':'#failure&at=100')+(detail?'&detail=1':'')
  }
  $('position').value=scene.value
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('cue').textContent=scene.cue||cue(state,scene)
  $('cue').classList.toggle('blocked',old||page==='drift'||page==='jam'||page==='rock')
  $('detail').setAttribute('aria-pressed',String(detail))
  $('detail').textContent=scene.support?(detail?'Oblique view':'Sight along face'):(detail?'Whole case':'Closer')
  $('above').hidden=!bank
  $('above').setAttribute('aria-pressed',String(above))
  $('above').textContent=above?'Seat gauge':'Lift gauge'
  $('colour').checked=plain
  $('sections').hidden=Boolean(scene.support)||page==='carry'||page==='rock'||trial
  $('detail').hidden=page==='carry'
  $('contact').hidden=!scene.support
  $('choose').hidden=!bank
  $('showFace').hidden=bank||page==='seat'
  $('showFace').textContent=old?'Compare '+title:'Check folded fit'
  if(scene.support)diagram(scene)
  else if(page!=='carry'&&page!=='rock'&&!trial)cuts(scene)
  for(const key of Object.keys(controls)){
    $(key).value=state[key]
    $(key).disabled=size<=56&&(key==='base'||key==='skew')
  }
  for(const button of $('ticks').children)
    button.setAttribute('aria-pressed',String(Number(button.value)===at))
  $('hint').textContent='Drag to turn · Pinch to zoom'
  $('sceneName').textContent=old?'Arc · Rejected':title
  $('intro').textContent=old?'The flat bank meets the tall arches first. Watch how it tips towards the camera.':
    'A folded ring under fixed supports. Try a whole power bank, then lift it away to inspect the grip.'
  link.show(scene,params,keep&&link.hasCamera())
}
function adjust(change){
  state={...state,...change}
  if(state.size<=56)state={...state,base:0,skew:0}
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
  const fine=rolling&&page==='lift'
  slider.step=fine?'.001':'1'
  const scale=fine?1000:1
  const at=Number.isFinite(input)?Math.min(max,Math.max(0,Math.round(input*scale)/scale)):start
  state={page,at,plain:params.get('plain')==='1',detail:params.get('detail')==='1',
    above:page==='bank'&&params.get('above')==='1'}
  for(const [key,allowed] of Object.entries(controls)){
    const value=Number(params.get(key))
    state[key]=allowed.includes(value)?value:allowed[0]
  }
  if(state.size<=56)state={...state,base:0,skew:0}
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
  async function surfaces(file){
    const response=await fetch(new URL(file,import.meta.url))
    if(!response.ok)throw Error('Missing '+file)
    return response.json()
  }
  const data=await Promise.all([surfaces('./pixel-'+model+'.json'),surfaces('./pixel-arc.json')])
  source=(keyed?keyStudy:rolling?roll:bridge)(...data)
  if(rolling||keyed)loadDiagram()
  link=linkView({name:'Pixel '+title,fragment,caption:()=>modes[state.page][0]+' · '+$('position').value,
    usePlayer,usage:()=>source,reset(){paint();link.replace()}})
  slider.oninput=()=>adjust({at:+slider.value})
  $('colour').onchange=e=>adjust({plain:e.target.checked})
  $('detail').onclick=()=>adjust({detail:!state.detail})
  $('above').onclick=()=>adjust({above:!state.above})
  for(const key of Object.keys(controls))$(key).onchange=e=>adjust({[key]:+e.target.value})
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

function loadDiagram(){
  const button=document.getElementById('camLoad'),usb=document.getElementById('usbLoad')
  function shiftLoad(camera){
    const angle=keyed?rockAngle(camera):camera?Math.asin(.50/Math.hypot(.70,25.76))-Math.atan2(.70,25.76):Math.asin(.20/55)
    const height=y=>100-160*(y-5)*Math.tan(angle)
    const load=camera?8:-8
    document.getElementById('underside').setAttribute('d','M20 '+height(-50)+' L420 '+height(50))
    document.getElementById('force').setAttribute('transform','translate('+(220+4*load)+' '+height(load)+')')
    document.getElementById('shiftResult').textContent=(100*Math.abs(Math.sin(angle))).toFixed(3)+
      ' mm end difference. '+(camera?'The camera end drops. This exceeds the 0.65 mm limit.':'The USB edge touches the low rails.')
    if(keyed)$('seeLoad').href='#rock&at='+Number(camera)+'&detail=1'
    button.setAttribute('aria-pressed',String(camera))
    usb.setAttribute('aria-pressed',String(!camera))
  }
  button.onclick=()=>shiftLoad(true)
  usb.onclick=()=>shiftLoad(false)
  shiftLoad(true)
}
