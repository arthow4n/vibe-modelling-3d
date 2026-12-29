import {linkView} from './view-link.mjs'
import {prepare} from './sunglasses-motion.mjs'
import {product,original} from './sunglasses-use.mjs'

const $=id=>document.getElementById(id)
const record='https://github.com/arthow4n/vibe-modelling-3d/blob/master/model/'
const specs={
  slide:{
    name:'Sliding roof',size:'173.6 × 100.1 × 70.4',title:'Slide the roof back',
    lead:'Push from the front. The roof stays level above the lenses and parks behind them.',
    file:'sunglasses-slide-52f583a6fcf2.html',inspect:'#view=feed&sample=11&inside=1',
    note:'Test both springs together. A sideways push can jam the runners. The roof still needs to resist a knock in a bag.'
  },
  wrap:{
    name:'Wraparound',size:'164 × 103.4 × 71.6',title:'Unwrap the front',
    lead:'Peel the loop off the button. The front and top lift together, leaving a low edge beside the glasses.',
    file:'sunglasses-wrap-3cdd938d2846.html',inspect:'#view=back&sample=9&inside=1',
    note:'The bend and return are assumed. Check the narrow strip after a night closed. A full cover may push harder or sag into the opening.'
  },
  printed:{
    name:'Printed E',size:'164 × 105.82 × 69',title:'Lift the hinged lid',
    lead:'The owner likes this case. The large hinges add depth at the back. A loop releases the front.',
    note:'Only this original has a successful print report. Its revision with smaller hinges is still unprinted.'
  }
}
const labels={
  case:'Closed',open:'Open',loaded:'Loaded',take:'Lift out',empty:'Empty',
  return:'Put back',close:'Close'
}
const starting={open:26,take:55,return:35,close:71}
const frameNote='The folded frame is an example. Check your own glasses for rubbing and clearance before carrying them.'
const handNote='One hand size is shown. Try the grip without lenses first. These poses show a path, with no measured effort or spring speed.'

function explain(kind,step,at) {
  const slide=kind==='slide',spec=specs[kind]
  if(kind==='printed')return ['Compare the closed cases',
    'Switch to either new design at this scale. Both leave room for the original lined space of 154.4 × 74.4 × 59.4 mm.',spec.note]
  if(step==='case')return slide?['Find the two grooves',
    'Push the centre of this edge away from you. Leave 89.4 mm clear behind the well. This case is 5.72 mm shallower and 9.6 mm wider than E.',spec.note]:
    ['Find the bar below the button',
    'Lift the case to reach under it. The wrap is as wide as E and 2.42 mm shallower. Leave about 210 mm from the base to the upright bar.',spec.note]
  if(step==='loaded')return ['Take hold of the upper rim',
    slide?'Hold the well level. The last 10 mm of each track keeps the roof on. Leave the far end unloaded.':
    'The front wall is only 33 mm high. Keep the loop and the two shields behind the glasses.',frameNote]
  if(step==='empty')return [slide?'A deep well with a flared front':'A low sill and two tall ends',
    slide?'The flare makes another 10 mm of room for the thumb above the seat. Both the floor and the underside of the roof have a soft lining.':
    'The rigid ends support the shields when closed. The soft cover bends at the two thin bands. Keep adhesive off both bends.',frameNote]
  if(step==='take')return ['Pinch only the rim',
    'Lower the open fingers over the rim. Close gently and lift straight up until the folded arms clear the sides.',handNote]
  if(step==='return')return ['Lower the folded glasses',
    'Bring the frame down with the folded arms at the back. Let go at the lining. Check that nothing sticks up before closing.',frameNote]
  if(step==='open'){
    if(slide)return ['Push the near edge away',
      'Support the base. Push evenly above the grooves. Both side tips spread over the first bumps and settle behind the smaller pair at the back.',spec.note]
    if(at<33)return ['Hook the bar from below',
      'Hold the case off the table. Pull mostly towards you with a slight lift. The two sides of the loop have to stretch past the ears of the button.',spec.note]
    if(at<67)return ['Guide the front shield up',
      'Keep the supporting thumb low on the left. Ease off the bar as the front straightens. Watch the two thin bands.',spec.note]
    return ['Leave room for the cover',
      'Guide the cover as it rises. The last part assumes the material returns upright. Stop if a shield falls across the frame.',spec.note]
  }
  if(slide)return ['Push the far edge towards you',
    'Press horizontally at the centre of the back edge. Pushing down on the overhang can lock the runners. Check that both front tips return.',spec.note]
  return at<42?['Guide the roof down',
    'Place a thumb over the outside of the soft bar. Fold the wide panel forward until it meets both ends of the cradle.',spec.note]:
    ['Seat the loop over the button',
    'Turn the narrow shield over the front. Press the bar in. Check that the hole surrounds both ears before putting the case away.',spec.note]
}

function camera(kind,step,hands,side,at) {
  const slide=kind==='slide'
  let eye,span,target
  if(step==='case'){
    eye=[.52,-1,.59];span=235;target=[0,0,35]
  }else if(step==='loaded'||step==='empty'){
    eye=slide?[.37,-1,1.27]:[.48,-1,.72]
    span=slide?285:296
    target=slide?[0,42,37]:[0,10,92]
  }else if(step==='take'||step==='return'){
    eye=[-.48,-1,.77]
    span=hands?322:287
    target=slide?[10,30,72]:[10,7,92]
  }else if(slide){
    eye=step==='open'?[-.48,-1,.66]:[-1,.32,.34]
    span=hands?361:288
    target=[9,33,45]
  }else{
    const p=step==='open'?at:100-at
    const lift=Math.max(0,Math.min(1,(p-52)/34))
    eye=step==='open'?[-1+.51*lift,-.6-.4*lift,.07+.54*lift]:[-.78,-1,.37]
    span=hands?304+54*lift:266+54*lift
    target=[2,-22+31*lift,28+72*lift]
  }
  if(side)eye=[-eye[0],-eye[1],step==='case'?.34:eye[2]*.74]
  return {eye,focus:{span,target,aspect:1.04}}
}

function start(models) {
  const cases=[...$('cases').querySelectorAll('a')]
  const tabs=[...$('steps').querySelectorAll('a')]
  const key=Object.keys(labels)
  let kind,step,at,side,plain,hands,value,playing=false,request
  const moving=()=>Object.hasOwn(starting,step)
  function fragment(){
    const params=new URLSearchParams()
    if(step!=='case')params.set('view',step)
    if(moving()){
      params.set('at',at)
      if(!hands)params.set('hands',0)
    }
    if(plain&&kind!=='printed')params.set('plain',1)
    if(side)params.set('side',1)
    return [kind,params]
  }
  const viewer=linkView({
    name:'Sunglasses case',
    caption:()=>[specs[kind].name,labels[step],value].filter(Boolean).join(' · '),
    fragment,reset:()=>draw(),ready:()=>stop()
  })
  function draw(params,keep=false) {
    const scene=kind==='printed'?{parts:original(models.printed)}:
      product(models[kind],kind,step,at,{hands,plain})
    value=scene.value
    const [action,description,note]=explain(kind,step,at)
    $('action').textContent=action
    $('description').textContent=description
    $('note').textContent=note
    $('amount').textContent=value||''
    $('stroke').value=at
    $('stroke').setAttribute('aria-valuetext',labels[step]+' · '+(value||''))
    for(const [button,state] of [['hands',hands],['side',side],['plain',plain]]){
      $(button).setAttribute('aria-pressed',String(state))
    }
    const angle=camera(kind,step,hands,side,at)
    viewer.show({...scene,...angle,alt:action+'. '+description},params,keep)
  }
  function stop(){
    if(!playing)return
    cancelAnimationFrame(request)
    playing=false
    $('run').textContent=at===100?'Replay':'Play'
    viewer.replace()
  }
  function route(first=false){
    const [name,...parts]=location.hash.slice(1).split('&')
    if(!first&&name&&!Object.hasOwn(specs,name))return
    const params=new URLSearchParams(parts.join('&'))
    const landing=params.get('view')
    const previous=step
    if(playing){
      cancelAnimationFrame(request)
      playing=false
    }
    kind=Object.hasOwn(specs,name)?name:name==='original'?'printed':name==='wrap-files'?'wrap':'slide'
    const spec=specs[kind],old=kind==='printed'
    step=!old&&key.includes(landing)?landing:'case'
    side=params.get('side')==='1'
    hands=params.get('hands')!=='0'
    plain=params.get('plain')==='1'
    at=Number(params.get('at')??starting[step]??0)
    if(!Number.isInteger(at)||at<0||at>100)at=starting[step]??0
    for(const a of cases){
      if(a.hash==='#'+kind)a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
    tabs.forEach((a,i)=>{
      a.href='#'+kind+(i?'&view='+key[i]:'')
      if(key[i]===step)a.setAttribute('aria-current','step')
      else a.removeAttribute('aria-current')
    })
    $('size').textContent=spec.size+' mm closed'
    $('title').textContent=spec.title
    $('lead').textContent=spec.lead
    $('steps').hidden=$('plain').hidden=old
    $('controls').hidden=$('hands').hidden=!moving()
    $('what').textContent=labels[step]
    $('run').textContent=at===100?'Replay':'Play'
    $('build').hidden=false
    $('assembly').hidden=$('inspect').hidden=old
    if(!old){
      $('assembly').href=spec.file+'#play=all'
      $('inspect').href=spec.file+spec.inspect
    }
    $('status').textContent=old?'Printed E':'Unprinted prototype'
    $('files').href=old?'#original':'#'+kind+'-files'
    $('record').href=record+(old?'sunglasses_case/notes/printing_and_design.md':'sunglasses_'+kind+'/README.md')
    $('record').textContent=old?'Original E print guide':'Print guide'
    draw(params,previous==='case'&&step==='case'&&viewer.hasCamera()&&!params.has('eye'))
  }

  for(const id of ['plain','hands','side']){
    $(id).onclick=()=>{
      if(id==='hands')hands=!hands
      if(id==='plain')plain=!plain
      if(id==='side')side=!side
      viewer.replace()
      draw(null,id!=='side'&&viewer.hasCamera())
    }
  }
  $('stroke').oninput=()=>{
    stop()
    at=Number($('stroke').value)
    $('run').textContent=at===100?'Replay':'Play'
    viewer.replace()
    draw(null,viewer.hasCamera())
  }
  $('run').onclick=()=>{
    if(playing){stop();return}
    if(at===100)at=0
    playing=true
    $('run').textContent='Pause'
    let tick=performance.now()
    const next=now=>{
      if(!playing)return
      if(now-tick>=55){
        at=Math.min(100,at+Math.min(3,Math.floor((now-tick)/55)))
        draw(null,viewer.hasCamera())
        tick=now
      }
      if(at>=100)stop()
      else request=requestAnimationFrame(next)
    }
    request=requestAnimationFrame(next)
  }
  // Stabilize the exact pose before picking a point, drawing or sharing.
  document.addEventListener('pointerdown',e=>{if(!e.target.closest('#run'))stop()},true)
  document.addEventListener('keydown',e=>{if(e.target!==$('run'))stop()},true)
  document.addEventListener('visibilitychange',stop)
  $('share').hidden=$('modes').hidden=false
  $('hint').textContent='Drag to turn'
  window.addEventListener('hashchange',()=>route())
  route(true)
}

async function read(id) {
  const path='sunglasses-'+(id==='printed'?'e':id)+'.json'
  const response=await fetch(new URL(path,import.meta.url))
  if(!response.ok)throw Error('Missing '+path)
  return [id,prepare(await response.json())]
}

Promise.all(Object.keys(specs).map(read)).then(rows=>start(Object.fromEntries(rows))).catch(error=>{
  console.error(error)
  for(const id of ['cases','steps','share','modes','controls','tools','build'])$(id).hidden=true
  document.querySelector('canvas').hidden=true
  $('poster').hidden=false
  $('hint').textContent='Still image · Print files below'
})
