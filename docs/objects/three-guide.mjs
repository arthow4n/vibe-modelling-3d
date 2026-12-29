import {types,names,level,spanLimit} from './three-model.mjs'
import {gauges} from './three-seating.mjs'
import {instructions} from './three-build.mjs'
import {size} from './three-scenes.mjs'

export const pages={case:'Case',pickup:'Pickup',cut:'Contact',joint:'Joints',hold:'Hold',mount:'Mount',build:'Assemble',compare:'Compare'}
export const picking=page=>page==='pickup'||page==='cut'
export const label=type=>names[types.indexOf(type)]
const contactLabels={
  straight:'Straight from USB',pull:'Pull towards USB',low:'Flatter hand',level:'Stay level with the back',diagonal:'Hand at +22°',other:'Hand at −22°',
  skew:'Swivel at +22°',opposite:'Swivel at −22°',ajar:'Partly raised',
  high:'Above the well · stops',crosswise:'Across 90° · stops',
  reverse:'Reversed · stops',sweep:'Reversed · turn and retry',
  skim:'Finger 0.6 mm higher',offset:'Hand 5 mm to the right'}
const spanLabels={diagonal:'Hand and arch at 22°',skew:'Shoulder at +50° · turns',
  opposite:'Shoulder at −50° · turns',reverse:'Reversed · opens',long:'Extra space · full travel',
  rub:'Across 90° · turn and retry',offset:'2.5 mm right · recentre',drift:'2.5 mm right · blocked'}
const namesForHold={right:'Adjust · right hand',left:'Adjust · left hand',brace:'Four fingers braced',edge:'Index on sloping edge'}
const comparisonPoses=[['Folded',0],['Part open',32],['Deployed',100]]
export const blocked=(v,path)=>path==='high'||path==='crosswise'||path==='reverse'&&v!=='span'||path==='level'&&v!=='bow'
export function menu(page,v,data){
  if(picking(page)){
    const o=v==='span'?{...contactLabels,...spanLabels}:contactLabels
    return Object.keys(data[v]).map(p=>[p,o[p]])
  }
  if(page==='mount')return gauges.map(({name},i)=>[String(i),i===2?name+' · down 15':name])
  if(page==='hold')return Object.entries(namesForHold).filter(([p])=>p!=='edge'||v!=='span')
  return []
}

export function controls(page,v,path,data){
  const turn=page==='compare'||page==='case'||page==='mount'
  const span=v==='span'
  if(picking(page)){
    const {at,poses}=data[v][path],end=poses.length-1
    const buttons=[['Start',0]]
    if(path==='rub')buttons.push(['Miss',poses.findIndex(p=>p.contact)],
      ['Press',poses.findIndex(p=>p.shear)],['Turn',poses.findIndex(p=>p.shear&&p.angle<=45)],
      ['Lift off',poses.findLastIndex(p=>p.shear)+1])
    if(path==='sweep')buttons.push(['Miss',14],['Turn',37],['Side',57],['Reach again',82])
    if((path==='skew'||path==='opposite')&&span)buttons.push(['Turn',poses.findIndex(p=>p.steering)])
    if(at===end)buttons.push(['Stop',at])
    else{
      buttons.push(['Touch',at],['Lift',at+(span?7:5)])
      if(path!=='pull')buttons.push(['Under',at+(span?18:13)])
      const through=span?poses.findIndex(p=>p.curl>0)-1:-1
      if(path==='pull')buttons.push(['Through',span?through:poses.findIndex(p=>p.fold===95)],
        ['Pad',poses.findIndex(p=>p.pads)],['Brace',poses.findIndex(p=>p.pads?.length===3)],['Edges',end])
      else if(through>0&&through<end)buttons.push(['Through',through],['Curl',end])
      else buttons.push([path==='drift'?'Stop':'Through',end])
    }
    const views=page==='pickup'?{close:'Close',rear:'Back',side:'Edge',whole:'Whole hand'}:{}
    if(page==='pickup'&&path==='pull')views.tips='Fingertips'
    return {start:path==='pull'?poses.findIndex(p=>p.pads):path==='rub'?poses.findIndex(p=>p.shear):at,slider:'Reach',step:1,end,buttons,views}
  }
  if(page==='compare')return {start:0,turn,buttons:comparisonPoses,views:{rear:'Rear faces',side:'Profiles'}}
  if(page==='hold')return {start:0,buttons:[],...(['right','left'].includes(path)?{
    slider:'Adjust',step:1,end:20,buttons:[['Read',0],['Turn',10],['Photo',20]]}:{}),
    views:{rear:'Back',screen:'Screen',landscape:'Landscape',side:'Edge',whole:'Whole hand'}}
  if(page==='build')return {start:0,buttons:instructions(v).map(([name],i)=>[name,i]),views:{}}
  if(page==='mount')return {start:0,turn,buttons:[['Seated',0],['Lift off',18]],
    views:{plan:'Supports',side:'Edge',model:'3D'}}
  const views=turn?{model:'Oblique',rear:'Back',side:'Edge',joint:'Closer'}:{}
  return span?{start:0,slider:'Foot travel',step:.1,end:spanLimit*2,turn,views,
    buttons:[['Folded',0],['One end',spanLimit],['Both ends',spanLimit*2]]}:
    {start:0,slider:'Fold',step:1,end:110,turn,views,buttons:[['Folded',0],['Part open',25],['Upright',90]]}
}

const primers={
  bow:['Bow · fixed hinge','The pad drops into the smooth well. Forward pressure high on the rounded outside edge turns the hoop directly.','The simplest grip has the least material above the back. A grazing finger can slide over it. A flat disc can tip.'],
  glide:['Glide · sliding hinge','Push the whole hoop towards the camera. The two heels ride up ramps as the axle slides 3.6 mm. The finger takes over from underneath.','Try this one first. Look for a jam when you push off centre. Check that the pin goes home when you fold the loop down.'],
  span:['Span · two entrances','Push the sleeve from either end. One pair of feet slides inward, raising the arch. The finger then lifts while the other feet move in.','The sleeve centres again at full height. Try it reversed. Watch for a jam across the lane, pinching and lint in the tracks.']
}
const risk={
  bow:'The raised rim is easy to find, but high sliding friction can hold it shut.',
  glide:'The example keeps the heels on the ramps up to 17°. The pin can also slide back after the hoop lifts clear.',
  span:'The example holds the sleeve at one roll angle. Real rolling, drag and fabric pressure can change the first contact.'}
function pickupText({v,at,path},p,touch){
  const span=v==='span'
  const pathName=(span?spanLabels[path]:null)||contactLabels[path]
  const caution='The skin you see supplies the contact. The pose and direction are chosen. The phone stays still. Fabric and pad compression are unknown.'
  if(at<touch){
    if(p.shear)return ['Press and turn on top',
      'The same spot on the middle finger follows one spot on the shoulder. Skin friction has to carry the turn. The arch stays down.',
      'With a 1 N press and 0.30 N tangential push at 26 mm, the most this can turn against is 7.8 N mm. A damp pad or tight bearing can slip or stall.']
    if(path==='rub'&&p.contact)return ['A crosswise stop',
      'The finger meets the shoulder. A straight push here gives the sleeve no lift.',
      'This second attempt uses the top of the shoulder. It needs space to turn and come back.']
    if(path==='rub'&&p.angle===0)return ['Let go and reach again',
      'The hand comes back towards USB to enter the lane. The quarter turn took 26 mm of sideways movement at the contact.',
      'The example assumes the swivel stays there when released. A shorter sweep can still leave the shoulder in the way.']
    if(path==='rub'&&p.open!==undefined)return ['Reach onto the shoulder',
      'The sleeve is out of reach from this side. Bring the pad onto the broad flat above the obstruction.',
      'Turning the grip this way takes a separate stroke. Try the ordinary crosswise start to see where it stops.']
    if(p.steering)return ['Turn on contact',span?
      'The pad presses the angled shoulder. The resulting torque turns the tunnel nearer to USB. The bar is still down.':
      'The pad presses the outside of a leg. It turns the carrier while holding the loop shut. The hand stays pointed towards the camera.',
      'This assumes low turning resistance during the push. With more drag, the phone may move instead.']
    if(path==='sweep'&&at>=14)return ['A second attempt',at<37?
      'The first stroke meets the fixed slope. The hand lifts and reaches for the outer side of a leg.':
      'The loop stays put after the sweep. The hand comes back around to approach its free end.',
      'This recovery takes about 52 mm of lateral movement. It may be impractical in a tight pocket.']
    return ['Reach from the USB end',pathName+'. The middle finger approaches the outside along the back. The camera lies deeper in the pocket.',
      path==='ajar'?'This example assumes the partly open grip stays there until contact.':caution]
  }
  if(blocked(v,path))return ['The stroke stops here',path==='high'?
    'The finger is '+(v==='bow'?'3.4':span?'1.5':'2')+' mm higher. It meets the upper curve and pushes the grip closed.':
    path==='level'?'The finger skims across the well. This high contact presses the grip shut. Bow catches the same level approach in the model.':
    span?'The finger meets a shoulder. The sleeve receives no opening push.':
    'The finger hits the far slope of the well. It has not reached the loop. Try the separate turn and retry example.',
    'A straight low stroke fails in this orientation. A real hand could change course or turn the swivel.']
  const after=at-touch
  if(path==='pull'){
    if(p.pads?.length===5)return ['Grip the two edges',
      'The same hand closes the thumb and little finger on the sides. The grip still bears on the middle finger. Try the cut across both edges.',
      'With no backing this pose could balance 2.8 N at assumed friction 0.50. It failed at 0.25. Try the handover over a cushion.']
    if(p.pads?.length===3)return ['Brace with two neighbours',
      'The index and ring fingers now press the back. The model can balance a pull towards USB while the screen rim slides against a leg.',
      'Lose that backing and this pose fails at assumed friction 0.50. Try taking the edges before the dummy leaves your pocket.']
    if(p.pads)return ['Can the middle finger pull?',
      'The finger touches twice. It presses up inside the grip and down on the back. Gravity pulls towards the camera.',
      span?'A balance needs about 10 N against a leg in one friction example. With no backing it fails. Try Brace and Edges.':
        'With a free swivel these contacts fail at assumed friction 0.50. Some drag can help against a leg. Try Brace and Edges.']
    if(p.fold>95||span&&p.curl>=.5)return ['Reach for the back',
      span?'The tip advances a little farther with the far feet almost unloaded. A little drag must hold them still.':
        'The hoop swings another 10° as the finger reaches 8 mm farther and curls towards the back.',
      'This assumes the phone stays put. The force tests start only when the pad touches the back.']
  }
  if(path==='level'&&at<=touch+6)return ['Catch above the well',
    'The pad stays level with the ordinary back. Bow reaches high enough to meet it above the hinge and start turning.',
    'Try the same approach on Glide and Span. Both need the pad to follow the floor down.']
  if(path==='long'&&after>=24)return ['Full travel needs room',
    'The far feet reach their inner stops as the hand rolls. This path puts the thumb well beyond the screen plane alongside the case.',
    'A leg can block this. The straight reach keeps the whole hand on the back side of the screen lip and lets the far feet stop earlier.']
  if(path==='low'&&after<9)return ['Approach with a flatter hand',
    'The fingers straighten a little at the knuckles. The hand rolls 5°. The same skin still supplies the contact.',
    'The lower cut in Contact looks along the case from USB. The hand needs more space as the grip rises.']
  if(span){
    if(p.block)return ['A neighbouring finger hits the link',
      'The hand is 2.5 mm to the right. The middle finger drives the sleeve but another finger meets the outside arm. The reach stops here.',
      'Try the recentred path. It starts at the same offset and moves the whole hand back to the middle during the first lift.']
    if(p.curl)return ['Curl against the sleeve',
      'As the middle finger bends, its pressure changes direction. The nearer feet stay at their stop. The far feet can slide back out and the sleeve follows the finger.',
      'This assumes free tracks. The finger still needs a secure purchase on the print. Try pulling towards USB as well as out from the back.']
    if((p.usb>0&&p.camera>0)||p.usb+p.camera>=spanLimit)return ['Lift as the finger passes through',
      'The first pair has reached its stop. The back of the finger lifts the sleeve and the far feet move in. The finger straightens to clear the opening.',
      'A forward push alone can stall here. The drive on the far feet fades before their inner stops. Try this on a backed sample.']
    return [after?'Raise the arch':'Touch the outside of the sleeve',
      'The near feet can move towards the centre while the far feet stay out. The sleeve rises and moves away from the finger.',
      path==='diagonal'?'This diagonal keeps the hand aligned with the lane. Choose a 50° shoulder to see steering.':
        path==='offset'?'Here the hand moves 2.5 mm back towards centre during the lift. The blocked example holds its line.':
        path==='drift'?'The hand stays 2.5 mm to the right. Keep an eye on the adjacent finger.':risk.span]
  }
  if(path==='offset'&&Math.abs(p.force?.[0])>.8)return ['The pad meets the side',
    'The finger is inside the loop. It presses mainly sideways on a leg. Only a small part of the push still lifts the hoop.',
    'This path holds the swivel still. A loose swivel can turn under this load. Try moving back towards the middle.']
  if(p.fold>18)return [p.fold>80?'Curl into the hoop':'Pass under the rim',
    'The back of the finger now presses on the underside. The ring can fold freely. The hand lifts as it advances.',risk[v]]
  if(at===touch)return ['Reach the outside edge',v==='glide'?
    'The pad touches the loop. Pushing forward can send both heels up the ramps.':
    'Forward pressure here acts above the pin. The finger has room to touch the lower curve because it sits in the well.',
    path==='ajar'?'This grip was already 12° open at contact.':caution]
  return [v==='glide'?'Slide and lift':'Roll up the outer curve',primers[v][1],risk[v]]
}

export function guide(s,shot,data){
  const {v,page,at,path,angle,look}=s
  const p=shot.state
  const span=v==='span',name=label(v)
  const height=(level(v)+10).toFixed(2)
  let title,text,note,read='',hint='Drag to turn'
  if(picking(page)){
    const r=data[v][path]
    ;[title,text,note]=pickupText(s,p,r.at)
    read=(at+1)+' / '+r.poses.length+' · '+(p.steering?'Swivel '+Math.round(p.angle)+'°':size(v,p))
    if(page==='cut')hint=p.pads?'Orange circles mark contacts · Both cuts use the visible hand':p.block?'Two contacts · The lower cut looks across the phone':p.point?'Orange ring marks the touch · Sections in mm':'Between contacts · Sections in mm'
  }else if(page==='case'||page==='joint'){
    if(page==='case'){
      ;[title,text,note]=primers[v]
      hint=height+' mm folded · '+(span?'63.4':'64.2')+' mm from USB to pivot'
    }else{
      title=span?'Studs run below the rails':v==='glide'?'Two sliding followers':'One fixed pin'
      text=span?'The round feet run on a backed sheet. The tapered studs bear against the sloping roofs under pull. A formed head holds each end of the sleeve pin.':
        'A 42 mm filament pin runs through both cheeks. The case mouth limits sideways drift.'+(v==='glide'?' The lower cut follows one ramp.':' The underside of each leg seats on the carrier.')
      note='The broad flange pulls against a soft ledge with '+(span?'4.01':'5.36')+' mm nominal overlap. The shield needs continuous backing. An angled pull can still peel the lip.'
      hint='Dark case · Teal carrier · Copper pin'
    }
    read=span?at.toFixed(1)+' mm · '+size(v,p):size(v,p)
  }else if(page==='compare'){
    title='Four grips at one scale'
    text=(look==='side'?'Top to bottom':'Left to right')+' — broad plate, Bow, Glide, Span. Turn and fold all four together.'
    note='The broad plate is thinnest. Bow uses the least material above the case. Glide has the lowest profile of the three new designs.'
    hint='Folded thickness in mm\nPlate 14.76 · Bow 17.70 · Glide 16.10 · Span 17.75'
  }else if(page==='mount'){
    const mm=x=>Number.isFinite(x)?(x>=0?'+':'')+x.toFixed(1)+' mm':'no supporting area'
    title=shot.fit.all.margin>0?'Centre inside the supports':'The face can rock'
    text='Margin with all parts '+mm(shot.fit.all.margin)+'. With only the carrier and fixed inserts, '+mm(shot.fit.fixed.margin)+'.'
    note=(at?'Raised 18 mm. At rest, face to glass ':'Nominal face to glass ')+shot.height.toFixed(2)+' mm. The coil centre is estimated. A proud seam or loose seat can change contact. Magnetic hold and charging are untested.'
    if(look==='plan')hint='Dashed gauge · Amber outline includes grip · Teal excludes grip'
  }else if(page==='hold'){
    const loaded=path==='brace'||path==='edge'
    title=loaded?'Touch with four fingers':'Turn from reading to a photo'
    text=path==='edge'?'The index presses a slope. This posture could balance none of six test loads at assumed friction 0.5.':
      loaded?'The middle finger pulls up and three fingers bear down. Static balance was possible in '+({bow:5,glide:6,span:4})[v]+' of six directions at assumed friction 0.5.':
      'In this loose fit study the thumb lifts and returns as the open grip turns 32°. The fingers clear both estimated camera views.'
    note=loaded?'No thumb force. The result changes with friction, grip and hand size. No load rating.':
      'These positions show reach without weight. There is a gap under the grip. Choose the braced pose to see contact.'
    read=(at*1.6).toFixed(1)+'°'
  }else{
    const list=instructions(v)
    title=(at+1)+' / '+list.length+' · '+list[at][0]
    text=list[at][1]
    note=at===list.length-1?'Keep the dummy for pulling and turning. Allow '+(span?16:4)+' mm from USB to the trial frame. Fill that step with 3.4 mm of card.':
      'Rigid trial snapshots. Check the bores with scrap first. '+(span?
        'Play Trial to follow each stud under its rail.':'These views show the flat pinning option. Play Trial to see the pin go in with the hoop upright.')
  }
  const scenario=menu(page,v,data).find(([key])=>key===path)?.[1]
  const comparison=page==='compare' && comparisonPoses.find(([,value])=>value===at)?.[0]
  const caption=[comparison?'Broad plate, Bow, Glide and Span':name+' · '+pages[page],
    scenario,comparison||read||title,angle?'Swivel '+angle+'°':''].filter(Boolean).join(' · ')
  return {title,text,note,hint,caption,read}
}
