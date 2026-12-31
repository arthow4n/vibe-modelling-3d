import {guides} from './use-guides.mjs'
import {position,sequence} from './use-sequence.mjs'
import {videoControls} from './use-video.mjs'

const $=id=>document.getElementById(id)
const rates=['0.5','1','1.25','1.5','2','3','4','6','8']
const speedKey='arthow4n/vibe-modelling-3d:assembly-speed:v1'
const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')
const hash=([page,q])=>'#'+page+(q.size?'&'+q:'')
const goal=guide=>guide.steps.at(-1).id

// A manual view may be a diagnostic, an alternative pose, or a moment
// within an ordinary action. Only preselect a clip when the action matches.
function currentStep(guide,page,q,preferred) {
  const matches=guide.steps.filter(({view,start,cues,field})=>{
    if(page!==view.page||Number(q.get('variant'))!==(view.variant??0))return false
    for(const key of ['view','do','path','at']){
      if(key in view&&q.has(key)&&q.get(key)!==String(view[key]))return false
      if(key in view&&!q.has(key)&&key!=='at')return false
    }
    if(field==='take'&&!q.has('at'))return false
    if(!q.has(field))return true
    const values=[start,...cues.map(c=>c[0])]
    return +q.get(field)>=Math.min(...values)&&+q.get(field)<=Math.max(...values)
  })
  // Two steps can share a stop, such as the first pad contact on a Pixel.
  return matches.find(s=>s.id===preferred)||matches[0]
}

function playerPanel() {
  const panel=document.createElement('div')
  panel.id='usePlayer'
  panel.hidden=true
  panel.innerHTML=`
    <div class="useTop">
      <a id="useBack">← Review</a>
      <strong id="useName"></strong>
      <select id="useGoal" aria-label="What to take out" hidden></select>
      <a id="useAssembly" hidden>Assembly</a>
      <button id="useVideo" aria-haspopup="dialog">Video</button>
    </div>
    <div id="useScreen"></div>
    <div class="usePanel">
      <div class="useCopy" aria-live="polite" aria-atomic="true">
        <small id="useCount"></small>
        <h2 id="useHeading"></h2>
        <p id="useInstruction"></p>
      </div>
      <div class="useStatus"><span id="useNotice"></span><span id="useReading"></span></div>
      <div class="useSeek">
        <input id="useTime" type="range" min="0" step="0.01" value="0" aria-label="Use walkthrough position">
        <div id="useTicks"></div>
      </div>
      <div class="useTransport">
        <span id="useClock"></span>
        <button id="usePrev" aria-label="Previous step">‹</button>
        <button id="useToggle">Play</button>
        <button id="useNext" aria-label="Next step">›</button>
        <select id="useRate" aria-label="Walkthrough speed"></select>
      </div>
      <div class="useOptions">
        <button id="inspectUse">Inspect step</button>
        <button id="useSingle">Play this step</button>
      </div>
      <ol id="useChapters" aria-label="Steps in order"></ol>
    </div>`
  document.body.append(panel)
  return panel
}

// Reuse the live stage, including its projection, picking buffer, keyboard
// controls and sketch launcher. The original controller takes over again
// via its ordinary pose URL on Inspect step, including camera and mark.
export function usePlayer({source,view,link,keepAngle}) {
  const bar=$('useTools'),panel=playerPanel()
  const stage=document.querySelector('.stage'),canvas=stage.querySelector('canvas')
  const slot=document.createComment('Interactive review')
  stage.before(slot)
  const play=document.createElement('a'),video=document.createElement('button')
  play.id='playUse'
  video.id='reviewVideo'
  video.textContent='Video'
  video.setAttribute('aria-haspopup','dialog')
  bar.prepend(play,video)
  const speed=$('useRate'),slider=$('useTime'),toggle=$('useToggle')
  for(const n of rates)speed.add(new Option(n+'×',n))
  let guide,choices,plan,frame,scene,manual,model,only,bookmark
  let active=false,playing=false,time=0,request,last,playFrom
  function restoreSpeed(){
    let value
    try{value=localStorage.getItem(speedKey)}catch{}
    speed.value=rates.includes(value)?value:'1.5'
    if(active)readTime()
  }
  restoreSpeed()
  window.addEventListener('storage',e=>{if(!e.key||e.key===speedKey)restoreSpeed()})
  speed.onchange=()=>{
    try{localStorage.setItem(speedKey,speed.value)}catch{}
    readTime()
  }

  function route(g,step,state){
    const pair=position(state),q=pair[1]
    q.set('play','use')
    if(choices.length>1)q.set('goal',goal(g))
    if(g.hand)q.set('hand',g.hand)
    if(step)q.set('action',step)
    return pair
  }
  function fragment(){
    if(!active)return
    const pair=route(guide,only,frame.state)
    pair[1].set('time',+time.toFixed(2))
    return pair
  }
  function launch(g,step){
    return hash(route(g,step,sequence(g,step).sample(0).state))
  }
  const caption=()=>active?[guide.name,frame.step.title,scene.value].filter(Boolean).join(' · '):null
  function state(){
    toggle.textContent=playing?'Pause':time>=plan.duration?'Replay':'Play'
    toggle.setAttribute('aria-label',toggle.textContent+' '+(only?'step':'walkthrough'))
  }
  function paint(value,{camera=null,initial=false}={}){
    time=Math.max(0,Math.min(plan.duration,value))
    // Sample at the precision we can share, without rounding away part
    // of each animation tick at slower playback speeds.
    const sampleTime=+time.toFixed(2)
    const shot=plan.sample(sampleTime)
    const changed=frame?.cue!==shot.cue
    if(changed||shot.at!==frame.at){
      if(!initial)view.setMark(null)
      scene=model.pose(shot.state)
      // Stills are useful in manual inspection. Never interleave photos
      // with live poses or allow a late image load to overwrite a frame.
      scene.still=null
      scene.alt=shot.step.title+'. '+shot.caption
      view.show(scene,{playing,camera,keepAngle:keepAngle(changed&&!initial)})
      $('useReading').textContent=scene.value||''
      if(changed){
        canvas.setAttribute('aria-label',scene.alt+' Tap to pause. Drag to turn. Pan with two fingers or Shift-drag. Pinch or scroll to zoom.')
        $('useCount').textContent=only?'Single step':'Step '+(shot.index+1)+' of '+plan.steps.length
        $('useNotice').textContent=shot.notice
        $('useHeading').textContent=shot.step.title
        $('useInstruction').textContent=shot.caption
        $('usePrev').disabled=shot.index===0
        $('useNext').disabled=shot.index===plan.steps.length-1
        for(const b of $('useChapters').querySelectorAll('button')){
          if(b.value===shot.step.id)b.setAttribute('aria-current','step')
          else b.removeAttribute('aria-current')
        }
      }
      frame=shot
    }
    slider.value=sampleTime
    readTime()
    state()
  }
  function readTime(){
    const total=Math.ceil(plan.duration/+speed.value)
    const text=clock(time>=plan.duration?total:time/+speed.value)+' / '+clock(total)
    $('useClock').textContent=text
    slider.setAttribute('aria-valuetext',frame.step.title+' · '+text)
  }
  function save(){
    history.replaceState(null,'',hash(fragment()))
  }
  function pause(){
    if(!playing)return
    cancelAnimationFrame(request)
    playing=false
    view.show(scene,{keepAngle:true})
    state()
    save()
  }
  function tick(now){
    if(!playing)return
    // Do not skip entire actions on a device with a slow software renderer.
    const delta=Math.min(.16,Math.max(0,(now-last)/1000))
    if(delta>=1/30){
      last=now
      paint(time+delta*+speed.value)
    }
    if(time>=plan.duration)pause()
    else request=requestAnimationFrame(tick)
  }
  function start(){
    if(playing)return
    view.setMark(null)
    if(time>=plan.duration)paint(0)
    if(keepAngle(false)){
      keepAngle(true)
      view.show(scene,{playing:true})
    }
    playing=true
    last=performance.now()
    state()
    request=requestAnimationFrame(tick)
  }
  function seek(t){
    pause()
    paint(t)
    save()
  }
  function chapter(index){
    if(only){
      const step=guide.steps[index]
      if(step.id!==only)location.hash=launch(guide,step.id)
      else seek(0)
    }else seek(plan.chapters[index])
    // The ordered list can extend below the model on a phone.
    if($('useScreen').getBoundingClientRect().top<0)window.scrollTo(0,0)
  }
  function savedTime(params){
    const t=Number(params.get('time'))
    if(!Number.isFinite(t))return 0
    // Older shared poses used the whole chapter for the lift or drop.
    // Keep an explicit camera and mark on the saved frame after adding the reaches.
    if(model.id!=='sunglasses-carry'||!params.has('time')||!params.has('eye')||!params.has('at'))return t
    const view=params.get('view'),at=Number(params.get('at'))
    const shot=plan.sample(t)
    if(!['take','return'].includes(view)||shot.step.id!==view||shot.at===at)return t
    const start=plan.chapters[shot.index],end=plan.chapters[shot.index+1]??plan.duration
    for(let i=Math.round(start*100);i<Math.round(end*100);i++){
      if(plan.sample(i/100).at===at)return i/100
    }
    return t
  }
  function enter(params,camera){
    only=guide.steps.find(s=>s.id===params.get('action'))?.id
    plan=sequence(guide,only)
    frame=null
    active=true
    panel.hidden=false
    $('useScreen').append(stage)
    document.body.classList.add('in-use')
    $('useName').textContent=guide.name
    $('useName').hidden=choices.length>1
    $('useGoal').hidden=choices.length===1
    $('useGoal').replaceChildren(...choices.map(g=>new Option(g.name,goal(g),false,g===guide)))
    $('useSingle').textContent=only?'Play all':'Play this step'
    $('usePrev').hidden=$('useNext').hidden=Boolean(only)
    const assembly=[...bar.querySelectorAll('[data-assembly]:not([hidden])')].find(
      a=>!a.dataset.case||a.dataset.case===guide.steps[0].view.v)
    $('useAssembly').hidden=!assembly
    if(assembly){
      $('useAssembly').href=assembly.href
      $('useAssembly').textContent=assembly.textContent.includes('Trial')?'Trial assembly':'Assembly'
    }
    $('useChapters').replaceChildren(...guide.steps.map((step,i)=>{
      const row=document.createElement('li'),b=document.createElement('button')
      b.value=step.id
      b.textContent=step.title
      b.onclick=()=>chapter(i)
      row.append(b)
      return row
    }))
    slider.max=plan.duration
    $('useTicks').replaceChildren(...plan.chapters.slice(1).map(t=>{
      const mark=document.createElement('span')
      mark.style.left=t/plan.duration*100+'%'
      return mark
    }))
    paint(savedTime(params),{camera,initial:true})
    window.scrollTo(0,0)
    toggle.focus({preventScroll:true})
    if(!params.has('time')&&!params.has('sketch')&&!params.has('mark')&&
       (location.hash===playFrom||!matchMedia('(prefers-reduced-motion: reduce)').matches))start()
    playFrom=null
  }
  function leave(){
    if(!active)return
    cancelAnimationFrame(request)
    playing=active=false
    slot.after(stage)
    panel.hidden=true
    document.body.classList.remove('in-use')
    play.focus({preventScroll:true})
  }
  function update([page,q],params,camera){
    model=source()
    choices=model.movieModule?[model.guide]:guides(model,page,q,params)
    bar.hidden=!choices.length
    if(!choices.length){bookmark=null;return false}
    // A direct clip link can name the short lid without specifying paste.
    // Some goals share the same first action, so keep both when they match.
    const action=params?.get('action')
    const matching=action&&choices.filter(g=>g.steps.some(s=>s.id===action))
    const candidates=matching?.length?matching:choices
    guide=candidates.find(g=>goal(g)===params?.get('goal'))||
      candidates.find(g=>g.name===bookmark?.name&&currentStep(g,page,q))||
      candidates.find(g=>currentStep(g,page,q))||candidates[0]
    if(bookmark?.name!==guide.name)bookmark=null
    manual=currentStep(guide,page,q,bookmark?.step)
    const compare=page==='compare'&&q.get('v')
    play.textContent=bookmark?'Back to guide':compare?'Use '+compare.replace(/^./,s=>s.toUpperCase()):'How to use'
    play.href=bookmark?.url||launch(guide)
    if(params?.get('play')!=='use')return false
    if(!$('useBack').hasAttribute('href'))$('useBack').href=hash([page,q])
    enter(params,camera)
    return true
  }
  play.onclick=()=>{
    $('useBack').href=link(true)
  }
  $('useBack').onclick=()=>{bookmark=null}
  $('useGoal').onchange=e=>{location.hash=launch(choices.find(g=>goal(g)===e.target.value))}
  $('useSingle').onclick=()=>{
    playFrom=launch(guide,only?null:frame.step.id)
    location.hash=playFrom
  }
  $('inspectUse').onclick=()=>{
    pause()
    bookmark={name:guide.name,step:frame.step.id,url:link(true)}
    const q=new URLSearchParams(bookmark.url.split('&').slice(1).join('&'))
    for(const key of ['play','goal','hand','action','time'])q.delete(key)
    location.hash=hash([frame.state.page,q])
  }
  $('usePrev').onclick=()=>chapter(frame.index-1)
  $('useNext').onclick=()=>chapter(frame.index+1)
  slider.oninput=()=>seek(+slider.value)
  toggle.onclick=()=>playing?pause():start()
  for(const type of ['pointerdown','keydown','click','wheel'])stage.addEventListener(type,e=>{
    if(!e.target.closest('#frameImage'))pause()
  },true)
  document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
  window.addEventListener('pagehide',pause)
  panel.addEventListener('keydown',e=>{
    if(e.key!=='Escape')return
    if(canvas.classList.contains('marking'))view.cancelMark()
    else $('useBack').click()
  },true)
  videoControls([video,$('useVideo')],()=>{
    pause()
    return {model:model.id,movieModule:model.movieModule,guide,only:active?only:manual?.id,rate:speed.value}
  },()=>playing)
  return {leave,update,fragment,caption,active:()=>active}
}
