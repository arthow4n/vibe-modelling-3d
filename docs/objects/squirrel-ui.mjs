import {squirrel} from './squirrel.mjs'
import {linkView} from './view-link.mjs'

const $=id=>document.getElementById(id)
const action={
  swing:{name:'Swing',play:'Play swing',ticks:['Right','Centre','Left'],
    cues:['Brace the body. Turn the tail gently from side to side. Stop when the lug meets the end of its track.']},
  remove:{name:'Take off',play:'Play removal',ticks:['Centre','Stop','Lift','Slot','Off'],cues:[
    'Turn counterclockwise to the squirrel’s left stop. Keep the tail seated.',
    'Hold it at the stop. Lift the tail 2.6 mm so the lug clears the end of the track.',
    'Keep the gap open and turn another 50° counterclockwise. The curl points to the squirrel’s left.',
    'Lift straight up. Keep hold of both pieces until the post clears.',
    'The tail is free. Set it down on its flat end or choose Put back.']},
  refit:{name:'Put back',play:'Play refit',ticks:['Off','Slot','Turn','Seat','Centre'],cues:[
    'Point the curl to the squirrel’s left. Match the wide slot underneath to the rear lug and lower the tail.',
    'Keep the 2.6 mm gap open. Turn clockwise about 54° until you feel the tail start to drop.',
    'Let it drop to the flat seat. There is no need to snap it into place.',
    'Turn the curl towards the nose. The ledge now catches under the lug.',
    'Check the catch with a gentle lift at centre. Expect a little play. Pick the squirrel up by its body.']}
}
const slider=$('move'),play=$('play')
let mode='swing',at=0,detail=false,plain=false,frame,model,guide,paused
function fragment(){
  const p=new URLSearchParams()
  if(at)p.set('at',String(at))
  if(detail)p.set('detail','1')
  if(plain)p.set('plain','1')
  return [mode,p]
}
function caption(){return action[mode].name+' · '+$('position').value+(detail?' · At the post':'')}

function stop(updateLink=true){
  if(frame){
    cancelAnimationFrame(frame)
    frame=null
    if(updateLink)guide.replace()
  }
  play.textContent=action[mode].play
}

function draw({params,keep=true}={}){
  slider.value=at
  const {scene,angle,lift,root,section}=model(mode,at,detail,plain)
  const turn=Number(Math.abs(angle).toFixed(2))+'°'+(angle>0?' left':angle<0?' right':'')
  const pos=turn+(mode==='swing'?'':' · '+Number(lift.toFixed(1))+' mm up')
  $('position').value=pos
  slider.setAttribute('aria-valuetext',pos)
  $('cue').textContent=action[mode].cues[mode==='swing'?0:Math.floor(at)]
  $('root').setAttribute('d',root)
  $('socket').setAttribute('d',section)
  $('socket').setAttribute('transform','translate(0 '+lift+')')
  $('window').querySelector('svg').setAttribute('viewBox',[-13,-24-lift,26,28+lift].join(' '))
  $('detail').setAttribute('aria-pressed',String(detail))
  $('detail').textContent=detail?'Whole squirrel':'At the post'
  $('colour').checked=plain
  guide.show(scene,params,keep)
}

function change(n){
  stop()
  paused=null
  at=n
  draw()
  guide.replace()
}

function open(){
  // History navigation can replace the current action while it plays.
  stop(false)
  const [name,...rest]=location.hash.slice(1).split('&')
  const known=Object.hasOwn(action,name)
  if(name&&!known&&!document.querySelector('canvas').hidden)return
  paused=null
  mode=known?name:'swing'
  const params=new URLSearchParams(rest.join('&'))
  detail=params.get('detail')==='1'
  plain=params.get('plain')==='1'
  document.querySelectorAll('.guide nav a').forEach(a=>{
    if(a.hash==='#'+mode)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  })
  const {name:label,ticks}=action[mode]
  const swing=mode==='swing'
  slider.min=swing?-40:0
  slider.max=swing?40:4
  slider.step=swing?1:.01
  const n=Number(params.get('at'))
  at=Number.isFinite(n)?Math.max(+slider.min,Math.min(+slider.max,n)):0
  $('action').textContent=label
  play.textContent=action[mode].play
  $('ticks').replaceChildren(...ticks.map((title,i)=>{
    const b=document.createElement('button')
    b.textContent=title
    b.onclick=()=>change(swing?(i-1)*40:i)
    return b
  }))
  draw({params,keep:false})
}

function animate(){
  if(frame){stop();return}
  const turns=mode==='swing'
  const path=paused?.path??(turns?(at===-40?[-40,40,0]:[at,-40,40,0]):[0,1,2,3,4])
  const from=paused?.t??(turns||at===4?0:at)
  const begin=performance.now()
  const duration=turns?1650:2480
  play.textContent='Pause'
  function tick(time){
    const t=from+Math.max(0,time-begin)/duration
    paused={path,t}
    const i=Math.min(path.length-2,Math.floor(t))
    const f=Math.min(1,(t-i)/.81)
    const u=f*f*(3-2*f)
    at=Number((path[i]+u*(path[i+1]-path[i])).toFixed(turns?0:2))
    draw()
    if(t>=path.length-1){paused=null;stop();return}
    frame=requestAnimationFrame(tick)
  }
  frame=requestAnimationFrame(tick)
}

async function start(){
  const response=await fetch(new URL('./squirrel.json',import.meta.url))
  if(!response.ok)throw Error('Mesh request failed')
  model=squirrel(await response.json())
  guide=linkView({name:document.title,fragment,caption,reset(){stop();draw({keep:false});guide.replace()},ready:stop})
  slider.oninput=()=>change(+slider.value)
  $('colour').onchange=e=>{stop();plain=e.target.checked;draw();guide.replace()}
  $('detail').onclick=()=>{stop();detail=!detail;draw({keep:false});guide.replace()}
  for(const event of ['pointerdown','keydown'])document.addEventListener(event,e=>{
    if(e.target!==play)stop()
  },true)
  play.onclick=animate
  $('share').hidden=$('controls').hidden=document.querySelector('.guide nav').hidden=false
  open()
  $('hint').textContent='Drag to turn · Pinch to zoom'
  addEventListener('hashchange',open)
  document.querySelectorAll('#evidence a').forEach(link=>{
    link.addEventListener('click',()=>document.querySelector('.product').scrollIntoView())
  })
}
start().catch(error=>{
  console.error(error)
  $('hint').textContent='3D is unavailable. See the fitting sequence below.'
  $('share').hidden=$('controls').hidden=document.querySelector('.guide nav').hidden=true
  $('poster').hidden=false
})
