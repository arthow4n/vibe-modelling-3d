import {viewer} from './orbit.mjs'
import {unpack,scenes,stroke,passage,jaws} from './dental-cup.mjs'

const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),poster=$('poster')
const links=Array.from($('steps').querySelectorAll('a'))
const keys=links.map(a=>a.hash.slice(1))
const defaults={case:0,open:0,reach:0,fit:127,inside:0}
const limits={case:0,open:100,reach:3,fit:180,inside:1}
const descriptions={
  case:[$('heading').textContent,$('description').textContent,$('note').textContent],
  open:['Press first, then lift',
    'Press the three lines with your thumb. Keep hold of both halves as the hood slides past the catch. Lift until you can see the bristles.',
    'Illustrated motion with one reference pair of hands. The press travels about 1.4 mm in a beam estimate. The lift and the poses are prescribed.'],
  reach:['Take either item',
    'Take the brush above the switch, or pinch the broad end of the tube. Set the hood on its flat end. Both items stay within reach while the cup stands open.',
    'The brush and full tube are approximate. A very short or rolled-up tube will sit deeper.'],
  fit:['Angle the flat seal',
    'Look down through the hood. Turn the 55 mm seal past the handle and the four dark catches. The outlined dot follows the tightest spot.',
    'The circle shows where the cap sits below. This checks only the straight seal passing the mouth with both items centred in their seats.'],
  inside:['Soft where the load lands',
    'The high sleeve supports the handle. Six flexible fingers cup the closed cap so it has less room to slide toward the head.',
    'The shell is hidden. The seat is shown relaxed, with 0.45 mm of intended flex per side for a round 30 mm cap. Grip on a real cap is unknown.']
}

let view,build,key='case',value=0,marker=null,rear=false,down=null
const msg=$('message')
function cameraText() {
  const params=new URLSearchParams()
  if(value!==defaults[key])params.set('at',value)
  if(key!=='fit') {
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
  const result=passage(value)
  const {gap,at,limit,corners}=result
  const stop=gap<-.03,close=gap<1
  const tone=stop?'#b73d22':close?'#926213':'#106051'
  $('seal').setAttribute('points',corners.map(p=>[p[0],p[1]].join(',')).join(' '))
  $('seal').setAttribute('fill',stop?'#ff957e':'#ffb762')
  $('seal').setAttribute('stroke',tone)
  $('near').setAttribute('cx',at[0])
  $('near').setAttribute('cy',at[1])
  $('near').setAttribute('stroke',tone)
  $('reading').textContent=value+'°'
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
  const scene=build(key,value)
  if(key==='open') {
    const {press,lift}=stroke(value)
    $('stroke').value=value
    $('lift').textContent=value<=12?(press*1.43).toFixed(1)+' mm press':Math.round(lift)+' mm lift'
    $('heading').textContent=value<12?'Press first, then lift':value<36?'Keep the button in':value<98?'Lift past the brush':'Both items stay in the cup'
    $('description').textContent=value<12?descriptions.open[1]:value<36?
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
  value=Math.max(0,Math.min(limits[key],Math.round(n)))
  clear()
  const preserve=keep&&key==='open'&&!!view.camera()
  draw({keep:preserve})
  history.replaceState(null,'','#'+key+(value===defaults[key]?'':'&at='+value))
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
  value=params.has('at')&&Number.isInteger(at)&&at>=0&&at<=limits[key]?at:defaults[key]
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
fetch(new URL('dental-cup.json',import.meta.url)).then(r=>{
  if(!r.ok)throw Error('Missing viewing mesh')
  return r.json()
}).then(start).catch(()=>{
  for(const id of ['steps','share','controls','plan','tools'])$(id).hidden=true
  canvas.hidden=true
  poster.hidden=false
  msg.textContent='Showing stills. The opening sequence and study notes are below.'
})
