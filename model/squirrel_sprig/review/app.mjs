import {lastPaint} from '../../../docs/objects/orbit.mjs'
import {linkView,viewHash} from '../../../docs/objects/view-link.mjs'
import {pose,steps,atTime,duration,cameras} from './model.mjs'

const $=id=>document.getElementById(id)
const json=id=>JSON.parse($(id).textContent)
const model=json('cad'), art=json('art')
const $all=selector=>Array.from(document.querySelectorAll(selector))
const branch=location.hostname==='arthow4n.github.io'?'master':'codex/squirrel-sculpture-rethink-20261231'
const repo='https://github.com/arthow4n/vibe-modelling-3d/blob/'+branch+'/'
for(const link of $all('[data-doc]'))link.href=repo+'model/squirrel_sprig/'+link.dataset.doc
const offline=location.protocol==='file:'||location.search==='?portable'
if(offline) {
  const guide=URL.createObjectURL(new Blob([json('guide')],{type:'text/html;charset=UTF-8'}))
  for(const name of ['build','inspect'])$(name).href=guide+$(name).hash
  $('download').href=guide
  $('download').download='squirrel-sprig-89c125090a7f.html'
  $('download').hidden=false
}
const boards={
  final:['Sprig · final','The eye sits inside the brow. The short taper at the hip leaves the back clear. From straight ahead the tall brush nearly disappears behind the head.'],
  sprig:['Sprig','A listening head, open throat and wrists held at different heights. The sliver of air behind the ear survives the turn.'],
  eddy:['Eddy','The long diagonal balances well on four feet. From the front the table swallows the nose and the far brow bulges.'],
  drink:['Drink','Strong diagonal in profile. The low eyes and tail stack on one line as the figure turns towards you.'],
  kernel:['Kernel','The haunches carry the weight. The seed disappears into the mouth and there is little room to bend.'],
  updraft:['Updraft','Clear lifted chest, but an overlong throat. The bottom of the brush nearly touches the table.'],
  turning:['Turning','A small gap separates nose and tip in profile. The curl masks the head from the end.'],
  rill:['Rill','The cheek is easier to see at the water. A narrow muzzle and tall ears suggest a hare.'],
  sentry:['Sentry','The paws lift clear of the belly. A dimple for an eye loses its gaze from the front.'],
  dawn:['Dawn','The tip clears the face. The narrow eyes and triangle of chest make the animal look like a sitting fox.']
}
for(const select of [$('left'),$('right')])for(const [id,[name]] of Object.entries(boards))
  select.add(new Option(name,id))
let angle=0
function compare(change=false) {
  for(const [which,position] of [['left','A'],['right','B']]) {
    const key=$(which).value, [name,reason]=boards[key]
    $('name'+position).textContent=name
    $('reason'+position).textContent=reason
    $('image'+position).src=art[key]
    $('image'+position).alt=name+' in clay, '+['side','front','three-quarter'][angle]
  }
  $('compare').style.setProperty('--offset',String(-100*angle/3)+'%')
  for(const b of $all('[data-angle]'))b.setAttribute('aria-pressed',String(Number(b.dataset.angle)===angle))
  if(change)history.replaceState(null,'','#compare&left='+$('left').value+'&right='+$('right').value+'&angle='+angle)
}
for(const b of $all('[data-angle]'))b.onclick=()=>{angle=Number(b.dataset.angle);compare(true)}
for(const el of [$('left'),$('right')])el.onchange=()=>compare(true)
$('left').value='final';$('right').value='eddy'
compare()

const canvas=document.querySelector('canvas')
let s=steps[0],at=0,look='three',playing=false,one=false,now=0
function fragment() {
  const params=new URLSearchParams({at:String(Number((at*100).toFixed(3))),look})
  if($('contrast').checked)params.set('colour','1')
  return [s.id,params]
}

const speedKey='arthow4n/vibe-modelling-3d:assembly-speed:v1'
const speeds=['0.5','1','1.25','1.5','2','3','4','6','8']
for(const value of speeds)$('speed').add(new Option(value+'×',value))
function speedFromSettings(){
  let stored
  try{stored=localStorage.getItem(speedKey)}catch{}
  $('speed').value=speeds.includes(stored)?stored:'1'
}
speedFromSettings()
window.addEventListener('storage',e=>{if(!e.key||e.key===speedKey)speedFromSettings()})
$('speed').onchange=()=>{try{localStorage.setItem(speedKey,$('speed').value)}catch{}}
let paused,elapsed=0
function stop(update=true,remember=false) {
  const running=playing
  paused=remember&&running?{one,elapsed}:undefined
  playing=false
  cancelAnimationFrame(now)
  $('play').textContent='How to use'
  $('single').textContent='Play this step'
  if(paused)$(one?'single':'play').textContent='Resume'
  if(update&&running)stage.replace()
}

function caption(){
  return s.title+' · '+$('measure').textContent+' · '+s.limit
}
function reset(){
  stop()
  look=s.slide?'wide':'three'
  paint()
}
const stage=linkView({name:'Sprig',fragment,caption,reset,ready:stop})
// The standard hosted copy link includes its origin. A downloaded review
// can share the same camera fragment without disclosing a local filename.
if(offline)$('share').onclick=async()=>{
  stop()
  const camera=lastPaint(canvas).angle.map(v=>Number(v.toFixed(5)))
  const coords=$('message').textContent.match(/([-0-9.]+), ([-0-9.]+), ([-0-9.]+) mm$/)
  const previous=new URLSearchParams(location.hash.slice(1)).get('mark')
  const point=coords?coords.slice(1).map(Number):previous?.split(',').map(Number)
  const mark=!$('pin').hidden&&point?{point}:null
  const hash=viewHash(fragment(),{camera:()=>camera,marker:()=>mark})
  history.replaceState(null,'',hash)
  const text='Sprig · '+caption()+'\n'+'squirrel-sprig.html'+hash
  try{
    await navigator.clipboard.writeText(text)
    $('manual').hidden=true
    $('message').textContent='Pose copied. Use it with this downloaded review.'
  }catch{
    $('manual').value=text.replace('\n',' ')
    $('manual').hidden=false
    $('manual').select()
    $('message').textContent='Copy the selected pose to share it.'
  }
}
// A soft ground shadow under the feet. This decoration is outside the CAD
// canvas so it is never picked, measured or saved as part of the geometry.
let focus
canvas.addEventListener('orbitpaint',()=>{
  const [a,t,z,dx=0,dy=0]=lastPaint(canvas).angle
  const shadow=$('shade')
  shadow.hidden=t<=0
  if(shadow.hidden)return
  const w=canvas.clientWidth,h=canvas.clientHeight,r=Math.min(w,h)
  const k=w*z/(focus.span*Math.max(1,w/h/focus.aspect))
  const [x,y,height]=focus.target
  const u=(-4-x)*Math.cos(a)-y*Math.sin(a)
  const v=((4+x)*Math.sin(a)-y*Math.cos(a))*Math.sin(t)-height*Math.cos(t)
  shadow.style.left=w/2+k*u+dx*r+'px'
  shadow.style.top=h/2-k*v+dy*r+'px'
  shadow.style.width=k*75+'px'
  shadow.style.height=k*59*Math.max(.11,Math.sin(t))+'px'
})
function paint(params,keep=false) {
  const value=s.from+(s.to-s.from)*(s.slide?at:at*at*(3-2*at))
  $('stepLabel').textContent='Use   /   '+String(steps.indexOf(s)+1).padStart(2,'0')+' of 05'
  $('action').textContent=s.title
  $('description').textContent=s.text
  $('caution').textContent=s.limit
  $('stroke').value=String(Math.round(at*1000))
  $('strokeName').textContent=s.slide?'From the seat':'From upright'
  $('measure').textContent=s.slide?value.toFixed(1)+' mm':Math.abs(value)<.005?'At rest':
    (Math.abs(value)*(value>0?7:9)).toFixed(1)+'° '+(value>0?'in':'out')
  $('stroke').setAttribute('aria-valuetext',$('measure').textContent)
  for(const b of $all('[data-step]'))b.setAttribute('aria-pressed',String(b.dataset.step===s.id))
  const active=look==='wide'?'three':look
  for(const b of $all('[data-look]'))b.setAttribute('aria-pressed',String(b.dataset.look===active))
  const scene=pose(model,s,at,look,$('contrast').checked)
  focus=scene.focus
  stage.show(scene,params,keep,playing)
  if(!params&&!playing)stage.replace()
}

function play(justThis) {
  if(playing) {
    const same=one===justThis
    stop(true,same)
    if(same)return
  }
  const from=paused?.one===justThis?paused.elapsed:0
  stop()
  one=justThis
  playing=true
  const fixed=one?s.id:null
  const seconds=one?s.seconds:duration
  const button=one?$('single'):$('play')
  button.textContent='Pause'
  let clock=performance.now(),last
  elapsed=from
  function tick(time) {
    if(!playing)return
    const t=Math.min(seconds,elapsed+Math.max(0,time-clock)*Number($('speed').value)/1000)
    clock=time
    elapsed=t
    const sample=atTime(t,fixed)
    s=sample.s;at=sample.at
    if(last!==s){
      if(!one)look=s.slide?'wide':'three'
      last=s
    }
    paint()
    if(t>=seconds){stop();return}
    now=requestAnimationFrame(tick)
  }
  tick(clock)
}
for(const step of steps){
  const button=document.createElement('button')
  button.dataset.step=step.id
  button.textContent=step.name
  button.onclick=()=>{
    stop()
    s=step;at=1;look=s.slide?'wide':'three'
    paint()
  }
  $('steps').append(button)
}
for(const b of $all('[data-look]'))b.onclick=()=>{stop();look=s.slide&&b.dataset.look==='three'?'wide':b.dataset.look;paint()}
$('contrast').onchange=()=>{stop();paint(null,true)}
$('stroke').oninput=()=>{stop();at=Number($('stroke').value)/1000;paint(null,true)}
$('play').onclick=()=>play(false)
$('single').onclick=()=>play(true)
for(const name of ['pointerdown','wheel','keydown'])canvas.addEventListener(name,stop,{capture:true})
$('tools').addEventListener('pointerdown',stop,true)

function route(first=false){
  stop(false)
  const [name,...fields]=location.hash.slice(1).split('&')
  const params=new URLSearchParams(fields.join('&'))
  if(['evidence','compare','detail'].includes(name)){
    if(first)paint(new URLSearchParams())
    if(name==='compare'){
      for(const field of ['left','right'])if(Object.hasOwn(boards,params.get(field)))$(field).value=params.get(field)
      angle=[0,1,2].includes(Number(params.get('angle')))?Number(params.get('angle')):0
      compare()
    }
    requestAnimationFrame(()=>$(name).scrollIntoView())
    return
  }
  s=steps.find(x=>x.id===name)||steps[0]
  at=params.has('at')?Math.max(0,Math.min(1,(Number(params.get('at'))||0)/100)):0
  $('contrast').checked=params.get('colour')==='1'
  look=Object.hasOwn(cameras,params.get('look'))?params.get('look'):s.slide?'wide':'three'
  paint(params)
  if(!first)window.scrollTo(0,0)
  if(params.get('play')==='use'&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
    play(params.get('action')===s.id)
}
// The user may scroll down and choose the very same pose again.
for(const a of $all('a[href^="#"]'))a.addEventListener('click',()=>{
  if(a.hash===location.hash)route(false)
})
window.addEventListener('hashchange',()=>route(false))
route(true)

// The worker has the same step timing, surface coordinates and deformations.
const workerURL=URL.createObjectURL(new Blob([json('worker')],{type:'text/javascript'}))
let job,file
$('video').onclick=()=>{
  stop()
  $('oneMovie').textContent=s.name+' only'
  $('rate').textContent=$('speed').value+'×'
  $('movie').showModal()
}
function done(message){
  $('progress').textContent=message
  $('allMovie').disabled=$('oneMovie').disabled=false
  job?.terminate()
  job=undefined
}
function record(one){
  if(file)URL.revokeObjectURL(file)
  $('save').hidden=true
  $('allMovie').disabled=$('oneMovie').disabled=true
  $('progress').textContent='Preparing frames…'
  try{
    job=new Worker(workerURL)
    job.onmessage=e=>{
      if(e.data.error)return done(e.data.error)
      if(e.data.file){
        file=URL.createObjectURL(e.data.file)
        $('save').href=file
        $('save').download='sprig-'+(one||'use')+'.mp4'
        $('save').hidden=false
        return done('The video is ready.')
      }
      $('progress').textContent='Encoding '+e.data.percent+'%'
    }
    job.onerror=()=>done('Video needs a browser with H.264 WebCodecs support.')
    job.postMessage({model,one,contrast:$('contrast').checked,rate:Number($('speed').value)})
  }catch{done('The video worker could not start in this browser.')}
}
$('allMovie').onclick=()=>record(null)
$('oneMovie').onclick=()=>record(s.id)
$('movie').onclose=()=>{if(job)done('Video cancelled.')}
