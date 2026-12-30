import {grip,handle} from './lookout-hold.mjs'
import {linkView} from './view-link.mjs'

const $=id=>document.getElementById(id)
const slider=$('stroke'),run=$('run')
let at=0,active=false,side=false,close=false,arms=false,view,pose,playing=false,request
const clamp=value=>Math.max(0,Math.min(grip.end,Math.round(Number(value)||0)))
const params=()=>[active?'pinch':'ready',new URLSearchParams({
  ...(at?{at}:{}),...(side?{side:1}:{}),...(close?{close:1}:{}),...(arms?{arms:1}:{})
})]

function stop(){
  if(playing){
    cancelAnimationFrame(request)
    playing=false
    view.replace()
  }
  run.textContent=at===grip.end?'Replay':at?'Resume':'Play'
}

function paint(camera,keep=true){
  const scene=pose(at,{side,close,arms})
  if(!active){
    scene.parts=scene.parts.slice(0,2)
    scene.focus={target:[0,0,35],span:107,aspect:1.04}
    scene.eye=[-.64,-1,.28]
    scene.alt='Lookout stands on the table with the brush folded.'
  }
  const value=+(scene.angle.toFixed(1))+'°'+(scene.distance?' · '+(+scene.distance.toFixed(1))+' mm out':'')
  $('position').value=at<grip.acquire?'Approach':at>grip.release?'Release':value
  $('cue').textContent=scene.text
  for(const [key,flag] of [['side',side],['rear',close],['arms',arms]]){
    $(key).setAttribute('aria-pressed',String(flag))
  }
  slider.value=at
  slider.setAttribute('aria-valuetext',at+' of '+grip.end+'. '+scene.text)
  run.textContent=playing?'Pause':at===grip.end?'Replay':at?'Resume':'Play'
  view.show(scene,camera,keep,true)
}

function open(){
  const [key,...other]=location.hash.slice(1).split('&')
  stop()
  const p=new URLSearchParams(other.join('&'))
  active=key==='pinch'
  if(active)$('begin').setAttribute('aria-current','step')
  else $('begin').removeAttribute('aria-current')
  $('controls').hidden=!active
  at=active?clamp(p.get('at')):0
  side=active&&p.get('side')==='1'
  arms=active&&p.get('arms')==='1'
  close=active&&!arms&&p.get('close')==='1'
  paint(p,false)
}

function select(value,keep=true){
  stop()
  at=clamp(value)
  paint(null,keep)
  view.replace()
}

function play(){
  if(playing){stop();return}
  if(at===grip.end)at=0
  playing=true
  paint()
  let tick=performance.now()
  function advance(now){
    if(!playing)return
    if(now-tick>=120){
      at++
      tick=now
      paint()
    }
    if(at===grip.end)stop()
    else request=requestAnimationFrame(advance)
  }
  request=requestAnimationFrame(advance)
}

async function start(){
  const load=async file=>{
    const response=await fetch(new URL(file,import.meta.url))
    if(!response.ok)throw Error('Could not load '+file)
    return response.json()
  }
  pose=handle(...await Promise.all([load('lookout-grip.json'),load('lookout-hands.json')]))
  view=linkView({name:document.title,fragment:params,ready:stop,
    caption:()=>active?'Gesture '+at+' · '+$('position').value:'Ready',
    reset(){side=arms=close=false;select(at,false)}})
  $('share').hidden=false
  $('hint').textContent='Drag to turn · Pinch to zoom'
  $('side').onclick=()=>{side=!side;select(at,false)}
  $('rear').onclick=()=>{close=!close;arms=false;select(at,false)}
  $('arms').onclick=()=>{arms=!arms;close=false;select(at,false)}
  for(const b of document.querySelectorAll('button[data-at]'))b.onclick=()=>select(b.dataset.at)
  for(const event of ['pointerdown','keydown'])document.addEventListener(event,e=>{
    if(e.target!==run)stop()
  },true)
  slider.oninput=()=>select(slider.value)
  run.onclick=play
  open()
  addEventListener('hashchange',open)
}
start().catch(e=>{
  console.error(e)
  $('hint').textContent='The moving model could not open. See the reference actions below.'
})
