import {placement} from './lookout.mjs'
import {lookoutReview} from './lookout.mjs'
import {guides} from './use-guides.mjs'
import {sequence} from './use-sequence.mjs'
import {usePlayer} from './use-player.mjs'
import {linkView} from './view-link.mjs'

const $=id=>document.getElementById(id)
const slider=$('move'), play=$('play')
const steps={
  lift:{max:28,title:'Lift',ticks:[['Folded',0],['Release',12],['Raised',28]]},
  remove:{max:2,title:'Take off',ticks:[['Folded',0],['Release',1],['Loose',2]]},
  refit:{max:2,title:'Put back',ticks:[['Loose',0],['Seated',1],['Folded',2]]},
  off:{max:0,title:'Body alone',ticks:[]}
}
const choices=[...document.querySelectorAll('[data-look]')]
let page='lift',at=0,look='portrait',plain=false,source,guide,view,request,elapsed

function fragment(){
  const p=new URLSearchParams()
  if(at)p.set('at',at)
  if(look!=='portrait')p.set('look',look)
  if(plain)p.set('plain',1)
  return [page,p]
}

function stop(record=true){
  if(request){
    cancelAnimationFrame(request)
    request=null
    if(record)view.replace()
  }
  play.textContent=elapsed?'Resume':'Replay'
}

function paint(params,keep=true,cue){
  const scene=source.pose({page,at,look,plain:+plain})
  const {angle,distance,shift}=placement(source.data,page,at)
  const {pivot,arc,incline}=source.data
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('position').value=scene.value
  $('cue').textContent=cue||({
    lift:'Brace the shoulders. Pinch the sides of the brush and rock it up and back. Keep the root seated.',
    remove:at<1?'Rock up to 12°, just short of halfway. The two flats inside the hips now line up with the slot.':
      at<2?'Hold that angle. Lift up and back, 21° from vertical. Return to 12° if it catches.':
      'The brush is free. Keep hold of both parts or put the brush down on its heel.',
    refit:at<1?'Point the tip towards the ears. Slide down towards the nose without turning.':
      at<2?'Feel the flats enter the eye. Rock towards the head. Nothing needs to snap.':
      'Let it rest. Check the two stops gently. Always carry by the body.',
    off:'The side stays rounded. Turn to the back to see the narrow opening and the two short pivots.'
  })[page]
  const x=shift[0]-pivot[0],z=shift[2]-pivot[2]
  $('socket').setAttribute('transform','translate('+x+' '+z+') rotate('+(arc-angle)+')')
  $('socket').style.display=page==='off'?'none':''
  $('window').querySelector('svg').setAttribute('viewBox',[-13,-15-z,28+x,26+z].join(' '))
  $('axis').setAttribute('transform','rotate('+incline+')')
  $('axis').style.display=page==='off'||Math.abs(angle-source.data.release)>.5?'none':''
  $('sectionLabel').textContent=page==='off'?'Inside the hip':
    distance>0?'Along the slot':Math.abs(angle-source.data.release)<.5?'Flats aligned':'Through one pivot'
  $('sectionCue').textContent=page==='off'?'The two pivots end inside the recess.':
    distance>0?'Keep the opening on the dotted line.':
    Math.abs(angle-source.data.release)<.5?'Only lift here when taking it apart.':
    'The slot moves across the fixed flat as the tail rocks.'
  $('plain').checked=plain
  for(const button of choices)button.setAttribute('aria-pressed',String(look===button.dataset.look))
  view.show(scene,params,keep,Boolean(request))
}

function choose(value,keep=true){
  elapsed=0
  stop(false)
  at=value
  paint(null,keep)
  view.replace()
}

function open(){
  const [key,...other]=location.hash.slice(1).split('&')
  if(key&&!Object.hasOwn(steps,key)&&!document.querySelector('canvas').hidden)return
  elapsed=0
  stop(false)
  page=Object.hasOwn(steps,key)?key:'lift'
  const params=new URLSearchParams(other.join('&'))
  look=choices.some(b=>b.dataset.look===params.get('look'))?params.get('look'):'portrait'
  plain=params.get('plain')==='1'
  const step=steps[page]
  at=Math.min(step.max,Math.max(0,+params.get('at')||0))
  slider.max=step.max
  $('action').textContent=step.title
  $('motion').hidden=play.hidden=page==='off'
  $('putBack').hidden=page!=='off'
  document.querySelectorAll('.guide nav a').forEach(a=>{
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  })
  $('ticks').replaceChildren(...step.ticks.map(([name,value])=>{
    const button=document.createElement('button')
    button.textContent=name
    button.onclick=()=>choose(value)
    return button
  }))
  paint(params,false)
}

function replay(){
  if(request){stop();return}
  // The scrubbable guide and manual replay share one sequence of poses.
  const plan=sequence(guide,page),start=performance.now()-1000*(elapsed||0)
  play.textContent='Pause'
  function tick(now){
    elapsed=Math.max(0,(now-start)/1000)
    const frame=plan.sample(elapsed)
    at=frame.at
    paint(null,true,frame.caption)
    if(elapsed>=plan.duration){elapsed=0;stop();paint();return}
    request=requestAnimationFrame(tick)
  }
  request=requestAnimationFrame(tick)
}

async function start(){
  const response=await fetch(new URL('./lookout.json',import.meta.url))
  if(!response.ok)throw Error('Could not load the Lookout mesh')
  source=lookoutReview(await response.json())
  guide=guides(source)[0]
  $('root').setAttribute('d',source.bodySlice)
  $('socket').setAttribute('d',source.tailSlice)
  view=linkView({name:document.title,fragment,
    caption:()=>steps[page].title+' · '+$('position').value,usage:()=>source,usePlayer,
    reset(){look='portrait';choose(at,false)},ready:()=>stop()})
  for(const b of choices)b.onclick=()=>{look=b.dataset.look;choose(at,false)}
  slider.oninput=()=>choose(+slider.value)
  $('plain').onchange=e=>{plain=e.target.checked;choose(at)}
  play.onclick=replay
  for(const event of ['pointerdown','keydown'])document.addEventListener(event,e=>{
    if(e.target!==play)stop()
  },true)
  $('controls').hidden=$('share').hidden=$('looks').hidden=document.querySelector('.guide nav').hidden=false
  open()
  $('hint').textContent='Drag to turn · Pinch to zoom'
  addEventListener('hashchange',open)
  for(const a of document.querySelectorAll('#evidence a[href^="#"], #hips a[href^="#"]')){
    a.addEventListener('click',()=>document.querySelector('.product').scrollIntoView())
  }
}
start().catch(error=>{
  console.error(error)
  $('hint').textContent='3D is unavailable. See the filmed rise and the print notes below.'
  $('poster').hidden=false
})
