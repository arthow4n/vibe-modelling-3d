// The two backs use the same camera. Change only the model while comparing.
import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {rested} from './shades.mjs'

const $=id=>document.getElementById(id)
const tabs=Array.from($('steps').querySelectorAll('a'))
const initial=[$('heading'),$('description'),$('note')].map(e=>e.textContent)
const captions={
  back:initial,
  printed:['Original hinges on the printed case',
    'The original hinges extend 14.32 mm beyond the back wall. The closed case is 105.82 mm deep. Switch to the slimmer hinges to see the proposed 98.75 mm depth from the same angle.',
    'Tan shows the printed design (E). Teal shows the unprinted revision. Both views are CAD renders.'],
  loop:['How the front latch releases',
    'Hold the base and pull the raised front loop away from the case. When the loop clears the small latch insert, lift the lid. Press the front closed until the loop catches again.',
    'The latch insert (keeper) and flexible loop match the printed design.'],
  open:['Both halves rest flat',
    'Lay the lid down. Take the frame by the rim, clear of the lenses. The liners leave 154.4 × 74.4 × 59.4 mm between their flat faces.',
    'The glasses illustrate the space. The liner geometry comes from the printed S16 pair.'],
  trial:['Test both hinges on one strip',
    'Print the strip flat as shown. Let it cool, then remove the brim and loose strands. Close both ends together, then open flat several times.',
    'Stop if the pins bind or wobble, or if the plastic whitens or splits. This trial can’t show how the full panels warp.'],
  plate:['Print the case open with the latch insert beside it',
    'Keep both halves together. Print the small insert on the right on its side. Select Latch to see where it goes. Slide the narrow end into the front slot with the ramp facing up.',
    'Leave supports off. Check the 12 mm span across the latch loop for sag before relying on the closure.']
}
const transform=(mesh,move)=>({points:mesh.points.map(move),faces:mesh.faces})
const flat=p=>transform(p,([x,y,z])=>[x,91.6-y,69-z])
const ink='#4c7174',tan='#ab8965'
const part=(name,mesh,color=ink)=>({name,mesh,color})
function start(m) {
  const bed=[part('body',m.base),part('lid',flat(m.lid))]
  const keeper=part('keeper',m.keeper)
  const shut=[bed[0],part('lid',m.lid),keeper]
  const old=[part('printed base',m.oldBase,tan),part('printed lid',m.oldLid,tan),part('keeper',m.keeper,tan)]
  const loaded=[...bed,keeper,part('lower liner',m.liner,'#e1b273'),
    part('upper liner',transform(m.liner,([x,y,z])=>[-x,91.6-y,z]),'#e1b273'),...rested()]
  const plate=[...bed,part('keeper',transform(m.keeper,([x,y,z])=>[129.9-z,y+44.1,5.5+x]))]
  const trial=[part('base strip',m.lower),part('lid strip',flat(m.upper))]
  const rear=[[-.5,1,.48],216,[0,0,34]]
  const side=[[1,.095,.075],150,[0,3.8,34],964/685]
  const views={
    back:[shut,'new',...rear],printed:[old,'old',...rear],
    loop:[shut,'loop',[.44,-1,.49],219,[0,0,34]],
    open:[loaded,'inside',[.26,-1,2.1],280,[0,46,14],960/770],
    trial:[trial,'hinge',[.43,-1,.61],115,[0,45.8,18]],
    plate:[plate,'bed',[.11,-1,1.81],284,[7,46,16],960/765]
  }
  let key='back',end=false
  const comparing=()=>key==='back'||key==='printed'
  const revision={status:$('status').textContent,size:$('size').textContent,title:$('caseName').textContent,guide:$('guide').href,summary:$('summary').textContent}
  const view=linkView({name:'Sunglasses case with slimmer hinges',caption:()=>captions[key][0],
    fragment:()=>[key,new URLSearchParams(end?'side=1':'')],reset:()=>draw()})
  function draw(params,keep=false) {
    const [parts,file,eye,span,target,aspect=960/650]=end?
      [views[key][0],key==='printed'?'orig':'end',...side]:views[key]
    const [heading,text,note]=captions[key]
    const printed=key==='printed'
    $('status').textContent=printed?'Printed E':revision.status
    $('size').textContent=printed?'Original size · 164 × 105.82 × 69 mm':revision.size
    $('caseName').textContent=printed?'Sunglasses case with original hinges':revision.title
    $('summary').textContent=printed?
      'The owner likes this case but finds the hinges bulky. Use Print files to make the original case E. Choose Slim hinges to see the proposed lid open or laid out for printing.':revision.summary
    $('files').href=printed?'#original':'#print'
    $('guide').href=printed?'https://github.com/arthow4n/vibe-modelling-3d/blob/master/model/sunglasses_case/notes/printing_and_design.md':revision.guide
    $('guide').textContent=printed?'Original E guide':'Slim hinge guide'
    $('heading').textContent=heading
    $('description').textContent=text
    $('note').textContent=note
    $('angles').hidden=!comparing()
    $('angles').style.marginTop='14px'
    $('switch').textContent=key==='printed'?'Show slimmer hinges':'Show original hinges'
    $('tip').textContent=end?'Look from behind':'Look along the hinge'
    for(const a of tabs){
      // Only the two back views have a matching pose for the printed case.
      a.hidden=printed&&a.hash!=='#back'&&a.hash!=='#printed'
      if(a.hash==='#'+key)a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
    const still='../images/sunglasses/e-'+file+'.webp'
    view.show({parts,eye,focus:{span,target,aspect},still,alt:heading+'. '+text},params,keep)
  }
  function route(first=false){
    const [id,...rest]=location.hash.slice(1).split('&')
    if(!first&&id&&!Object.hasOwn(views,id))return
    const params=new URLSearchParams(rest.join('&'))
    key=Object.hasOwn(views,id)?id:id==='original'?'printed':'back'
    end=comparing()&&params.get('side')==='1'
    draw(params)
  }
  $('switch').onclick=()=>{
    key=key==='printed'?'back':'printed'
    view.replace()
    draw(null,view.hasCamera())
  }
  $('tip').onclick=()=>{end=!end;view.replace();draw()}
  $('steps').hidden=$('share').hidden=false
  $('hint').textContent='Drag to turn'
  window.addEventListener('hashchange',()=>route())
  route(true)
}

fetch(new URL('sunglasses-e.json',import.meta.url)).then(async response=>{
  if(!response.ok)throw Error('Missing case')
  start(unpack(await response.json()))
}).catch(()=>{
  for(const id of ['steps','share','angles','tools'])$(id).hidden=true
  document.querySelector('canvas').hidden=true
  $('poster').hidden=false
  $('hint').textContent='Still images · STEP and STL files below'
})
