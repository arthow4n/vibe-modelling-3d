import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {loadModel} from './use-model.mjs'
import {section,endSection} from './sunglasses.mjs'

const $=id=>document.getElementById(id)
const tabs=Array.from($('steps').querySelectorAll('a'))
const initial=[$('heading'),$('description'),$('note')].map(e=>e.textContent)
const pages={
  box:{at:1,buttons:[['Shut',0],['Loaded',1],['Lined',2],['Bare',3]]},
  open:{at:0,buttons:[['Reach',-26],['Grasp',0],['Guide',39],['Upright',87],['Let go',117]],range:[-26,117,'Opening']},
  end:{at:6,buttons:[['At rest',0],['Lift 1°',1],['Lift 6°',6]],range:[0,8,'Lid angle']},
  take:{at:0,buttons:[['Reach',-42],['Pinch',0],['Lift out',47]],range:[-42,68,'Take the frame']},
  fit:{at:13,buttons:[['Shut',0],['Passing',13],['Clear',35]],range:[0,35,'Lid angle']},
  compare:{at:0,buttons:[['Both',0],['Printed case',1],['Two-thumb case',2]]},
  trial:{at:0,buttons:[['Flat',0],['At stops',1],['Folded',2],['Full plate',3]]}
}
const pressed=(button,on)=>button.setAttribute('aria-pressed',String(on))
const number=(p,k,min,max,defaultValue)=>{
  const raw=p.get(k),v=Number(raw)
  return raw&&Number.isInteger(v)&&v>=min&&v<=max?v:defaultValue
}
const load=async file=>{
  const r=await fetch(new URL(file,import.meta.url))
  if(!r.ok)throw Error('Missing viewing mesh')
  return unpack(await r.json())
}

function start(source) {
  const {meshes,build}=source
  let key='box',at=1,pose=1,back=false,zoom=false,action='',detail
  let cut,ready
  const hash=()=>{
    const p=new URLSearchParams()
    if(at!==pages[key].at)p.set('at',at)
    if(back)p.set('back','1')
    if(key==='fit'){
      if(pose!==1)p.set('pose',pose)
      if(zoom)p.set('zoom','1')
    }
    return [key,p]
  }
  const link=linkView({usage:()=>source,name:'Sunglasses case with a two-thumb latch',fragment:hash,
    ready:()=>ready,
    caption:()=>$('heading').textContent+(action?' · '+action:''),
    reset:()=>{back=false;draw();link.replace()}})
  function change(n,keep=true) {
    // An action on the current object cancels a late comparison request.
    serial++
    const stay=keep&&link.hasCamera()&&key!=='fit'
    at=n
    if(key==='compare'&&!n)back=false
    draw(null,stay)
    link.replace()
  }
  function text(heading,description,note) {
    $('heading').textContent=heading
    $('description').textContent=description
    $('note').textContent=note
  }
  function fit() {
    cut??=section(meshes)
    const result=cut(pose,at)
    const clash=result.sweep<0
    // Actual section at this angle. Colour the overlap by clipping one path
    // against the other. See sweep.mjs for the full-frame triangle check.
    for(const id of ['lower','foot','rim','arms','lens','cover','upper']){
      $(id).setAttribute('d',result[id])
    }
    $('cut-rim').setAttribute('d',result.rim)
    $('touch').setAttribute('d',result.upper)
    const hit=clash&&at>=4&&at<=15
    $('spot').setAttribute('visibility',hit?'visible':'hidden')
    $('spot').setAttribute('cx',-35.3)
    $('spot').setAttribute('cy',54.2)
    $('plan').setAttribute('viewBox',zoom?'-49 -70 36 37':'-61 -118 125 130')
    $('detail').textContent=zoom?'Whole box':'Front edge'
    $('hint').textContent=hit?'Liner crosses the rim':'Side section · front at left'
    $('hint').style.color=hit?'#972c0a':''
    $('static').textContent=result.shut.toFixed(2)+' mm clear'
    $('moving').textContent=Math.abs(result.sweep).toFixed(2)+' mm '+(clash?'overlap':'clear')
    $('moving').classList.toggle('warn',clash)
    for(const ctl of $('poses').children)pressed(ctl,+ctl.dataset.pose===pose)
    const label=['Resting','Tipped','Turned round'][pose]
    action=label+' · '+at+'°'
    text(['Glasses resting on the liner',hit?'The lid liner hits the frame':clash&&at<=3?'The tilted frame fits when shut':'Watch the front edge of the lid','Reversing the glasses clears the lid'][pose],
      ['Both rims and one folded arm rest on the bottom. Try tipping the frame forward on its arms.',
        'Tilted forward 12°, the frame fits when shut. The lid liner crosses the raised rim between 4° and 15° as the lid closes. Turn the glasses round to move that rim away from the front edge.',
        'Same 12° tilt, lenses facing the hinge. The moving edge now passes the arms. Check your own frame before closing.'][pose],
      'Gold shows the soft liner. The cut is 18 mm off centre and shows the actual liner edge. The figures give the smallest sampled gaps over the whole frame, assuming the liner reaches the seam.')
  }
  function describe(){
    const moving='The hands follow a preset path. The springs stay rigid in this view. Opening effort and lid balance are estimates.'
    const pick='This is an illustrative 40 g frame. No support from the lenses was assumed. The real frame may sit differently.'
    if(key==='box'){
      if(at===1)text(...initial)
      else if(!at)text('Where the front latch sits','The two tabs shield the latch and give your thumbs a place to push. At the back, the stops extend about 7 mm beyond the wall.',
        '164 × 96 × 69 mm including the catch and stops. Compare the 106 mm depth of the printed case.')
      else if(at===2)text('Two matching soft cups','Each liner sits half a millimetre below the join. Keep the edges smooth and use no more than 0.20 mm of tape.',
        'The liners from the printed case (S16) fit in CAD. Leave them in the working case if taking them out would risk damaging them.')
      else text('A single print with moving parts','Two pivots, two stops and a pair of small springs in the lower lip. Both halves print flat, side by side.',
        'Open and close the bare shell first. Only install the liners once the lid holds and the catch works.')
    }
    if(key==='open'){
      action=at<0?'Reaching':at>87?'Letting go':at+'°'
      text(at<0?'Cup the base':at<=3?'Push the upper tab up':at<60?'Follow the lid up':at<=87?'Slow it with a finger':'Keep the base steady',
        at<0?'Reach across the top. Bring the lower fingers towards the middle of the base.':
          at<=3?'Hold the lower tab down with the left thumb and lift the upper tab with the right. Brace the back with your fingers.':
          at<60?'Let the fingers slide forward as you lift with your thumb. Leave the other hand under the box.':
          at<=87?'Bring the index finger opposite your thumb as the lid starts to fall away. Guide it gently to the stops.':
          'Once the lid can stand, move the right hand away. Leave the other hand in place to support the loaded case.',
        moving)
    }
    if(key==='end'){
      action=at+'°'
      text(at?'Fingers collide with the base':'The fingers clear the closed case',
        at?(back?'The lower two fingers wrap below the seam. Switch to the cut to see what happens if they follow the lid.':
            'Red shows where the fingers run into the base. Reach over the lid to keep the fingers above the join.'):
          'Two fingers wrap below the join. Try lifting with the hand in that position.',
        'Rejected grip. This pose follows the lid rigidly. The side cut shows the horizontal gap at the little finger, 78 mm from centre. Skin could yield or slide.')
    }
    if(key==='take'){
      action=at<0?'Reaching':at?at+' mm lift':'At the rim'
      text(at<0?'Reach from above':at?'Lift clear of the case':'Grasp the rim near the bridge',
        at<0?'Let the lid rest against the stops. Open the thumb and index finger over the rim near the bridge.':
          at?'Keep the frame level until the folded arms are clear. Set it back with both arms down and the rims on the liner.':
          'Pinch the upper rim near the bridge. A grip at the corner can let the far end swing into the box.',
        pick)
    }
    if(key==='compare'){
      text(['The two-thumb case is nearly 10 mm shallower','Original case (E) · 105.82 mm deep','Two-thumb case · 96 mm deep'][at],
        ['Tan shows the printed case with its pull loop. Teal shows the two-thumb design. Both have the same interior. Select each to compare the latch and hinges.',
          'The front loop hooks over a separate insert. The big hinges project 14.3 mm beyond the back. Keep this case for its proven closure.',
          'The stops project 7.4 mm, just past the smaller pivots. Two short springs sit inside the front lip. Try the test piece before committing to this catch.'][at],
        'Same scale. Both are 164 mm long and 69 mm tall. Compare their backs at the same angle by switching between the two solo views.')
    }
    if(key==='trial')text(['Test the hinges and latch together','Fold past the two stops once','Check that the latch holds','Full case on the print bed'][at],
      ['Keep the two halves together. Let them cool and clear strings from both pivots. This 70 g test piece keeps the full distance from the hinges to the latch.',
        'Hold both ends evenly and start closing like a book. Expect some resistance. Stop for whitening, jamming or one side moving ahead of the other.',
        'Both halves should sit flush. Try a gentle pull, then use both thumb pads. Reject a false click or a catch that needs a nail.',
        'Only print this after the trial. Place both outer faces down as shown. No assembly, separate pins or support material.'][at],
      ['The trial has narrower hinge spacing. It cannot establish full lid balance or resistance to crushing.',
        'Illustrated at 118°. The rigid surfaces overlap here. The real stops have to flex during the first fold. Keep fingers away from the pivots.',
        'After the first fold, open the lid only to the upright stops. Forcing it back to flat can damage the stops.',
        'Orca estimates 200 g and 5 h 04 min. Verify the pivots and lid both before and after fitting the liners.'][at])
  }
  function draw(params=null,keep=false){
    action=''
    const flat=key==='fit',finger=key==='end'&&!back
    $('grip').toggleAttribute('hidden',!finger)
    for(const id of ['poses','room','detail'])$(id).hidden=!flat
    $('plan').toggleAttribute('hidden',!flat)
    $('hint').style.color=''
    $('hint').textContent='Drag to turn'
    const {range}=pages[key]
    $('motion').hidden=!range
    for(const button of $('actions').children)pressed(button,+button.value===at)
    $('reverse').hidden=!(key==='open'||key==='end'||(key==='compare'&&at))
    $('reverse').textContent=key==='end'?(back?'See the cut':'Whole grip'):back?(key==='compare'?'From above':'See the front'):'See the back'
    $('other').hidden=key!=='open'&&key!=='end'
    $('other').textContent=key==='end'?'Show the grip over the lid':'Why the end grip fails'
    $('other').href=key==='end'?'#open':'#end'
    if(flat){
      link.show(null)
      fit()
    }else if(finger){
      link.show(null)
      describe()
      const {gap,base,cover,hand}=endSection(meshes,at)
      for(const [id,d] of Object.entries({bottom:base,'cut-base':base,top:cover,skin:hand,clash:hand})){
        $(id).setAttribute('d',d)
      }
      $('bump').setAttribute('visibility',gap<0?'visible':'hidden')
      $('hint').textContent=Math.abs(gap).toFixed(2)+' mm '+(gap<0?'overlap':'clear')
      $('hint').style.color=gap<0?'#972c0a':''
    }else{
      describe()
      const scene=build(key,at,back)
      scene.alt=$('heading').textContent+'. '+$('description').textContent
      link.show(scene,params,keep)
    }
    if(range){
      $('label').textContent=range[2]
      $('travel').value=at
      $('readout').textContent=flat?at+'°':action
      $('travel').setAttribute('aria-valuetext',action)
    }
  }
  function configure(page,params){
    key=page
    const {range,buttons,at:defaultValue}=pages[key]
    at=number(params,'at',range?range[0]:0,range?range[1]:buttons.length-1,defaultValue)
    pose=number(params,'pose',0,2,1)
    back=(key==='open'||key==='end'||(key==='compare'&&at>0))&&params.get('back')==='1'
    zoom=params.get('zoom')==='1'
    for(const tab of tabs){
      if(tab.hash==='#'+(key==='end'?'open':key))tab.setAttribute('aria-current','page')
      else tab.removeAttribute('aria-current')
    }
    $('actions').replaceChildren()
    for(const [text,n] of buttons){
      const b=document.createElement('button')
      b.value=n
      b.textContent=text
      b.onclick=()=>change(n,!!range||key==='end'||(key==='compare'&&at&&n))
      $('actions').append(b)
    }
    if(range){
      $('travel').min=range[0]
      $('travel').max=range[1]
    }
    $('steps').hidden=$('controls').hidden=$('share').hidden=false
    draw(params)
  }
  let serial=0
  async function route(initial=false) {
    const token=++serial
    const [page,...args]=location.hash.slice(1).split('&')
    if(!Object.hasOwn(pages,page)&&!initial)return
    if((page==='compare'||page==='trial')&&!meshes.oldBase) {
      $('message').textContent='Loading the comparison…'
      try{
        detail??=load('sunglasses-comparison.json')
        Object.assign(meshes,await detail)
      }catch{
        detail=null
        if(token!==serial)return
        if($('controls').hidden)configure('box',new URLSearchParams())
        $('message').textContent='This view could not load. The comparison and trial notes are below.'
        return
      }
      if(token!==serial)return
    }
    configure(Object.hasOwn(pages,page)?page:'box',new URLSearchParams(args.join('&')))
  }
  $('travel').oninput=e=>change(+e.target.value)
  $('reverse').onclick=()=>{back=!back;change(at,false)}
  for(const ctl of $('poses').children)ctl.onclick=()=>{pose=+ctl.dataset.pose;change(at)}
  $('detail').onclick=()=>{zoom=!zoom;change(at)}
  for(const a of document.querySelectorAll('a[href^="#"]')){
    if(!Object.hasOwn(pages,a.hash.slice(1).split('&')[0]))continue
    a.addEventListener('click',e=>{
      if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return
      if(a.hash===location.hash)route()
      if(a.closest('#evidence'))document.querySelector('.product').scrollIntoView()
    })
  }
  window.addEventListener('hashchange',()=>{ready=route()})
  ready=route(true)
  return ready
}

loadModel('sunglasses-shell').then(start).catch(()=>{
  for(const id of ['steps','share','controls','tools','detail'])$(id).hidden=true
  for(const id of ['plan','grip'])$(id).setAttribute('hidden','')
  document.querySelector('canvas').hidden=true
  $('poster').hidden=false
  $('message').textContent='Showing stills. The opening sequence and print notes are below.'
})
