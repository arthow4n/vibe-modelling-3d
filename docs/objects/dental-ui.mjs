import {viewer} from './orbit.mjs'
import {unpack,scenes,stroke,passage,jaws} from './dental-cup.mjs'

const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),poster=$('poster')
const links=Array.from($('steps').querySelectorAll('a'))
const keys=links.map(a=>a.hash.slice(1))
const defaults={case:0,open:0,reach:0,fit:127,inside:0}
const limits={case:0,open:100,reach:3,fit:180,inside:3}
const descriptions={
  case:[$('heading').textContent,$('description').textContent,$('note').textContent],
  open:['Press first, then lift',
    'Press the three lines with your thumb. Keep hold of both halves as the hood slides past the catch. Lift until you can see the bristles.',
    'Illustrated motion with one reference pair of hands. The press travels about 1.4 mm in a beam estimate. The lift and the poses are prescribed.'],
  reach:['Take either item',
    'Set the hood on its closed end. Choose an item below to see how to take it from the cup.',
    'The brush and full tube are approximate. A very short or rolled-up tube will sit deeper.'],
  fit:['Angle the flat seal',
    'Look down through the hood. The dot marks the closest point on the flat seal. Turn it to miss the wall and the four catches.',
    'The dashed circle shows the cap below. This checks a 2 mm thick seal passing the hood mouth with both items centred. Other sections can have less room.'],
  inside:['Soft where the load lands',
    'The round sleeve steadies the brush. Four soft fingers guide the tube just above the cap so the lid can pass between them.',
    'Shells hidden. Estimated flex around a 40 mm shoulder and a 30 mm brush. Turn the case over to see where each item can go if it slips.']
}

let view,build,key='case',value=0,travel=0,wide=false,marker=null,rear=false,down=null
const msg=$('message')
function cameraText(withCamera=true) {
  const params=new URLSearchParams()
  if(value!==defaults[key])params.set('at',value)
  if(key==='reach'&&travel)params.set('take',travel)
  if(key==='fit'&&wide)params.set('width',62)
  if(withCamera&&key!=='fit') {
    const pose=view.camera()
    if(pose)params.set('eye',pose.join(','))
    if(rear&&!pose)params.set('back','1')
    if(marker&&!$('pin').hidden)params.set('mark',marker.point.join(','))
  }
  return '#'+key+(params.size?'&'+params:'')
}
function pointOnScreen() {
  const p=marker&&view.project(marker.point)
  $('pin').hidden=!p||p.some(x=>x<0||x>1)
  if(p){
    $('pin').style.left=p[0]*100+'%'
    $('pin').style.top=p[1]*100+'%'
  }
}
function clear() {
  marker=null
  $('pin').hidden=true
  msg.textContent=''
  $('manual').hidden=true
}
function highlight(node,selected) {
  node.setAttribute('aria-pressed',String(selected))
}
function plan() {
  const result=passage(value,wide?62:55)
  $('wide').checked=wide
  const {gap,at,limit,corners}=result
  const stop=gap<-.05,close=gap<1
  const tone=stop?'#b73d22':close?'#926213':'#106051'
  $('seal').setAttribute('points',corners.map(p=>[p[0],p[1]].join(',')).join(' '))
  $('seal').setAttribute('fill',stop?'#ff957e':'#ffb762')
  $('seal').setAttribute('stroke',tone)
  $('near').setAttribute('cx',at[0])
  $('near').setAttribute('cy',at[1])
  $('near').setAttribute('stroke',tone)
  $('reading').textContent=(wide?'62':'55')+' mm · '+value+'°'
  $('degrees').value=value
  const amount=Math.abs(gap).toFixed(1)+' mm'
  const reading=stop?'Overlaps the '+limit+' by '+amount:gap<.05?'At the '+limit:amount+' to the '+limit
  $('hint').textContent=reading
  $('hint').style.color=tone
  $('heading').textContent=stop?'The seal catches':close?'Little room for error':'The seal clears'
  document.querySelectorAll('[data-angle]').forEach(n=>highlight(n,+n.dataset.angle===value))
}
function draw({keep=false,angle=null}={}) {
  const flat=key==='fit'
  $('tools').hidden=flat
  canvas.hidden=flat
  $('plan').toggleAttribute('hidden',!flat)
  $('hint').style.color=''
  $('hint').textContent='Drag to turn · tap to mark'
  if(flat) {
    poster.hidden=true
    plan()
    return
  }
  const scene=build(key,value,travel)
  if(key==='inside') {
    $('heading').textContent=[descriptions.inside[0],'The insert lifts out','Still in the guide','Clear of the guide'][value]
    $('description').textContent=[descriptions.inside[1],
      'The brush sleeve is on the right. Three openings under the raised tube seat let rinse water out.',
      'Upside down, a 160 mm tube can slide 28 mm to the soft pad. About 6 mm of the cap is still inside the fingers.',
      'With a 145 mm tube, the cap could end up 9 mm clear of the fingers. It can tip sideways or come back down crooked.'][value]
    $('note').textContent=value>=2?'Both items shown at the end of a straight slide. The outer case is hidden. Real slip, tilt and impact depend on the fit.':
      value===1?'The insert is one flexible print. Its foot tucks under three small clips in the cup.':descriptions.inside[2]
  }
  if(key==='reach') {
    const take=value===1||value===2
    $('removal').hidden=!take
    $('heading').textContent=[descriptions.reach[0],'Above the switch','Steady the cup','Two separate seats'][value]
    $('description').textContent=[descriptions.reach[1],
      'Rest the cup on the counter. Lift the handle along the sleeve. Brace the cup if it starts to move.',
      'Keep the cup raised in one hand. Grip the tube just below the flat seal and pull up to free the cap.',
      'Put the closed cap on the left and the handle on the right. To clean, empty the cup and pull up on the round sleeve.'][value]
    $('note').textContent=take?'Posed reach and lift. The tube, switch and brush are approximate. Effort depends on grip, fit and moisture.':descriptions.reach[2]
    $('pickup').value=travel
    $('taken').textContent=travel<0?'Reaching':travel===0?'At grip':travel+' mm lift'
    document.querySelectorAll('[data-take]').forEach(n=>highlight(n,+n.dataset.take===travel))
  }
  if(key==='open') {
    const {press,lift}=stroke(value)
    $('stroke').value=value
    $('lift').textContent=value<0?'Reaching':value<=12?(press*1.43).toFixed(1)+' mm press':Math.round(lift)+' mm lift'
    $('heading').textContent=value<0?'Hold the lower cup':value<12?'Press first, then lift':value<36?'Keep the button in':value<98?'Lift past the brush':'Both items stay in the cup'
    $('description').textContent=value<0?'Keep one hand on the short end. Wrap the other hand around the hood.':value<12?descriptions.open[1]:value<36?
      'Move the hood straight up. Your other hand stays below the seam, away from the moving edge.':
      value<98?'The catches have passed. Keep the hood in line with the brush until the bristles are clear.':
      'Put the hood aside. At the sink, turn it over and stand it on its closed end.'
    $('reverse').textContent=rear?'See the front':'See the back'
    document.querySelectorAll('[data-position]').forEach(n=>highlight(n,+n.dataset.position===value))
    if(rear) {
      scene.eye=[.08,1,.20]
      scene.still=value===0?'../images/dental/back.webp':null
    }
  }
  document.querySelectorAll('[data-item]').forEach(n=>highlight(n,+n.dataset.item===value))
  scene.alt=descriptions[key][0]+'. '+$('description').textContent
  view.show(scene,{keepAngle:keep,camera:angle})
}
function change(n,keep=true) {
  value=Math.max(key==='open'?-20:0,Math.min(limits[key],Math.round(n)))
  travel=0
  clear()
  const preserve=keep&&key==='open'&&!!view.camera()
  draw({keep:preserve})
  history.replaceState(null,'',cameraText(false))
}
function take(position) {
  travel=position
  clear()
  draw({keep:!!view.camera()})
  history.replaceState(null,'',cameraText(false))
}
function vector(text) {
  if(!text)return
  const v=text.split(',').map(Number)
  if(v.length===3&&v.every(Number.isFinite))return v
}
function route() {
  const [page,...parts]=location.hash.slice(1).split('&')
  if(page&&!keys.includes(page)&&links.some(a=>a.hasAttribute('aria-current')))return
  const params=new URLSearchParams(parts.join('&'))
  key=keys.includes(page)?page:'case'
  const at=Number(params.get('at'))
  value=params.has('at')&&Number.isInteger(at)&&at>=(key==='open'?-20:0)&&at<=limits[key]?at:defaults[key]
  const distance=Number(params.get('take'))
  travel=key==='reach'&&(value===1||value===2)&&Number.isInteger(distance)&&distance>=-40&&distance<=125?distance:0
  wide=key==='fit'&&params.get('width')==='62'
  let angle=vector(params.get('eye'))
  if(angle&&(Math.abs(angle[1])>1.571||angle[2]<.6||angle[2]>3))angle=null
  rear=key==='open'&&params.has('back')
  clear()
  for(const a of links) {
    if(a.hash==='#'+key)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  const [h,d,n]=descriptions[key]
  $('heading').textContent=h
  $('description').textContent=d
  $('note').textContent=n
  $('controls').hidden=key==='case'
  $('travel').hidden=key!=='open'
  $('angle').hidden=key!=='fit'
  $('items').hidden=key!=='reach'
  $('removal').hidden=key!=='reach'||(value!==1&&value!==2)
  $('liner').hidden=key!=='inside'
  const point=vector(params.get('mark'))
  if(point&&angle&&key!=='fit') {
    marker={point}
    msg.textContent='Marked at '+point.join(', ')+' mm in this view.'
  }
  draw({angle})
}
async function share() {
  const url=location.href.split('#')[0]+cameraText()
  const what=key==='fit'?$('hint').textContent:$('heading').textContent
  const label=marker&&!$('pin').hidden?' · '+(marker.part||'mark')+' at '+marker.point.join(', ')+' mm':''
  const text='Dental travel kit · '+what+label+'\n'+url
  history.replaceState(null,'',url)
  try {
    await navigator.clipboard.writeText(text)
    $('manual').hidden=true
    msg.textContent='View copied. Paste it into the conversation.'
  } catch {
    $('manual').value=text.replace('\n',' ')
    $('manual').hidden=false
    $('manual').select()
    msg.textContent='Copy the selected link to share this view.'
  }
}
function start(data) {
  build=scenes(unpack(data))
  view=viewer(canvas,poster,{onDraw:pointOnScreen})
  for(const [x,y] of jaws) {
    const rect=document.createElementNS('http://www.w3.org/2000/svg','rect')
    for(const [k,v] of Object.entries({x:x-3.225,y:y-2.08,width:6.45,height:4.16,fill:'#146067'}))rect.setAttribute(k,v)
    $('jaws').append(rect)
  }
  for(const n of document.querySelectorAll('[data-position]'))n.onclick=()=>change(+n.dataset.position)
  for(const n of document.querySelectorAll('[data-angle]'))n.onclick=()=>change(+n.dataset.angle)
  for(const n of document.querySelectorAll('[data-item]'))n.onclick=()=>change(+n.dataset.item)
  for(const n of document.querySelectorAll('[data-take]'))n.onclick=()=>take(+n.dataset.take)
  $('pickup').oninput=e=>take(+e.target.value)
  $('wide').onchange=e=>{wide=e.target.checked;change(value)}
  for(const link of document.querySelectorAll('.pickers a,.split a[href="#fit"]')){
    link.onclick=()=>document.querySelector('.product').scrollIntoView()
  }
  $('stroke').oninput=e=>change(+e.target.value)
  $('degrees').oninput=e=>change(+e.target.value)
  $('reverse').onclick=()=>{clear();rear=!rear;draw()}
  $('share').onclick=share
  $('minus').onclick=()=>view.magnify(1/1.26)
  $('plus').onclick=()=>view.magnify(1.26)
  $('reset').onclick=()=>{clear();rear=false;draw()}
  canvas.addEventListener('keydown',e=>{if(e.key==='Home')clear()})
  canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY]})
  canvas.addEventListener('pointerup',e=>{
    if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
    clear()
    marker=view.pick(e.clientX,e.clientY)
    if(marker){
      msg.textContent='Marked '+marker.part+' · '+marker.point.join(', ')+' mm'
      pointOnScreen()
    }
  })
  window.addEventListener('hashchange',route)
  $('steps').hidden=false
  $('share').hidden=false
  route()
}
// One section at x = 21.75. Rounded coordinates from spring.py, in mm.
// This comparison works independently of the 3D download.
const sections=[
  ['1.95 98.97L5.15 99.32V105.6L5.85 108H3.02L1.95 105.4',3.55,0,
    '2.21 mm of overlap','The line marks the edge to clear. Press the three ridges to move the spring to the right.'],
  ['5.096 98.883L8.311 99.062L8.648 105.331L9.42 108H6.72L5.442 105.304',6.9,0,
    '0.94 mm clear here','With a 6 N press before lifting, the spring moves clear of the catch. Now lift the hood.'],
  ['3.109 98.955L6.313 99.268L6.389 105.546L7.01 108H4.3L3.187 105.385',4.76,.60,
    'Still caught by 1.05 mm','With 2 N of pull already on the catch, the same 6 N press can leave it hooked. Ease the pull and press again.']
]
$('effort').hidden=false
const controls=document.querySelectorAll('[data-force]')
for(const ctl of controls)ctl.onclick=()=>{
  const i=+ctl.dataset.force
  for(const n of controls)highlight(n,n===ctl)
  const [outline,x,lift,gap,text]=sections[i]
  $('shoulder').setAttribute('d','M'+outline+'Z')
  $('keeper').setAttribute('transform','translate(0 '+lift+')')
  $('leader').setAttribute('d','M'+x+' -102.5H11.7')
  $('tip').setAttribute('cx',x)
  $('bearing').setAttribute('d',['M1.95 98.97L4.16 99.21','M4.16 98.88H5.096','M3.109 98.955L4.16 99.06'][i])
  $('bearing').setAttribute('stroke',i===1?'#00865f':'#ae4e17')
  $('distance').textContent=gap
  $('outcome').textContent=text
}

fetch(new URL('dental-cup.json',import.meta.url)).then(r=>{
  if(!r.ok)throw Error('Missing viewing mesh')
  return r.json()
}).then(start).catch(()=>{
  for(const id of ['steps','share','controls','plan','tools'])$(id).hidden=true
  canvas.hidden=true
  poster.hidden=false
  msg.textContent='Showing stills. The opening sequence and study notes are below.'
})
