import {linkView} from './view-link.mjs'
import {handling,display} from './dental-handling.mjs'

const $=id=>document.getElementById(id)
const motion=(legend,start,stops)=>({legend,start,stops})
const turn=motion('Undo the lid',30,[
  ['Reach',-25],['Grip',0],['Turn',60],['Regrip',80],['Free',560],['Lift off',660]
])
const pickup=motion('Take it out',0,[['Reach',-40],['Grip',0],['Lift',40],['Clear',124]])
const restraint='Keep hold of the narrow base. Without its lid the brush case could slide down if you lift the pair by the short pod.'
const support='Keep the back tipped into your hand. The heel is loose and the tube can tip out when the front is off.'
const cases={
  pods:{
    name:'Two pods',title:'Toothbrush case with two lids',lead:'Unscrew one lid at a time. Carry just the brush or slide the toothpaste pod onto the brush case.',
    inspectLabel:'Rail jam',files:'try-the-joint',
    player:'dental-pods-a99443e82ae5.html',inspect:'rail-trial&sample=15',trial:'rail&sample=11',
    check:'Check the top entry',steps:{
      tall:['Tall lid','Turn in short strokes',
        'Hold the narrow base and turn the tall lid counterclockwise from above. Relax your fingers, bring the hand back and turn again. Lift straight up once the thread is free.',restraint,turn],
      brush:['Brush','Take the handle above the switch',
        'Turn the narrow side towards you and brace it low down. Slip your fingers around the handle above the switch. Lift the brush straight out with the head on.',
        'The grip changes between views. About 57 mm of handle stands above the rim. The switch location and bristle offset are estimates.',pickup],
      short:['Short lid','Leave the brush covered',
        'Grip the ribbed end of the short lid. Try a short counterclockwise stroke. Regrip before your fingers meet the tall pod. Lift straight up when free.',
        'The example uses six 60° strokes for a full turn. Check the real clearance with both cases together.',turn],
      paste:['Paste','Pinch below the flat seal',
        'Hold the narrow base. Pinch the broad end and lift the tube straight up. Pack it cap down with the cap shut.',
        'About 52 mm of a full tube stands above the rim. A folded, wide or very short tube needs its own check.',pickup],
      closed:['Closed','The tall lid keeps them paired',
        'The slot on the short case runs down a T on the tall one. Seat the tall lid to cover the exit. The pair measures 264 × 121 × 65 mm.',
        'Choose Rail jam to see why a sideways push catches, even with both ends clear.'],
      open:['Loaded','Keep the flat end above the rim',
        'The full tube sits cap down in a shallow guide. The narrow sleeve supports the brush below its switch. Both openings face up.',restraint],
      empty:['Empty','Lift the short pod to separate',
        'With the tall lid off, hold the narrow base and slide the short pod up. The pad and sleeve lift out for cleaning.',
        'Turn the empty cases over a towel and tap the loose inserts into your palm. Clean the threads and dry all the pieces apart.']
    }
  },
  wrap:{
    name:'Front opening',title:'Front-opening toothbrush case',lead:'Slide the band up and lift off the front. Keep the toothpaste cap up and the brush head attached.',
    inspectLabel:'Band fit',files:'try-the-band',
    player:'dental-wrap-d2750fb0b8fb.html',inspect:'band&sample=22',trial:'band-trial&sample=21',
    check:'Check the widened band',steps:{
      band:['Band','Push under the wide edge',
        'Steady both halves below the band. Grip the band under its wide edge. Push up past the bumps and slide it off over the tall end.',
        'The band widens by 1.3 mm on each side in this view. Choose Band fit to see where a rigid band catches. A print must tell us how hard to push.',
        motion('Slide the band',1,[['Reach',-25],['Grip',0],['At stops',3],['Past stops',32],['Band off',138]])],
      front:['Front','Keep the base in your palm',
        'Rest the bottom on your thumb, fingers behind. Tip the back into your hand. Grip both sides of the tall end and pull the front straight towards you.',
        support,motion('Remove the face',26,[['Reach',-20],['Hold',0],['Clear rim',6],['Lift away',63]])],
      tip:['Tilt tube','Bring the cap forward first',
        'With one finger on the closed cap, draw the top of the tube slightly towards you. Leave the flat seal between the fins.',
        'A direct pinch can crowd the brush. This small tilt opens finger room. Check whether a damp finger will slide on the cap.',
        motion('Tip the tube',3,[['Reach',-20],['Touch',0],['Halfway',3],['Tip out',6]])],
      paste:['Lift tube','Lift the seal out of the fins',
        'Keep the tube tipped forward. Change grip to the sides of the closed cap. Lift just clear of the fins before drawing it out.',
        'The example assumes a secure cap. Keep hold of the tube if its lid could come off. The grip change is separate from the tilt.',
        motion('Take out the tube',0,[['Reach',-20],['Pinch',0],['Clear fins',17],['Pull free',77]])],
      brush:['Brush','Lead with the head',
        'With the paste out, take the handle above the switch. Lift a little. Tip the head towards you, raise the handle out of the socket and pull it forward.',
        'The upper edge blocks a long straight lift. The tested path starts with 1.5 mm of lift and 5° of tilt. Keep the loose heel supported.',
        motion('Free the brush',25,[['Reach',-20],['Hold',0],['Tilt head',25],['Lift',53],['Pull free',113]])],
      closed:['Closed','One band around both halves',
        'The wide edge sits at the top. Check that the band rests between the bumps on both sides. The outside measures 264 × 111 × 58 mm including the band.',
        'The band is removable. Try pulling at both ends of the closed shells before trusting it in a bag.'],
      open:['Loaded','Both items in view',
        'Rest the assembled brush in the round socket on your right. Its bristles face you. The toothpaste goes seal down between the two fins.',support],
      empty:['Empty','Take the soft heel out to dry',
        'The red insert rests on the bottom lip. It comes away in one piece. Fit it with the round socket on the tall side and the two fins on the short side.',
        'Clean behind the ribs, under the band and around the soft cup. Dry the parts separately.']
    }
  }
}

const builds=new Map()
async function model(name){
  if(!builds.has(name)){
    const response=await fetch(new URL('./dental-'+name+'.json',import.meta.url))
    if(!response.ok)throw Error('Missing viewing mesh')
    builds.set(name,handling(name,await response.json()))
  }
  return builds.get(name)
}

let family,key,value,reverse,build,action,pending,route=0
function caption(){
  return [cases[family].name,action[1],action[4]&&$('position').value,reverse&&'Other side'].filter(Boolean).join(' · ')
}
function fragment(){
  const q=new URLSearchParams({do:key})
  if(action[4])q.set('at',value)
  if(reverse)q.set('back','1')
  return [family,q]
}
function show(params,keep=false){
  const pose=build(key,value)
  $('travel').value=value
  $('position').value=pose.text
  $('rear').setAttribute('aria-pressed',String(reverse))
  for(const button of $('actions').children)button.setAttribute('aria-pressed',String(+button.dataset.at===value))
  view.show(display(pose,caption(),reverse),params,keep)
}
function update(at){
  value=at
  show(null,true)
  view.replace()
}
function reset(){
  reverse=false
  show()
  view.replace()
}
const view=linkView({name:'Dental travel cases',caption,fragment,reset,ready:()=>pending})
$('rear').onclick=()=>{
  reverse=!reverse
  show()
  view.replace()
}
$('travel').oninput=e=>update(+e.target.value)
function steps(spec){
  $('steps').replaceChildren()
  for(const [id,[label]] of Object.entries(spec.steps)){
    const a=document.createElement('a')
    a.href='#'+family+'&do='+id
    a.textContent=label
    if(id===key)a.setAttribute('aria-current','step')
    $('steps').append(a)
  }
  $('steps').hidden=false
  $('heading').textContent=action[1]
  $('description').textContent=action[2]
  $('note').textContent=action[3]
  const control=action[4]
  $('controls').hidden=!control
  $('actions').replaceChildren()
  if(!control)return
  $('travel').min=control.stops[0][1]
  $('travel').max=control.stops.at(-1)[1]
  $('legend').textContent=control.legend
  for(const [label,at] of control.stops){
    const button=document.createElement('button')
    button.textContent=label
    button.dataset.at=at
    button.onclick=()=>update(at)
    $('actions').append(button)
  }
}

async function load(){
  const stamp=++route
  const [name,...args]=location.hash.slice(1).split('&')
  if(family&&name&&name!=='wrap'&&name!=='pods')return
  const target=name==='wrap'||name==='band-files'?'wrap':'pods'
  const params=new URLSearchParams(args.join('&'))
  const spec=cases[target]
  const next=await model(target)
  if(stamp!==route)return
  family=target
  key=Object.hasOwn(spec.steps,params.get('do'))?params.get('do'):Object.keys(spec.steps)[0]
  build=next
  action=spec.steps[key]
  for(const id of ['pods','wrap']){
    $('compare-'+id).href='#'+id
    if(id===family)$('select-'+id).setAttribute('aria-current','page')
    else $('select-'+id).removeAttribute('aria-current')
  }
  $('cases').hidden=$('watch').hidden=$('trialView').hidden=false
  $('caseName').textContent=spec.title
  $('lead').textContent=spec.lead
  $('hint').textContent='Drag to turn'
  $('play').href=spec.player+'#play=all'
  $('inspect').href=spec.player+'#view='+spec.inspect
  $('inspect').textContent=spec.inspectLabel
  $('trialView').href=spec.player+'#view='+spec.trial
  $('trialView').textContent=spec.check
  const guide='https://github.com/arthow4n/vibe-modelling-3d/blob/master/model/dental_'+family+'/README.md'
  $('record').href=guide
  $('record').textContent='Print, pack and clean'
  $('files').href=guide+'#'+spec.files
  $('share').hidden=false
  steps(spec)
  const n=Number(params.get('at'))
  value=action[4]?.start??0
  if(action[4]&&params.has('at')&&Number.isInteger(n)&&n>=+$('travel').min&&n<=+$('travel').max)value=n
  reverse=params.get('back')==='1'
  show(params)
  if(['compare','trial','band-files'].includes(name))$(name).scrollIntoView()
  else if(name===target&&!params.size)window.scrollTo(0,0)
}
function navigate(){
  pending=load().catch(()=>{
    for(const id of ['cases','watch','steps','controls','trialView','share','tools'])$(id).hidden=true
    document.querySelector('canvas').hidden=true
    $('poster').hidden=false
    $('hint').textContent='Still image · Screw-top pods'
    $('record').href='#trial'
    $('record').textContent='Trials and print settings'
    $('message').textContent='The hand view could not load. The assembly players and trial files are below.'
  })
}
window.addEventListener('hashchange',navigate)
navigate()
