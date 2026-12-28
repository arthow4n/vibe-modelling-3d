import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {scenes} from './pixel.mjs'

const $=id=>document.getElementById(id)
const tabs=Array.from($('steps').children)
const pages={
  case:{at:1,buttons:[['Folded',0],['Raised',1],['Lifted off',3],['Bare',2]]},
  hold:{at:0,buttons:[['Right hand',0],['Left hand',1]]},
  scoop:{at:0,range:[-15,88,'Lift the loop'],buttons:[['Reach',-15],['Catch edge',0],['Raised',88]]},
  remove:{at:0,range:[-25,40,'Release'],buttons:[['Reach',-25],['Press',0],['Sweep right',40]]},
  lift:{at:18,range:[-36,18,'Take the grip'],buttons:[['Reach',-36],['Hook',0],['Lift off',18]]},
  refit:{at:0,range:[-25,40,'Reattach'],buttons:[['Aligned',-25],['Press',0],['Sweep left',40]]},
  camera:{at:0,range:[-81,81,'Fold the loop'],variants:['0.5× ultrawide','1× wide'],
    buttons:[['Toward USB',-81],['Upright',0],['Toward camera',81]]},
  lock:{at:40,range:[0,40,'Try to turn'],variants:['Pull out','Tip it','Press in'],
    buttons:[['Start',0],['Try 8°',8],['Try 40°',40]]}
}
function number(p,key,min,max,defaultValue){
  const raw=p.get(key),v=Number(raw)
  return raw&&Number.isInteger(v)&&v>=min&&v<=max?v:defaultValue
}

const tag=(b,active)=>b.setAttribute('aria-pressed',String(active))
const labelAngle=t=>Math.abs(t)+'°'+(t<0?' toward USB':t>0?' toward camera':' · upright')

function describe({key,at,detail,variant,angle,plain},shot){
  const grip='Hand positions are illustrated. Check the real fit between adjacent fingers and whether the dial stays put.'
  const showHand=detail?'Show hands':'See the notch'
  if(key==='case')return {
    heading:['Fold it toward USB','Turn the loop to suit your hand','Leave the socket in place','Take the grip off in one piece'][at],
    text:['Push the loop down toward the charging end to pack it away. Lift at the part that overhangs the disc.',
      'Slip a finger through the band and swivel it either way. Only the centre turns with the band.',
      'The socket stays flush with the surrounding back. Its windows are open. Check for lint before putting the grip back.',
      'Raise the loop first. Press and turn the lower notch, then lift away. The handset stays covered.'][at],
    note:['The projection can vary from 10 to 17 mm with play in the hinge. Shown pressed flat. Check pocket comfort.',
      'The base is 53 mm across on an 81 mm case. This is an unprinted design. Try the grip off the phone first.',
      'The back is 4 mm thick. A flat face alone cannot tell us whether wireless charging will work.',
      'The dial, cover, swivel and hoop print together in PETG. Check the supports and free the joint before use.'][at],
    detail:detail?'See the back':'Edge view',
    next:at===0?['scoop','Lift with a fingertip']:at===1?['hold','Put a hand on it']:['remove','See both hands'],
    action:at===1?angle+'°':''
  }
  if(key==='hold')return {
    heading:detail?'How far can the thumb reach?':'Rest on the fixed cover',
    text:detail?'The thumb reaches across the middle of the display in this grip. Check whether you can still reach the keys.':
      'Keep the middle finger through the loop. The index finger rests over the teal cover, clear of the orange control.',
    note:grip,detail:detail?'Behind the phone':'Screen side',next:['scoop','How to lift it'],
    action:(at?'Left':'Right')+' hand · '+(detail?'screen':'back')
  }
  if(key==='scoop')return {
    heading:at<=0?'Start at the rounded end':'Roll the fingertip up',
    text:at<=0?'Lay the screen across the other palm. Slide one fingertip in from the charging end.':'Follow the end of the band as it comes up. Let go once the finger opening is clear.',
    note:'Proposed lift. A broad pad can push the loop down instead. Check for enough purchase with a short nail.',
    detail:detail?'See the edge':'Both hands',next:['hold','Slip a finger through'],
    action:at<0?'Approach':at===0?'At the edge':at===88?'Raised':at+'° of lift'
  }
  if(key==='remove'||key==='refit'){
    const back=key==='refit'
    return {
      heading:back?at===40?'Pull gently to seat the lugs':'Sweep back to the closed padlock':
        at<0?'Support the screen':at<40?'Press in and sweep right':'Stop at the open padlock',
      text:back?at===40?'The notch is back at the bottom. Let go, then pull up gently. There is no spring or click.':
        'Lower the grip with the two lines pointing toward the camera. Start at the open padlock. Press and slide left.':
        at===40?'Lift your fingertip off the control. Put the finger through the loop for the next step.':
        'Rest the screen on the other palm. With the loop up, press the side of the notch toward the phone and move right.',
      note:plain?'Look for the raised edge around the notch. Match it to a padlock. The mark above the hinge stays still.':
        detail?'Orange turns. The teal cover keeps its direction. Try the same movement in one colour.':
        'Posed hands. A grip just under the corner let the phone tip in the calculation. Spread the support across the screen.',
      detail:showHand,next:back?['lock','Look inside']:['lift','Next · lift it off'],
      action:at<-5?'Approach':at===-5?'Touch':at<=0?((at+5)/5).toFixed(1)+' mm press':at+'° '+(back?'left':'right')
    }
  }
  if(key==='lift')return {
    heading:at<0?'Change to a hook':'Lift straight off',
    text:'Slide a finger through the opening, then lift the whole base away. Keep supporting the phone.',
    detail:detail?'Show hands':'See the socket',next:['refit','Next · put it back'],
    note:'The grip is already unlocked here. Turn the control fully to its stop if a lug catches. Avoid levering against the case.',
    action:at<0?'Reaching':at===0?'Finger through':at+' mm lift'
  }
  if(key==='camera'){
    const intrusion=(1-shot.photo.top)*100
    return {
      heading:intrusion?'The loop enters the frame':'The loop clears this view',
      text:intrusion?'Look along the bottom of the picture. Fold the loop toward the charging port or remove it for ultrawide shots.':
        'Compare both lenses with the band up. Check the saved photo with and without the grip.',
      note:'Illustrated test card. The dark shape is the loop projected from the estimated lens position. A real camera can blur, crop or correct the image.',
      action:labelAngle(at),next:['case&at=0','See the folded case']
    }
  }
  const moving=shot.turn===at
  return {
    heading:!moving?(variant?'The far lug meets a ramp':'The square step stops the turn'):
      at>=36?'The lugs line up with the exits':variant===2?'The lugs pass below the steps':'A little movement before the stop',
    text:!moving?(variant?'One edge tips under its step. Hold that tilt and the opposite lug catches near 6°.':'An outward pull seats the lugs against the ledges. Try the same turn with the dial pressed in.'):
      variant===2?'Press 1 mm to leave space over all four lugs. The orange dial can now turn the full 40°.':'Try a full 40° turn. Then compare a sideways pull with a finger pressing the dial into the phone.',
    note:'View from inside with the back disc removed. The cuts follow two lugs. Turns stop at sampled clear positions. Force, wear and accidental release still need testing.',
    action:at+'°'+(!moving?' → '+shot.turn+'° shown':''),
    next:['remove&detail=1','See the outside']
  }
}

function start(meshes){
  const build=scenes(meshes)
  let state,title
  const hash=()=>{
    const p=new URLSearchParams(),{key,at,detail,variant,angle}=state
    if(pages[key].at!==at)p.set('at',at)
    if(detail)p.set('detail','1')
    if(state.plain)p.set('plain','1')
    if(variant)p.set('variant',variant)
    if(angle)p.set('angle',angle)
    return [key,p]
  }
  const link=linkView({name:'Pixel grip',fragment:hash,caption:()=>title,
    reset:()=>{draw();link.replace()}})
  function draw(params,keep=false){
    const {at,key,variant,angle,detail}=state,view=pages[key]
    const shot=build(state),copy=describe(state,shot)
    const photo=key==='camera',cut=key==='lock',swivel=key==='case'&&at===1
    $('object').dataset.view=key
    $('finder').hidden=!photo
    $('section').hidden=!cut
    $('hint').textContent='Drag to turn · tap to mark'
    if(photo){
      const intrusion=(1-shot.photo.top)*100
      $('loop').setAttribute('d',shot.photo.paths.map(poly=>'M'+poly.map(
        ([u,v])=>u.toFixed(5)+' '+v.toFixed(5)).join('L')+'Z').join(' '))
      const txt=intrusion?intrusion.toFixed(1)+'% up the frame':'Clear of the loop'
      $('image').setAttribute('aria-label',txt)
      $('clipped').textContent=txt
      $('clipped').classList.toggle('warn',intrusion>0)
    }
    if(cut){
      shot.cuts.forEach(([fixed,lug],i)=>{
        $('fixed'+i).setAttribute('d',fixed)
        $('lug'+i).setAttribute('d',lug)
      })
    }
    const slider=swivel?[0,360,'Swivel']:view.range
    $('motion').hidden=!slider
    if(slider){
      const ctl=$('travel')
      ctl.min=slider[0]
      ctl.max=slider[1]
      ctl.value=swivel?angle:at
      ctl.setAttribute('aria-valuetext',copy.action)
      $('label').textContent=slider[2]
      $('readout').textContent=copy.action
    }
    for(const b of $('actions').children)tag(b,+b.value===at)
    for(const b of $('variants').children)tag(b,+b.value===variant)
    $('heading').textContent=copy.heading
    $('description').textContent=copy.text
    $('note').textContent=copy.note
    $('detail').hidden=!copy.detail
    $('detail').textContent=copy.detail||''
    $('surface').hidden=!(detail&&(key==='remove'||key==='refit'))
    $('surface').textContent=state.plain?'Highlight dial':'One colour'
    $('follow').hidden=false
    $('follow').href='#'+copy.next[0]
    $('follow').textContent=copy.next[1]
    const viewName=detail?{case:'edge',hold:'screen',scoop:'both hands',remove:'control',refit:'control',lift:'socket'}[key]:''
    title=[copy.heading,copy.action,view.variants?.[variant],viewName,state.plain?'one colour':''].filter(Boolean).join(' · ')
    shot.alt=copy.heading+'. '+copy.text
    link.show(shot,params,keep)
  }

  function change(patch,keep=true){
    Object.assign(state,patch)
    draw(null,keep&&link.hasCamera())
    link.replace()
  }
  function options(id,labels,onClick){
    const row=$(id)
    row.replaceChildren()
    row.hidden=!labels?.length
    for(const [text,n] of labels||[]){
      const button=document.createElement('button')
      button.textContent=text
      button.value=n
      button.onclick=()=>onClick(n)
      row.append(button)
    }
  }
  function route(initial=false){
    let [key,...args]=location.hash.slice(1).split('&')
    if(!Object.hasOwn(pages,key)){
      if(!initial)return
      key='case'
    }
    const page=pages[key],p=new URLSearchParams(args.join('&'))
    const at=number(p,'at',page.range?.[0]??0,page.range?.[1]??page.buttons.length-1,page.at)
    const variant=number(p,'variant',0,(page.variants?.length??1)-1,0)
    const angle=key==='case'&&at===1?number(p,'angle',0,360,0):0
    const detail=p.get('detail')==='1'&&!page.variants
    const plain=detail&&(key==='remove'||key==='refit')&&p.get('plain')==='1'
    state={key,at,variant,angle,detail,plain}
    const parent={refit:'remove',lift:'remove',scoop:'hold'}[key]||key
    for(const tab of tabs){
      if(tab.hash==='#'+parent)tab.setAttribute('aria-current','page')
      else tab.removeAttribute('aria-current')
    }
    options('variants',page.variants?.map((t,i)=>[t,i]),variant=>change({variant}))
    options('actions',page.buttons,at=>change({at,angle:0},key!=='hold'))
    $('steps').hidden=$('controls').hidden=$('share').hidden=false
    draw(p)
  }
  $('detail').onclick=()=>change({detail:!state.detail,plain:false},false)
  $('surface').onclick=()=>change({plain:!state.plain})
  $('travel').oninput=e=>change({[state.key==='case'?'angle':'at']:+e.target.value})
  document.addEventListener('click',event=>{
    const a=event.target.closest('a[href^="#"]')
    if(!a||event.ctrlKey||event.metaKey||event.altKey||event.shiftKey||event.button!==0)return
    if(!Object.hasOwn(pages,a.hash.slice(1).split('&')[0]))return
    if(a.hash===location.hash)route()
    if(a.closest('#evidence'))document.querySelector('.product').scrollIntoView()
    else if(a.id==='follow'&&$('steps').getBoundingClientRect().top<0)$('steps').scrollIntoView()
  })
  window.addEventListener('hashchange',()=>route())
  route(true)
}

fetch(new URL('pixel-grip.json',import.meta.url)).then(r=>{
  if(!r.ok)throw Error('Missing viewing mesh')
  return r.json()
}).then(data=>start(unpack(data))).catch(()=>{
  for(const id of ['steps','share','controls','tools','finder','section'])$(id).hidden=true
  document.querySelector('canvas').hidden=true
  $('poster').hidden=false
  $('message').textContent='Showing stills. The grip sequence and print notes are below.'
})
