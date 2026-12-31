import {links} from './flick.mjs'
import {brambleReview,flexReview} from './lookout-flex.mjs'
import {sequence} from './use-sequence.mjs'
import {usePlayer} from './use-player.mjs'
import {linkView} from './view-link.mjs'

const bramble=document.body.dataset.model==='bramble'
const $=id=>document.getElementById(id)
const slider=$('move'),play=$('play')
const steps={
  flick:{title:'Flick',max:20,ticks:[['Rest',0],['Rise',6],['Hook',8],['Up',13],['Settle',20]]},
  bend:{title:'Bend',max:0},
  remove:{title:'Take off',max:3,ticks:[['Seated',0],['Open',1],['Align',2],['Loose',3]]},
  refit:{title:'Put back',max:3,ticks:[['Loose',0],['Align',1],['Seat',2],['Fold',3]]},
  off:{title:'Body alone',max:0}
}
const choices=[...document.querySelectorAll('[data-look]')]
let page='flick',at=0,look='portrait',plain=false,bends,source,view,request,elapsed

function fragment(){
  const p=new URLSearchParams()
  if(at)p.set('at',at)
  if(page==='bend')p.set('bends',bends.join(','))
  if(look!=='portrait')p.set('look',look)
  if(plain)p.set('plain',1)
  return [page,p]
}

function pause(){
  if(request){
    cancelAnimationFrame(request)
    request=null
    view.replace()
  }
  play.textContent=elapsed?'Resume':'Replay'
}

function paint(params,keep=true,cue){
  const scene=source.pose({page,at,look,plain:+plain,bends})
  const {dx,dz,angles,angle,draw}=scene
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('position').value=scene.value
  $('cue').textContent=cue||({
    flick:at<=2?'Hold the stem. Lift the brush a little above the ears.':
      at<7?'Guide the first two bends up. Watch the lower curve stay near the hips.':
      at<=12?'Ease the first bend back as the tip turns down. Keep fingers clear of the seams.':
      at<=16?'Open the curl and fold the tip again. The squirrel also turns slightly.':
      'Guide it back by hand. This reset is separate from the filmed movement.',
    bend:'Each slider moves a real joint. Steady the next piece when you turn one. Stop if it catches.',
    remove:at<1?'Open all three bends to the print pose. Keep the end clear of the ears.':
      at<2?'Brace the shoulders. Hold the stem below the first ring and rock it 21° towards the ears.':
      at<3?'Follow the slot up and back, 21° from vertical. Keep hold of both pieces.':
      'Rest the loose brush on its flatter side.',
    refit:at<1?'Hold the open brush by its stem. Follow both flats down and towards the nose.':
      at<2?'Keep the pivots inside the eye. Rock the stem back to its seat. Stop on contact.':
      at<3?'Steady the stem and guide the three joints over the back.':
      'Carry by the body. Check that the stem stays seated when the brush rises.',
    off:'Both pivots are recessed between the hips. Turn the body to see the opening.'
  })[page]
  const compare=page==='flick'&&at<=16
  $('follow').hidden=!compare
  $('window').hidden=page==='bend'||page==='flick'
  if(compare){
    const frame=1070+Math.round(at)
    $('followImage').src='../images/flick/field-'+frame+'.jpg'
    $('followLabel').textContent='Film · '+(frame/25).toFixed(2)+' s'
    $('turns').textContent=angles.map(n=>Math.round(n)+'°').join(' / ')
  }
  if(page==='bend'){
    links.forEach((key,i)=>{
      $(key).value=angles[i]
      $(key+'Value').value=angles[i]+'°'
    })
  }
  const [x,,z]=source.data.pivot
  $('socket').setAttribute('transform',`translate(${dx} ${dz}) rotate(${angle} ${x} ${z})`)
  $('socket').style.display=page==='off'?'none':''
  $('window').querySelector('svg').setAttribute('viewBox',[13,-27-dz,22+dx,19+dz].join(' '))
  $('sectionLabel').textContent=page==='off'?'Inside the hip':
    draw?'Along the flats':angle===source.data.unlock?'Slot aligned':angle?'Turning':'Seated'
  $('sectionCue').textContent=page==='off'?'One flat-sided pivot on each side.':
    angle===source.data.unlock?'Slide at this angle. Back out if either side catches.':
    'The opening turns across the pivots. Never pull the brush straight back.'
  $('plain').checked=plain
  for(const button of choices)button.setAttribute('aria-pressed',String(look===button.dataset.look))
  view.show(scene,params,keep,Boolean(request))
}

function choose(value,keep=true){
  pause()
  elapsed=0
  play.textContent='Replay'
  at=value
  paint(null,keep)
  view.replace()
}

function open(){
  const [key,...other]=location.hash.slice(1).split('&')
  if(key&&!Object.hasOwn(steps,key)&&!document.querySelector('canvas').hidden)return
  pause()
  elapsed=0
  page=Object.hasOwn(steps,key)?key:'flick'
  const params=new URLSearchParams(other.join('&'))
  look=choices.some(b=>b.dataset.look===params.get('look'))?params.get('look'):'portrait'
  plain=params.get('plain')==='1'
  const step=steps[page]
  const values=(params.get('bends')||'0,0,0').split(',')
  bends=source.data.travel.map((u,i)=>Math.min(u,Math.max(0,Math.round(+values[i]||0))))
  slider.max=step.max
  slider.step=page==='flick'?.04:.01
  slider.value=Math.min(step.max,Math.max(0,+params.get('at')||0))
  at=+slider.value
  $('action').textContent=step.title
  $('motion').hidden=play.hidden=!step.max
  $('joints').hidden=page!=='bend'
  $('putBack').hidden=page!=='off'
  play.textContent='Replay'
  document.querySelectorAll('.guide nav a').forEach(a=>{
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  })
  $('ticks').replaceChildren(...(step.ticks||[]).map(([name,value])=>{
    const button=document.createElement('button')
    button.textContent=name
    button.onclick=()=>choose(value)
    return button
  }))
  paint(params,false)
}

function replay(){
  if(request){pause();return}
  const plan=sequence(source.guide,page),start=performance.now()-1000*elapsed
  play.textContent='Pause'
  function tick(now){
    elapsed=Math.max(0,(now-start)/1000)
    const frame=plan.sample(elapsed)
    at=frame.at
    paint(null,true,frame.caption)
    if(elapsed>=plan.duration){elapsed=0;pause();paint();return}
    request=requestAnimationFrame(tick)
  }
  request=requestAnimationFrame(tick)
}

// The two original cameras stay fixed. Only the time changes. Every
// decoded frame in the comparison is shown for the same half second.
function film(){
  const slider=$('frames'),button=$('watch')
  let timer
  function stop(){
    clearInterval(timer)
    timer=null
    button.textContent=+slider.value===16?'Replay pair':'Play pair'
  }
  function show(n){
    slider.value=n
    const frame=1070+n
    $('field').src='../images/flick/field-'+frame+'.jpg'
    $('sample').src='../images/'+(bramble?'bramble':'lookout-flex')+'/cad-'+frame+'.webp'
    $('stamp').value=(frame/25).toFixed(2)+' s · '+frame
    $('inspectPair').href='#flick&at='+n+'&look=side'
    if(n===16)stop()
  }
  for(const el of document.querySelectorAll('[data-time]'))el.onclick=()=>{
    stop()
    show(+el.dataset.time)
  }
  slider.oninput=()=>{stop();show(+slider.value)}
  button.onclick=()=>{
    if(timer){stop();return}
    if(+slider.value===16)show(0)
    button.textContent='Pause pair'
    timer=setInterval(()=>show(+slider.value+1),500)
  }
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
  addEventListener('hashchange',stop)
  $('compareTools').hidden=false
  show(0)
}

async function start(){
  film()
  async function load(name){
    const reply=await fetch(new URL('./'+name+'.json',import.meta.url))
    if(!reply.ok)throw Error('Could not load '+name)
    return reply.json()
  }
  const review=bramble?brambleReview:flexReview
  source=review(...await Promise.all([load('lookout-flex'),load(bramble?'bramble':'lookout')]))
  $('root').setAttribute('d',source.bodySlice)
  $('socket').setAttribute('d',source.tailSlice)
  view=linkView({name:document.title,fragment,
    caption:()=>steps[page].title+' · '+$('position').value,usage:()=>source,usePlayer,
    reset(){look='portrait';choose(at,false)},ready:pause})
  for(const b of choices)b.onclick=()=>{look=b.dataset.look;choose(at,false)}
  slider.oninput=()=>choose(+slider.value)
  for(const [i,key] of links.entries()){
    $(key).max=source.data.travel[i]
    $(key).oninput=()=>{bends[i]=+$(key).value;choose(0)}
  }
  $('plain').onchange=e=>{plain=e.target.checked;choose(at)}
  play.onclick=replay
  for(const event of ['pointerdown','keydown'])document.addEventListener(event,e=>{
    if(e.target!==play)pause()
  },true)
  $('controls').hidden=$('share').hidden=$('looks').hidden=document.querySelector('.guide nav').hidden=false
  open()
  $('hint').textContent='Drag to turn · Pinch to zoom'
  addEventListener('hashchange',open)
  for(const a of document.querySelectorAll('#evidence a[href^="#"], #hips a[href^="#"], #compare a[href^="#"]')){
    a.addEventListener('click',()=>document.querySelector('.product').scrollIntoView())
  }
}
start().catch(error=>{
  console.error(error)
  $('hint').textContent='3D is unavailable. See the film and notes below.'
  $('poster').hidden=false
})
