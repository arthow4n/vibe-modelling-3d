import {viewer,saveView} from './orbit.mjs'
import {kit,packed,attempt,roofGrip} from './sink-kit.mjs'

const $ = id => document.getElementById(id)
const display = viewer($('model'),$('still')), scene = packed(kit)
const buttons = [...$('views').querySelectorAll('button')]
const angles = [-.25,-1,1.22]
const views = {
  open:['A tray at the sink',$('caption').textContent,{travel:106},angles,'sink-open'],
  packed:['Ready to carry','The cover slides over both lanes. The exposed left strip locks through the small side window. The hollow on top is for your thumb.',{},[-.47,-1,.91],'sink-packed'],
  back:['Press the sand-coloured panel','Hold the top hollow with a thumb. Push through the rear opening with an index finger while the other hand pinches the left end.',{},[.25,1,.6]],
  empty:['Two parts, no loose fastener','The left strip, the stop behind it and the opposing post all belong to the tray. Look for the two seats beneath the handle and the taller rib under the tube.',{shell:false,empty:true},[-.55,-1,1.56]],
  brush:['Lift across the handle','The gap in the rear wall lines up with the empty space in front of the handle. Close two fingertips below the widest part of the handle, away from the button.',{shell:false,brush:42},[-.38,-1,.93]],
  tube:['Lift the flat end first','The cap is close to the brush head. Slip a finger under the raised seam on the left instead. The support at 116 mm leaves a 20 mm overhang.',{shell:false,tube:42},[-.38,-1,.93]],
  lip:['Change grip after the push','Keep the cover steady. Put a finger behind the middle of the exposed lip and draw the tray forward while supporting it from below.',{travel:28},[.23,-1,1.7]]
}
let selected, parts, trial
function select(key) {
  const [title,caption,settings,eye,photo] = views[key]
  selected=key
  for (const button of buttons) button.setAttribute('aria-pressed',String(button.dataset.view===key))
  $('view-title').textContent=title
  $('caption').textContent=caption
  parts=scene(settings)
  display.show({parts,eye,still:photo && '../images/'+photo+'.png',alt:title})
}
for (const button of buttons) button.addEventListener('click',() => select(button.dataset.view))
$('reset').addEventListener('click',display.reset)
$('more').addEventListener('click',() => display.magnify(1.25))
$('less').addEventListener('click',() => display.magnify(.8))
$('save').addEventListener('click',() => saveView(parts,'sink-tray-'+selected))
$('lip').addEventListener('click',() => select('lip'))
$('see').addEventListener('click',() => {
  views.test = ['After this push',$('reason').textContent,
    {travel:trial.slide,beam:trial.beam},[-.8,-1,.75]]
  select('test')
  $('model').scrollIntoView({block:'center'})
})

function test() {
  const stroke=+$('stroke').value, force=+$('force').value, mu=+$('mu').value
  trial=attempt(kit,{stroke,force,mu})
  const {active,slide,stop,needed} = trial
  $('squeeze-out').textContent=stroke.toFixed(2)+' mm'
  $('force-out').textContent=force.toFixed(1)+' N'
  $('mu-out').textContent=mu.toFixed(2)
  $('latch').innerHTML=latchCut(kit,active)
  $('push').innerHTML=pushCut(kit,slide,force)
  $('side-load').textContent=active.force.toFixed(2)+' N'
  $('margin').textContent=active.margin.toFixed(2)+' mm'
  $('outcome').dataset.kind=stop==='ready'?'good':'bad'
  const position=slide.toFixed(1)+' mm'
  const results = {
    caught:['Caught after '+position,'The tooth takes up the play and hits the edge of the window. Take the push off, squeeze further and try again.'],
    stall:['Stopped at '+position,'The push needs to reach '+needed.toFixed(2)+' N here. A squeeze by itself cannot pull the tray out.'],
    ready:['Open by '+position,'The tooth passed the wall. The peak required push was '+needed.toFixed(2)+' N. Take the middle of the exposed lip to finish.'],
    bind:['Tray wedged','The push makes the diagonal contact forces grow too quickly.'],
    blocked:['No room','The thumb or the strip meets a stop before this squeeze.']
  }
  const [title,why] = results[stop]
  $('answer').textContent=title
  $('reason').textContent=why
}
function cut(side) {
  for (const id of ['left','back']) {
    $(id+'-figure').toggleAttribute('data-current',id===side)
    $('cut-'+id).setAttribute('aria-pressed',String(id===side))
  }
}
$('cut-left').addEventListener('click',() => cut('left'))
$('cut-back').addEventListener('click',() => cut('back'))
for (const id of ['stroke','force','mu']) $(id).addEventListener('input',() => {
  cut(id==='stroke'?'left':'back')
  test()
})
for (const [id,stroke,force] of [['locked',0,3.5],['weak',5.75,1],['full',5.75,3.5]]) {
  $(id).addEventListener('click',() => {
    $('stroke').value=stroke
    $('force').value=force
    $('mu').value=.38
    cut(id==='locked'?'left':'back')
    test()
  })
}
const view = location.hash.slice(1)
select(Object.hasOwn(views,view)?view:'open')
test()

// The SVG is a pair of dimensioned sections, not a contact animation.
// Positive Y goes up in the first section and right in the second.
function line(points) {
  return points.map(p => p.map(n => n.toFixed(3)).join(',')).join(' ')
}

function arrow(x,y,u,v) {
  const L = Math.hypot(u,v)
  if (L<.01) return ''
  return '<g transform="translate('+x+' '+y+') rotate('+(Math.atan2(v,u)*180/Math.PI)+')">'+
    '<path d="M0 0 H'+(L-2)+'" stroke="#a43f16" stroke-width="1.5" stroke-linecap="round"/>'+
    '<path d="M'+L+' 0 l-4 -2.6 v5.2 z" fill="#a43f16"/></g>'
}

function pad(x,y,r=10) {
  return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="#ffdfc8" stroke="#ac5835" stroke-width=".6"/>'
}

function latchCut(k,a) {
  const p = [[1.6,0],[k.aim,0],[k.tooth,0],[k.tooth,-k.proj],
    [k.ramp-3*k.proj,-k.proj],[k.ramp,0]]
  for (let y=32; y<=k.root; y+=2) p.push([y,0])
  for (let y=k.root; y>=8; y-=2) p.push([y,k.t])
  p.push([1.6,k.t])
  const profile = line(p.map(([y,x]) => a.at(y,x)))
  return '<g transform="translate(0 61) scale(1 -1)">'+
    '<path d="M-2.05 20.9 H-.45 V23.9 H-2.05 Z M-2.05 32.4 H-.45 V56 H-2.05 Z" fill="#225953"/>'+
    '<path d="M0 56 H15 V38 H23.5 V2 Q23.5 0 21.5 0 H13 Q11 0 11 2 H9.7 V7 H11 V59.2 H0 Z M13 2 V36 H21.5 V2 Z" fill="#e1bf87" fill-rule="evenodd"/>'+
    '<rect x="11" y="38" width="47" height="1.6" fill="#e1bf87"/>'+
    '<polygon points="'+profile+'" fill="#bb783b" stroke="#764221" stroke-width=".23"/>'+
    '<path d="M-.45 23.9 V32.4" stroke="#225953" stroke-width=".22" stroke-dasharray=".9 .65"/>'+
    pad(...a.tip)+pad(k.palm+10,k.brace)+
    (a.force>.005 ? arrow(a.tip[0]-4,a.tip[1],11*Math.cos(a.angle),11*Math.sin(a.angle))+
      arrow(k.palm+14,k.brace,-11,0) : '')+
    '</g><path d="M-26 20 H-16 L-3 35" fill="none" stroke="#466262" stroke-width=".35"/>'+
    '<text x="-28" y="18">Catch</text><text x="26" y="53">Index</text>'+
    '<text x="-26" y="79">Thumb</text><text x="19" y="79">Post</text>'+
    '<path d="M24 74 L19 62" fill="none" stroke="#466262" stroke-width=".35"/>'
}

function pushCut(k,slide,force) {
  const h = roofGrip(k)
  const top = []
  for (const y of [0,4,6.14,8.29,10.43,12.57,14.71,16.86,19,23,24,30.5,32,97.05]) {
    const d = y<=4 || y>=32 ? 0 : y<19 ? 6*Math.sin((y-4)*Math.PI/30)**2
      : y<=23 ? 6 : y<=24 ? 6-.4*(y-23) : 5.6-.8*(y-24)
    top.push([y,46.45-d])
  }
  const contour = line(top.concat(top.slice().reverse().map(([y,z]) => [y,z-1.6])))
  return '<g transform="translate(0 103) scale(1 -1)">'+
    '<polygon points="'+contour+'" fill="#225953"/>'+
    '<path d="M0 -2.05 H97.05 V6.5 H95.45 V-.45 H0 Z M95.45 33.2 H97.05 V45 H95.45 Z" fill="#225953"/>'+
    '<g transform="translate('+(-slide)+' 0)">'+
    '<path d="M0 0 H95 V36 H93.4 V1.6 H61.2 V25.6 H59.6 V1.6 H1.6 V44.4 H0 Z" fill="#c18b51"/>'+
    '</g>'+pad(h.Y,h.Z)+
    '<path d="M127 9.85 H'+(105-slide)+' a10 10 0 0 0 0 20 H127" fill="#ffdfc8" stroke="#ac5835" stroke-width=".6"/>'+
    (force>0 ? arrow(h.Y-4*h.ny,h.Z+4*h.nz,12*h.ny,-12*h.nz)+arrow(112-slide,19.85,-13,0) : '')+
    '</g><text x="2" y="31">Brace here</text><text x="77" y="40">Push forward</text>'+
    '<path d="M13 34 L19 39 M96 44 L110 69" fill="none" stroke="#466262" stroke-width=".45"/>'+
    '<path d="M0 117 H'+(-slide)+'" stroke="#a43f16" stroke-width="1.8"/>'+
    '<text x="5" y="119">'+slide.toFixed(1)+' mm travel</text>'
}
