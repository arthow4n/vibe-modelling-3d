import {lastPaint} from './orbit.mjs'
import {cross,dot as inner,subtract,unit} from './solids.mjs'
import {linkView} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'
import {load,events,nearest} from './pixel-pickup.mjs'

const $=id=>document.getElementById(id)
const slider=$('move'),diagram=$('diagram')
const teal='#11635f',red='#b23b49',gold='#af640e',blue='#356caa'
const fixed=(v,n=2)=>(Math.abs(v)<.5*10**-n?0:v).toFixed(n)
const signed=(v,n=2)=>(v>=.5*10**-n?'+':'')+fixed(v,n)
const line=(x,y,u,v,c,width=1,extra='')=>'<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+
  '" stroke="'+c+'" stroke-width="'+width+'" '+extra+'/>'
const dot=(x,y,r,fill)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'"/>'
const label=(x,y,t,align='start',size=12)=>'<text x="'+x+'" y="'+y+'" text-anchor="'+align+
  '" font-size="'+size+'">'+t+'</text>'
const poly=(points,c,fill='none',w=1.6)=>'<polyline points="'+points.map(p=>p.join(',')).join(' ')+
  '" fill="'+fill+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round"/>'
const dashed='stroke-dasharray="4 3"'
const angles=[0,90,180,270].map(yaw=>[yaw+'°',yaw])
let model,link,state,defaults,display
// Project the marked physical points with the camera that actually painted
// the canvas. Dashed leaders can refer to a point hidden behind the probe.
function annotations(){
  const canvas=document.querySelector('canvas'),svg=$('labels')
  if(!display||!state.labels||canvas.closest('#useScreen')){
    svg.replaceChildren()
    return
  }
  const {angle,parts}=lastPaint(canvas)
  if(parts!==display.parts)return
  const [a,t,z,dx=0,dy=0]=angle
  const eye=[Math.sin(a)*Math.cos(t),-Math.cos(a)*Math.cos(t),Math.sin(t)]
  const right=unit(cross([0,0,1],eye)),up=cross(eye,right)
  const {target,span}=display.focus,w=canvas.clientWidth,h=canvas.clientHeight
  const k=Math.min(w,h)*z/span
  svg.setAttribute('viewBox','0 0 '+w+' '+h)
  const marks=display.pins.map(({point,text,color})=>{
    const v=subtract(point,target)
    return {x:w/2+k*inner(v,right)+dx*Math.min(w,h),y:h/2-k*inner(v,up)+dy*Math.min(w,h),text,color}
  }).filter(({x,y})=>x>5&&x<w-5&&y>5&&y<h-5).sort((a,b)=>a.y-b.y)
  svg.innerHTML=marks.map(({x,y,text,color},i)=>{
    const bw=16+text.length*7.7
    const tx=x<w/2?11:w-bw-11
    const ty=i?h-80:12
    return line(tx+bw/2,ty+13,x,y,'#ffffff',3)+line(tx+bw/2,ty+13,x,y,color,1.3,dashed)+
      dot(x,y,5.2,'white')+dot(x,y,3.8,color)+
      '<rect x="'+tx+'" y="'+ty+'" width="'+bw+'" height="26" rx="8" fill="#fffffff2" stroke="'+color+'"/>'+
      '<text x="'+(tx+bw/2)+'" y="'+(ty+17)+'" text-anchor="middle" fill="'+color+'">'+text+'</text>'
  }).join('')
}

function ruler(cells){
  $('numbers').replaceChildren(...cells.map(([name,value,bad])=>{
    const cell=document.createElement('div'),reading=document.createElement('strong')
    reading.textContent=value
    if(bad)reading.className='bad'
    cell.append(name,reading)
    return cell
  }))
}
function legend(list){
  $('keys').replaceChildren(...list.map(([name,colour])=>{
    const item=document.createElement('span'),chip=document.createElement('i')
    chip.style.background=colour
    item.append(chip,name)
    return item
  }))
}

const findings={
  flat:'The first moment closes the ring. Even at peak lift the block moves less than 0.001 mm. The stop takes its weight.',
  slight:'The first instant looks promising. Over 15 ms the moment reverses and the hoop closes by 0.14°. The block stays put.',
  carry:'A temporary catch at 10°. The hoop swings through 27.6° in the last 0.4 s. The probe also touches the back after leaving the guides.',
  reverse:'The hinge faces USB. The hoop opens to 47.5° but the probe pulls out. The stop still carries the entire block.',
  across:'A quarter turn redirects the pull. Ring contact breaks before the block clears the guides. The calculation stops on a 20 mm fall.',
  slip:'At 15° and friction 0.4 the first loss is at 1.799 s, after the last corner clears. Contact comes and goes until 1.918 s. The block falls.',
  catch:'Change only friction to 0.5. The block stays on the probe for this short run. Neither friction value is measured on the working grip.',
  diagonal:'At a 15° diagonal hoop force vanishes for 108 ms in total. The close view looks along the probe. Try Lost, Gap and Downforce. Some numerical settings recover the load, others drop it. Inconclusive.',
  return:'The probe reverses after 2.7 s. The stop takes the load again, but a 12.82 N contact and 0.28 mm overlap make the return inconclusive.',
  lever:'Press under a rim already 35° up. The measured normal lever arm is 24.249 mm. Geometry predicts 24.247 mm. This isolates opening direction.',
  hang:'The probe starts inside a raised hoop. With the block free, the final 0.4 s averages 2.94306 N against 2.943 N of weight. Entry was bypassed.',
  miss:'The probe starts 35 mm to one side. There is no contact and the block falls 1,225.76 mm in the simulated free space.'
}

function trace(item,{reading:f,gap}){
  const {frames,trial,result:r}=item
  const indices=[15,14,13],values=frames.flatMap(p=>indices.map(i=>p[i]))
  const max=Math.max(4,Math.ceil(Math.max(...values))),min=Math.min(0,Math.floor(Math.min(...values)))
  const x=t=>29+344*t/frames.at(-1)[0],y=v=>18+66*(max-v)/(max-min)
  const target=model.data.controls.load_N
  ruler([['Block lift',signed(-f[2],1)+' mm'],['Probe moment',signed(f[16])+' N·mm',f[16]<-.005],
    ['Hoop lift force',signed(f[13])+' N',f[13]<-.005]])
  let chart=line(29,y(0),373,y(0),'#adc1c3')+line(29,y(target),373,y(target),'#607778',1,dashed)
  chart+=label(23,22,max,'end')+label(23,88,min,'end')+label(0,52,'N')
  for(const pause of r.interruptions??[]){
    const left=x(pause.lost_ms),right=x(pause.resumed_ms??frames.at(-1)[0])
    chart+='<rect y="16" height="70" fill="#b23b4930" x="'+left+'" width="'+(right-left)+'"/>'
  }
  // Opposite sides keep the words legible even when the first loss
  // follows guide exit by only a few milliseconds.
  for(const [stamp,caption,color] of [[r.free_at_s,'Clear',teal],[r.first_loss_s,'Lost',red]]){
    if(stamp==null)continue
    const mark=x(1000*stamp)
    const right=caption==='Lost'&&r.free_at_s!=null
    chart+=line(mark,13,mark,87,color,1.2,dashed)+label(mark+(right?2:-2),11,caption,right?'start':'end')
  }
  for(const [j,key] of indices.entries()){
    chart+=poly(frames.map(p=>[x(p[0]),y(p[key])]),[teal,blue,gold][j],'none',1.8)
  }
  chart+=line(x(f[0]),15,x(f[0]),88,red,1.3)+dot(x(f[0]),y(f[13]),3.2,red)
  chart+=label(29,102,'0 s')+label(373,102,fixed(frames.at(-1)[0]/1000)+' s','end')
  ;[['Hoop',gold,34],['Back',blue,109],['Guides',teal,184],['2.943 N','#607778',286]].forEach(([name,c,x],i)=>{
    chart+=line(x,118,x+14,118,c,2,i===3?dashed:'')+label(x+18,122,name)
  })
  diagram.innerHTML=chart
  diagram.setAttribute('aria-label','Upward force through the hoop, backing and guides over time. Dashed line at 2.943 newtons.'+
    (r.free_at_s?' Clear of guides at '+r.free_at_s+' seconds.':'')+
    (r.first_loss_s?' Lost hoop force at '+r.first_loss_s+' seconds.':''))
  $('cue').textContent=findings[state.page]
  const clearance=trial.control==='draw'?(f[18]>0?fixed(f[18],1)+' mm clear of guides. ':fixed(-f[18],1)+' mm to clear guides. '):''
  const distance=gap<-.0005?'Probe and hoop overlap by '+fixed(-gap,3)+' mm in the solver. ':
    gap>.0005?'Probe to hoop gap '+fixed(gap,3)+' mm. ':'Probe and hoop within 0.0005 mm of touch. '
  $('chartReading').textContent=distance+clearance+'Upward force on the back '+signed(f[14])+' N, guides '+signed(f[15])+
    ' N. Normal moment '+signed(f[20])+' N·mm. Positive opens. '+
    (r.interruptions?.length?'Red bands show '+fixed(r.loss_after_1mm_ms,1)+' ms total without hoop force during withdrawal. ':'')+
    'Tap the chart to move.'
  const collision=item.overlay?.first_ms
  $('limits').textContent=(trial.control==='draw'?
    'Start '+trial.tilt+'° up, '+trial.yaw+'° swivel, friction '+trial.friction+'. ':'Calibration only. ')+
    'Peak solver overlap '+fixed(r.max_depth_mm,3)+' mm. '+
    (collision?'A solid fill would intercept this trace by '+fixed(collision/1000,3)+' s. ':
      'No raised fill in this solve. ')+
    (r.interruptions?.length>1?'Rapid changes can be numerical. ':'')+
    'Samples every 10 ms plus events. The graph can miss short peaks.'
}

function mapDiagram(scene){
  const {at,route,tilt,diagonal}=state
  const {rows}=model.data.contacts.find(d=>d.tilt===tilt&&d.route===route&&d.diagonal===diagonal)
  const [normal,slide,best]=scene.reading
  ruler([['Normal',signed(normal)+' mm',normal<=1e-7],['Sliding',signed(slide)+' mm',slide<=1e-7],
    ['Cone limit',signed(best)+' mm',best<=1e-7]])
  const x=i=>23+i*4.85,y=v=>52-v*1.35
  let graph=line(20,52,371,52,'#829999')
  for(const [i,[push]] of rows.entries()){
    graph+=line(x(i),52,x(i),y(push),push>1e-7?teal:red,3)
  }
  graph+=poly(rows.map((p,i)=>[x(i),y(p[1])]),blue,'none',1.3)
  graph+=poly(rows.map((p,i)=>[x(i),y(p[2])]),gold,'none',1.1)
  graph+=line(x(at/5),4,x(at/5),100,'#172f39',1.5,dashed)
  graph+=label(2,20,'+')+label(2,56,'0')+label(2,91,'−')
  for(const a of [0,90,180,270,355])graph+=label(x(a/5),118,a+'°','middle')
  diagram.innerHTML=graph
  diagram.setAttribute('aria-label','Signed opening arm over 72 swivel positions. Red bars close, green bars open. The blue curve assumes sliding. Gold gives the upper limit.')
  const count=rows.filter(p=>p[0]>1e-7).length
  $('cue').textContent='Normal pressure opens at '+count+' of 72 turns for this path. '+
    (normal>1e-7?'The selected first contact can start opening.':normal< -1e-7?'Here the first normal push closes the hoop.':'The normal passes through the hinge.')
  $('chartReading').textContent='Opening moment per newton of normal force. Green bars open, red close. Blue assumes sliding with the stroke. Gold allows any traction direction at friction 0.5.'
  $('limits').textContent='0° puts the hinge toward the camera, 180° toward USB. Centred 13.5 mm ball, 0.20 mm gap, stationary smooth hoop. No stem or raised fill. A favourable sign cannot establish travel, effort or continued support.'
}

function gaugeDiagram({reading:g}){
  const {width:w,length:l,x,y,skew}=g,{support:s,hulls}=model.data
  const row=hulls.find(h=>h.width===w&&h.length===l&&h.x===x&&h.y===y&&h.yaw===skew)
  if(!row)throw Error('Missing contact polygon')
  const [cut,lo,hi]=s.window_mm,cent=model.data.geometry.centre
  ruler([['Load shift',row.load+' mm'],['Spare margin',fixed(row.residual)+' mm',row.residual<2],
    ['Folded gap',fixed(s.room_mm)+' mm']])
  // Horizontal drawing. USB is on the left. The purple boundary includes
  // the overhang. Only stationary sites under that footprint earn support.
  const shape=l?'<rect x="'+(-w/2)+'" y="'+(-l/2)+'" width="'+w+'" height="'+l+'"/>':
    '<circle r="'+w/2+'"/>'
  diagram.innerHTML='<g transform="translate(193 62.5) scale(1.47) rotate(-90)">'+
    '<rect x="-38.25" y="-81.35" width="76.5" height="162.7" fill="#e1ece7" stroke="#90a5a4"/>'+
    '<rect x="'+(-cut/2)+'" y="'+lo+'" width="'+cut+'" height="'+(hi-lo)+'" fill="white"/>'+
    dot(0,cent,s.hole_mm,'white')+
    '<g transform="translate('+x+' '+y+') rotate('+skew+')" fill="#a585c7" fill-opacity=".16" stroke="#774a98" stroke-width=".85">'+shape+'</g>'+
    '<polygon points="'+row.hull.map(p=>p.join(',')).join(' ')+'" fill="#117d741c" stroke="'+teal+'" stroke-width=".85"/>'+
    dot(x,y,row.load,'#e7aa3c')+dot(x,y,1,'#593319')+'</g>'+
    label(60,66,'USB','end')+label(324,66,'Camera')
  diagram.setAttribute('aria-label','Whole gauge in violet. Green outline joins fixed contacts. Yellow disc gives all load centres.')
  const reference=state.size>4?'An extra product envelope. ':!l&&state.base===-15?'Extra shifted disc. ':''
  $('cue').textContent=reference+(g.lift?'Raised '+g.lift+' mm. The outline shows the landing position.':
    'The entire gauge sits on a perfect plane above the folded hoop, with no change of swivel required.')
  $('chartReading').textContent='Violet shows the full face. Green joins outer fixed contacts. Yellow covers possible loads. The spare margin includes load shift and a 0.5 mm edge reserve.'
  $('limits').textContent='Gap after height errors and play with the hoop fully flat. Just 0.77° of residual tilt could consume it. Solid fill adds 28.84 cm³ above 3.40 mm, over the 5.11 cm³ limit. No charging or device fit test.'
}

function ridgeDiagram({reading:{test:t}}){
  const {states,crest,centre_y:y,runs,width,length}=t,at=state.at
  const current=states[at],span=length||width
  const x=v=>193+(v-y)*308/span,z=h=>67-h*119
  const edge=[y-span/2,y+span/2]
  const surface=v=>-Math.min(1,Math.abs(v-crest)/runs[v<crest?0:1])*.2
  const plane=(v,i)=>Math.tan(states[i].tilt_deg*Math.PI/180)*(v-crest)
  const {load_y:load,tilt_deg:alpha,rise_mm:rise}=current
  ruler([['Load shift',signed(load-y,0)+' mm'],['Tilt',signed(alpha,3)+'°',Math.abs(alpha)>.5],
    ['Face rise',fixed(rise,3)+' mm',rise>.65]])
  const breaks=[edge[0],crest-runs[0],crest,crest+runs[1],edge[1]]
    .filter(v=>v>=edge[0]&&v<=edge[1]).sort((a,b)=>a-b)
  const [a,b]=edge
  // Draw at the two support strips. The full plane extends beyond the land.
  const low=state.page==='shift'?model.data.geometry.centre+Math.sqrt(model.data.support.hole_mm**2-t.arm**2):a
  const high=state.page==='full'?model.data.support.window_mm[1]:b
  const active=[low,...breaks.filter(v=>v>low&&v<high),high]
  const dz=v=>z(plane(v,at))
  diagram.innerHTML=poly([[x(low),102],...active.map(v=>[x(v),z(surface(v))]),[x(high),102]],'#71998e','#d1e4dc',1.2)+
    line(x(a),z(plane(a,1-at)),x(b),z(plane(b,1-at)),'#9b95ad',1.6,dashed)+
    line(x(a),dz(a),x(b),dz(b),'#765497',3.3)+line(x(load),dz(load)-25,x(load),dz(load)-4,red,2.4)+
    '<path d="M'+(x(load)-5)+' '+(dz(load)-11)+'h10l-5 9Z" fill="'+red+'"/>'+
    dot(x(crest),67,3,teal)+label(37,118,'USB')+label(347,118,'Camera','end')+label(193,118,'Height enlarged','middle',11)
  diagram.setAttribute('aria-label','Enlarged cross section. A red force arrow loads the purple gauge. The other equilibrium is dashed.')
  $('cue').textContent=state.page==='full'?
    'A 65 × 100 mm bank sits 5 mm toward the camera. The rectangular window shortens support. One load direction exceeds 0.65 mm of full-face rise.':
    state.page==='shift'?'The 40 mm disc sits 20 mm toward USB. The grip opening shortens the supporting surface. Both slopes exceed 0.5°.':
    'Even with uninterrupted support, a 0.20 mm crest over 20 mm on either side lets a 40 mm disc tip past 0.5° in both directions.'
  $('chartReading').textContent='Section at X = ±'+t.arm+' mm. The red load moves across the crest. Dashed line shows the other position. Edge motion '+fixed(t.reversal_mm,3)+' mm.'
  $('limits').textContent='The 3D view is true scale. Both rigid placements clear the land. Lowering this gauge another 0.01 mm intersects '+fixed(current.lower_001_mm3,2)+' mm³ of material. The ridge is an assumed surface error. No print was measured.'
}

function configure(page){
  const sample=model.data.trials[page]
  const options={page,detail:0,at:0,labels:1}
  let ticks=angles,max=360,step=5,action='Swivel'
  if(sample){
    const {result:r,frames}=sample
    const time={flat:r.first?.time_s,slight:.65,carry:1.75,slip:r.first_loss_s,catch:2.55,
      reverse:.8,across:r.first_loss_s,diagonal:r.first_loss_s,return:4.03,
      lever:r.first?.time_s,hang:.95,miss:.12}[page]
    options.at=nearest(frames,time*1000)
    options.detail=+['flat','slight','lever','reverse','diagonal'].includes(page)
    max=frames.length-1
    step=1
    ticks=events(sample)
    action='Trace time · fold'
  }else if(page==='map'){
    Object.assign(options,{route:'inside',tilt:0,diagonal:0,detail:1})
    max=355
  }else if(page==='bank'){
    Object.assign(options,{size:1,base:0,x:0,y:0,skew:0,above:0})
    step=1
    ticks=[...angles,['360°',360]]
  }else{
    options.at=+(page==='full')
    ticks=[['Load toward USB',0],['Load toward camera',1]]
    max=step=1
    action='Press on the gauge'
  }
  defaults=options
  slider.max=max
  slider.step=step
  $('action').textContent=action
  $('ticks').replaceChildren(...ticks.map(([title,n])=>{
    const button=document.createElement('button')
    button.value=n
    button.textContent=title
    button.onclick=()=>adjust({at:n})
    return button
  }))
}

function fragment(){
  const p=new URLSearchParams()
  for(const [key,value] of Object.entries(state)){
    if(key!=='page'&&value!==defaults[key])p.set(key,value)
  }
  return [state.page,p]
}
function paint(params,keep=false){
  const scene=model.pose(state)
  display=scene
  $('annotate').setAttribute('aria-pressed',String(!!state.labels))
  const {page,at,detail,above,size}=state,bank=page==='bank',map=page==='map'
  const sample=model.data.trials[page]
  slider.value=at
  slider.setAttribute('aria-valuetext',scene.value)
  $('position').value=scene.value
  $('detail').setAttribute('aria-pressed',String(!!detail))
  $('detail').textContent=sample||map?(detail?'Whole block':'Close view'):(detail?'Oblique view':'Sight along face')
  $('above').hidden=!bank
  $('above').setAttribute('aria-pressed',String(!!above))
  $('above').textContent=above?'Seat gauge':'Raise gauge'
  $('faces').hidden=!bank
  $('paths').hidden=!map
  $('skew').disabled=bank&&!model.gauges[size][1]
  for(const select of document.querySelectorAll('#controls .choose select')){
    if(select.id in state)select.value=state[select.id]
  }
  for(const button of $('ticks').children)button.setAttribute('aria-pressed',String(+button.value===at))
  $('hint').textContent='Drag to turn · Pinch to zoom'
  $('intro').textContent=sample?'The probe stem points toward the camera at the flat start. The wrist belongs at the USB end. Forces apply only to the unfilled fixture.':
    map?'This map stops at the first probe contact. It cannot establish finger access or load transfer.':
    'Separate accessory test. The raised land blocks the recorded path. The rim sits 1 mm below it with 0.90 mm side clearance. Grasp access from USB remains unverified.'
  if(sample||map)legend([['Probe','#4788be'],['Hoop','#e39630'],['Hinge marks','#773944'],
    ...(sample&&sample.trial.control==='draw'?[['Guides','#a6b8b2']]:[])])
  else legend([['Test surface','#6a9c92'],['Gauge','#967bb4'],['Hoop','#e39630'],...(bank?[]:[['Load',red]])])
  if(sample)trace(sample,scene)
  else if(map)mapDiagram(scene)
  else if(bank)gaugeDiagram(scene)
  else ridgeDiagram(scene)
  diagram.style.cursor=sample||map?'crosshair':'default'
  link.show(scene,params,keep&&link.hasCamera())
  if($('playUse').textContent==='How to use')$('playUse').textContent='Play all'
}
function adjust(change){
  Object.assign(state,change)
  if(state.page==='bank'&&!model.gauges[state.size][1])state.skew=0
  paint(undefined,!('detail' in change))
  link.replace()
}
function route(){
  const [name,...fields]=location.hash.slice(1).split('&')
  const valid=Array.from($('trial').options).some(o=>o.value===name)
  if(name&&!valid&&state)return
  const page=valid?name:'flat'
  const params=new URLSearchParams(fields.join('&'))
  configure(page)
  state={...defaults}
  for(const key of Object.keys(defaults)){
    if(key==='page'||!params.has(key))continue
    const v=params.get(key)
    if(key==='at'){
      if(Number.isFinite(+v))state.at=Math.min(+slider.max,Math.max(0,Math.round(v/slider.step)*slider.step))
    }else if(key==='detail'||key==='above'||key==='labels')state[key]=+(v==='1')
    else if(Array.from($(key).options).some(o=>o.value===v))state[key]=key==='route'?v:+v
  }
  if(page==='bank'&&!model.gauges[state.size][1])state.skew=0
  $('trial').value=page
  for(const a of document.querySelectorAll('.guide nav a')){
    if(a.hash==='#'+page)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  paint(params)
}

function mechanismOptions(){
  const family=$('mechanisms').value
  $('room').hidden=$('conditions').hidden=$('rockerPress').hidden=family!=='rocker'
  const [label,choices]={
    rocker:['Tail length',[14.8,4,1,.5,.2]],
    strap:['Probe diameter',[12,13.5,15,18,23]],
    toggle:['Linkage height',[1,4,12,18,23]]
  }[family]
  $('which').textContent=label
  $('parameter').replaceChildren(...choices.map((v,i)=>new Option(v+' mm',i)))
  $('parameter').value={rocker:3,strap:1,toggle:0}[family]
  mechanism()
}
function mechanism(){
  const family=$('mechanisms').value,i=+$('parameter').value
  const items=model.data.screens[family]
  let figure,answer,principle
  if(family==='rocker'){
    const {tail,gap,yaw_fraction:f,press}=items[i+5*+$('gap').value]
    const row=press.samples[+$('tailYaw').value][+$('plunge').value]
    const {angle_deg:a,input_mm:d,rise_mm:rise,start_arm_mm:start,arm_mm:arm,normal_N_per_g:need}=row
    const b=a*Math.PI/180,r=3.65,x=142,z=146-(2.3+gap)*r
    const l=x-(29.6-tail)*r*Math.cos(b),v=z-rise*r
    const h=x+tail*r*Math.cos(b),k=z+tail*r*Math.sin(b)
    const p=f*Math.PI,q=278+45*Math.cos(p),y=45*Math.sin(p),phi=row.yaw*Math.PI/180
    figure=line(12,146,213,146,teal,3)+line(x-(29.6-tail)*r,z,x+tail*r,z,'#879c9c',2,dashed)+
      line(l,v,h,k,gold,4.6*r,'stroke-linecap="round"')+dot(x,z,4,red)+
      dot(x+start*r,z-(9.05-d)*r,6.75*r,'#356caa96')+label(103,164,'Along pivot','middle')+
      '<circle cx="278" cy="69" r="45" fill="none" stroke="#9caaa8" stroke-width="5"/>'+
      '<path d="M'+q+' '+(69-y)+'A45 45 0 0 1 '+q+' '+(69+y)+'" stroke="'+gold+'" stroke-width="7" fill="none"/>'+
      line(q,69-y,q,69+y,red,1.4)+dot(278+45*Math.cos(phi),69-45*Math.sin(phi),5,blue)+
      label(278,136,'Blue aim at start','middle')+label(278,154,'Amber opens','middle')
    const reason={blocked:'The initial normal has no opening leverage.',vertical:'The ideal rocker can reach vertical.',
      sheet:'The short arm bottoms against the sheet.','zero arm':'The lever arm vanishes. Any resisting torque stops it earlier.',
      press:'The short arm still drives the opposite rim.'}[row.stop]
    const load=need>0?' Reaching this angle needs '+fixed(need,2)+' N per gram of uniform hoop, before bearing drag.':''
    answer=fixed(rise)+' mm rise · '+fixed(a,1)+'° fold · '+fixed(100*f,1)+'% active rim'
    principle=fixed(d,3)+' mm of push. The opening arm goes from '+signed(start,3)+' to '+signed(arm,3)+' mm. '+
      reason+load+' This normal push gives no upward support. A second contact would have to take the weight.'
  }else if(family==='strap'){
    const {diameter:d,payout_mm:pay,wrap_deg:wrap,stretch_percent:strain}=items[i]
    const r=2.6*d,a=wrap*Math.PI/360,x=180,z=143-r
    const u=r*Math.sin(a),v=z-r*Math.cos(a)
    figure=line(19,143,341,143,teal,3)+dot(x,z,r,'#a8c9e6')+
      '<path d="M112.4 143L'+(x-u)+' '+v+'A'+r+' '+r+' 0 0 1 '+(x+u)+' '+v+'L247.6 143" stroke="'+gold+'" stroke-width="4" fill="none"/>'+
      dot(112.4,143,4,red)+dot(247.6,143,4,red)+label(180,162,'26 mm span','middle')
    answer=fixed(pay,1)+' mm payout · '+fixed(strain,1)+'% extension'
    principle='Both tangents and the upper arc must fit. A fixed strip must stretch or a slider must release length. A flush edge still needs an initial catch without a nail.'
  }else{
    const {height:h,run_mm:u,input_per_output_N:ratio,closure_mm:travel}=items[i]
    const x=180-u*2.35,v=143-h*4.7
    figure=line(37,143,323,143,teal,4)+line(x,143,360-x,v,gold,5)+line(x,v,360-x,143,blue,5)+
      line(x-7,v,367-x,v,'#773944',4)+dot(180,(143+v)/2,4,red)+label(180,162,'26 mm crossed links','middle')
    answer=fixed(travel,1)+' mm closure · '+fixed(ratio,2)+' N per N'
    principle='Input force for each newton opposing rise, with ideal joints. The flat limit is singular. A stop could carry the load once deployed. Blind triggering and free folding remain open.'
  }
  $('mechanism').innerHTML=figure
  $('mechanism').setAttribute('aria-label',$('mechanisms').selectedOptions[0].text+'. '+answer)
  $('answer').textContent=answer
  $('principle').textContent=principle
}

// This form has no fields for identifying a person or for recording video.
// Keep natural trials separate from deliberately varied starting positions.
function trialSheet(){
  const columns=['series','row','requested_reach','preset_swivel_deg','actual_swivel_deg',
    'rest_tilt_deg','actual_reach','mass_g','first_edge','direction','evidence',
    'opened','clear_of_pocket','unassisted_hold_s','lost_or_regripped','extra_help',
    'returned','released','discomfort_or_snag','notes']
  const rows=[columns]
  const append=(kind,i,reach,yaw)=>{
    rows.push([kind,i,reach,yaw,...Array(columns.length-4).fill('')])
  }
  for(let i=1;i<=6;i++)append('natural',i,'usual','')
  const tests=[0,90,180,270].flatMap(a=>['straight','left','right'].map(reach=>[reach,a]))
  for(let i=1;tests.length;i++){
    const [pair]=tests.splice(Math.floor(Math.random()*tests.length),1)
    append('observer setup',i,...pair)
  }
  const csv=rows.map(row=>row.join(',')).join('\r\n')+'\r\n'
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}))
  a.download='pixel-pickup-blank.csv'
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}

async function start(){
  $('sheet').hidden=false
  $('sheet').onclick=trialSheet
  model=await load()
  for(const [i,[w,l]] of model.gauges.entries())$('size').add(new Option(l?w+' × '+l:'Ø'+w,i))
  for(const id of ['x','y','skew'])for(const v of [0,-5,5])$(id).add(new Option(signed(v,0)+(id==='skew'?'°':''),v))
  link=linkView({name:'Pixel pickup fixture',fragment,caption:()=>$('trial').selectedOptions[0].text+' · '+$('position').value,
    usePlayer,usage:()=>model,reset(){paint();link.replace()}})
  document.querySelector('canvas').addEventListener('orbitpaint',annotations)
  $('annotate').onclick=()=>adjust({labels:+!state.labels})
  slider.oninput=()=>adjust({at:+slider.value})
  $('detail').onclick=()=>adjust({detail:+!state.detail})
  $('above').onclick=()=>adjust({above:+!state.above})
  $('trial').onchange=e=>{location.hash=e.target.value}
  for(const select of document.querySelectorAll('#controls .choose select')){
    select.onchange=()=>adjust({[select.id]:select.id==='route'?select.value:+select.value})
  }
  diagram.onclick=e=>{
    const rect=diagram.getBoundingClientRect()
    const x=(e.clientX-rect.left)*386/rect.width
    const current=model.data.trials[state.page]
    if(current)adjust({at:nearest(current.frames,(x-29)/344*current.frames.at(-1)[0])})
    if(state.page==='map')adjust({at:5*Math.max(0,Math.min(71,Math.round((x-23)/4.85)))})
  }
  const {samples}=model.data.screens.rocker[0].press
  for(const [i,[row]] of samples.entries())$('tailYaw').add(new Option(row.yaw+'°',i))
  for(const [i,row] of samples[0].entries())$('plunge').add(new Option(row.requested_mm+' mm',i))
  $('tailYaw').value=2
  $('plunge').value=4
  $('tailYaw').onchange=$('plunge').onchange=mechanism
  $('mechanisms').onchange=mechanismOptions
  $('parameter').onchange=$('gap').onchange=mechanism
  mechanismOptions()
  $('share').hidden=$('controls').hidden=document.querySelector('.guide nav').hidden=false
  route()
  if(['#bench','#test'].includes(location.hash))$(location.hash.slice(1)).scrollIntoView()
  addEventListener('hashchange',route)
}

start().catch(e=>{
  console.error(e)
  $('controls').hidden=document.querySelector('canvas').hidden=$('share').hidden=true
  $('poster').hidden=false
  $('hint').textContent='3D unavailable. See the linked study and bench test below.'
})
