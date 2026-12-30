// Adapter for the classic script in cad_inspection/review.html. Use the same
// renderer and surface picker as the live review, including cuts and motion.
// portable.txt lists the modules in dependency order for offline export.
import {sketchLauncher} from './launch.mjs'
import {sourceURL} from './transfer.mjs'
import {icon} from './ui.mjs'
import {imageButton} from './image.mjs'

const option=id=>document.getElementById(id)
const joinState=()=>scene?.assembly?{
  frameIndex:step,inside:option('inside').getAttribute('aria-pressed')==='true',paths:option('paths').checked
}:{}
const cameraState=()=>({
  width:w,height:h,axes,center,fit,zoom,pan,clip,marks:[...marks],hidden:[...hidden],
  cap:option('cap').checked,arrows:option('arrows').checked,finish:option('finish').checked,...joinState()
})

function validView(s) {
  const vector=(v,n)=>Array.isArray(v) && v.length===n && v.every(x=>Number.isFinite(x) && Math.abs(x)<1e9)
  const known=name=>scene.parts.some(p=>p.name===name)
  return [s.cap,s.arrows,s.finish].every(b=>typeof b==='boolean') && (!s.cap || scene.cut) &&
    s.width>=16 && s.height>=16 && vector(s.center,3) && vector(s.pan,2) &&
    vector(s.fit,2) && s.fit.every(x=>x>=1e-6) && Number.isFinite(s.zoom) && s.zoom>=.15 && s.zoom<=60 &&
    Array.isArray(s.axes) && s.axes.length===3 && s.axes.every(v=>vector(v,3) && Math.abs(len(v)-1)<1e-4) &&
    len(sub(cross(s.axes[0],s.axes[1]),s.axes[2]))<1e-4 &&
    (s.clip===null || (vector(s.clip,4) && s.clip.slice(0,3).reduce((a,b)=>a+Math.abs(b),0)===1 &&
       s.clip.slice(0,3).every(Number.isInteger))) &&
    Array.isArray(s.hidden) && s.hidden.length<=scene.parts.length && s.hidden.every(known) &&
    Array.isArray(s.marks) && s.marks.length<=2 && s.marks.every(m=>known(m.name) && vector(m.point,3))
}

// Match the stage's elliptical CSS wash behind the transparent WebGL
// surface and its direction arrows, measurements and surface marker.
function composite(ctx,tour){
  const {width,height}=ctx.canvas
  ctx.save()
  ctx.scale(width,height)
  const wash=ctx.createRadialGradient(.42,.42,0,.42,.42,.58*Math.SQRT2)
  wash.addColorStop(0,'#fafbf9')
  wash.addColorStop(1,tour?'#e5eceb':'#e6ebeb')
  ctx.fillStyle=wash
  ctx.fillRect(0,0,1,1)
  ctx.restore()
  ctx.drawImage(canvas,0,0,width,height)
  ctx.drawImage(overlay,0,0,width,height)
}

function currentImage(){
  const image=document.createElement('canvas'),ctx=image.getContext('2d')
  const still=option('drawing')
  if(!still.hidden){
    if(!still.complete||!still.naturalWidth)throw Error('Still loading')
    image.width=still.naturalWidth
    image.height=still.naturalHeight
    ctx.drawImage(still,0,0)
    return image
  }
  if(!glProgram||gl.isContextLost())throw Error('3D unavailable')
  // WebGL discards the buffer after presentation. Repaint the exact live
  // shot synchronously without sampling the clock or resizing either canvas.
  const tour=typeof theater!=='undefined'&&theater?.active
  if(tour)theater.redraw()
  else draw()
  image.width=canvas.width
  image.height=canvas.height
  composite(ctx,tour)
  return image
}

// Re-render at the author's aspect ratio, before WebGL discards the frame.
// No pose, camera or measurement change escapes this synchronous operation.
function renderFrame(s,tour) {
  const previous=cameraState(), wasDrawing=drawing
  const noArrows=option('arrowsOption').hidden
  function apply(state) {
    ;({width:w,height:h,axes,center,fit,zoom,pan,clip,marks}=state)
    hidden.clear()
    for (const name of state.hidden) hidden.add(name)
    for (const id of ['cap','arrows','finish']) option(id).checked=state[id]
    if (scene.assembly) {
      option('inside').setAttribute('aria-pressed',String(state.inside))
      option('paths').checked=state.paths
    }
  }
  try {
    if (tour) { w=s.width; h=s.height }
    else {
      apply(s)
      drawing=false
      refreshParts()
    }
    dpr=Math.min(2.5,1920/Math.max(w,h))
    const image=document.createElement('canvas'), ctx=image.getContext('2d')
    for (const surface of [canvas,overlay,image]) {
      surface.width=Math.round(w*dpr)
      surface.height=Math.round(h*dpr)
    }
    pen.setTransform(dpr,0,0,dpr,0,0)
    gl.viewport(0,0,canvas.width,canvas.height)
    if (tour) drawWalkthrough(tour.shot,tour.depth,tour.scene.assembly)
    else draw()
    composite(ctx,Boolean(tour))
    const inputs={w,h,pan,scale,axes,center,items,hidden:new Set(hidden),clip}
    function sample(x,y) {
      if (x<0 || y<0 || x>=inputs.w || y>=inputs.h) return
      const hit=tour?tourSurface(tour.shot,inputs.w,inputs.h,x,y):surfaceAt(inputs,x,y)
      if (hit) return {part:hit.name,point:hit.point}
    }
    return {image,sample}
  } finally {
    if (!tour) {
      apply(previous)
      drawing=wasDrawing
      refreshParts()
    }
    resize()
    option('arrowsOption').hidden=noArrows
  }
}

function viewDetails(s) {
  const details=['View from ('+xyz(s.axes[2])+')']
  if (s.cap) details.push('CAD cutaway')
  if (s.clip) {
    const i=s.clip.slice(0,3).findIndex(Boolean)
    details.push('XYZ'[i]+(s.clip[i]>0?' ≤ ':' ≥ ')+(s.clip[3]*s.clip[i]).toFixed(2)+' mm')
  }
  if (s.finish) details.push('One finish')
  if (s.inside) details.push('Layers superimposed · front surface sampled')
  if (s.hidden.length) {
    const shown=scene.parts.map(p=>p.name).filter(name=>!s.hidden.includes(name))
    details.push(shown.length<s.hidden.length?'Visible · '+shown.join(', '):'Hidden · '+s.hidden.join(', '))
  }
  const lines=[details.join(' · ')]
  s.marks.forEach(({name,point},i)=>lines.push('AB'[i]+' · '+name+' ≈ ('+xyz(point)+') mm'))
  if (s.marks.length===2) lines.push('AB ≈ '+len(sub(s.marks[0].point,s.marks[1].point)).toFixed(1)+' mm')
  return lines
}

function captureTour(saved,wrong) {
  if (!glProgram || drawing || gl.isContextLost()) throw Error('This sketch needs the 3D player. Ask for the PNG.')
  const width=saved?.width??w, height=saved?.height??h
  const tour=theater.freeze(width,height)
  const {first,time,shot,labels,params,scene:s}=tour
  const frame={rev,kind:'tour',first,time,width,height,name:s.name}
  if(params.has('free'))frame.free=params.get('free')
  if(params.has('pin'))frame.pin=params.get('pin')
  if (saved && JSON.stringify(saved)!==JSON.stringify(frame)) throw Error(wrong)
  const context=[labels.label+' · '+shot.title,
    [time.toFixed(2)+' s on timeline',labels.detail,labels.flag].filter(Boolean).join(' · ')]
  if (labels.issue) context.push(shot.caption)
  if (shot.mark) context.push('Marked '+partName(shot.mark.name)+' ≈ ('+xyz(shot.mark.point)+') mm')
  if (['kit','setup','pan'].includes(shot.kind)) context.push('Display layout · positions are approximate')
  return {frame,title:s.assembly.title,url:sourceURL('#'+params),context,
    reference:[model.source,rev,s.name].join(' · '),...renderFrame(frame,tour)}
}

async function portableCapture(saved) {
  if (typeof pause==='function') pause()
  // Keep the selected points in the snapshot without leaving the next
  // tap armed when the user returns to browsing.
  if (measuring) { setMeasuring(false); feedback() }
  const wrong='This sketch needs the original review and pose. Ask for the PNG.'
  if (saved && saved.rev!==rev) throw Error(wrong)
  if (typeof theater!=='undefined' && theater?.active && theater.freeze) return captureTour(saved,wrong)
  const fallback=saved?saved.kind==='fallback':!glProgram && !!model.fallback
  const fixed=saved?saved.kind==='drawing':drawing
  const name=fallback?'':scene?.name
  const at=!fallback && !fixed && scene?.evidence?.moving?scene.evidence.samples[step]:null
  if (saved && (name!==saved.name || at!==saved.at)) throw Error(wrong)
  const params=new URLSearchParams()
  if (name) params.set('view',name)
  if (at!==null) params.set('at',at)
  const assembly=!fallback&&scene?.assembly
  if (assembly) {
    if (saved) {
      const source=new URLSearchParams(location.hash.slice(1))
      const index=saved.frameIndex
      if (!Number.isInteger(index)||!assembly.frames[index]||typeof saved.inside!=='boolean'||typeof saved.paths!=='boolean')
        throw Error(wrong)
      // Archived viewers know measured samples. A sketch can also carry
      // an explicitly unmeasured frame in between them.
      if (source.has('frame') && !drawing && String(index)===source.get('frame') &&
          !assembly.poses.some(p=>p.frame===index)) showFrame(index)
      if (index!==step || saved.inside!==(source.get('inside')==='1')) throw Error(wrong)
    }
    const sample=assembly.poses.indexOf(currentCheck())
    if (sample>=0) params.set('sample',sample)
    else params.set('frame',step)
    if ((saved||joinState()).inside) params.set('inside',1)
  }
  const url=sourceURL(params.size?'#'+params:'')
  // Pages gives each older review a descriptive catalogue heading. A
  // standalone file can still identify the model separately from its pose.
  const title=assembly?.title || document.querySelector('header h1:not(#title)')?.textContent ||
    (typeof subject==='string'?subject:model.source.replace(/\.py$/,'').replaceAll('_',' '))
  const reference=[model.source,rev,name].filter(Boolean).join(' · ')
  const context=[]
  if (assembly) {
    const pos=assembly.steps.indexOf(name)
    context.push((pos<0?'Alternative':'Step '+(pos+1)+' of '+assembly.steps.length)+' · '+scene.title)
    context.push([option('phase').textContent,option('along').textContent,option('poseResult').textContent].join(' · '))
  } else if (!fallback && scene.title && scene.title!=='Model') context.push(scene.title)
  if (!fallback && scene?.series) context.push(option('position').textContent)
  if (at!==null) context.push(option('sample').textContent)
  if (fixed || fallback) {
    const png=fallback?model.fallback:assembly?currentCheck()?.still:scene?.drawing
    if (typeof png!=='string') throw Error(wrong)
    const image=new Image()
    image.src='data:image/png;base64,'+png
    await image.decode()
    const frame={rev,name,at,kind:fallback?'fallback':'drawing',width:image.naturalWidth,height:image.naturalHeight,
      ...(assembly?{...joinState(),paths:false,inside:false}:{})}
    context.push(fallback?'Shaded views':assembly?'Recorded CAD still':'Original drawing')
    return {frame,image,title,url,context,reference}
  }
  if (!glProgram || gl.isContextLost()) throw Error('This sketch needs WebGL 2. Ask for the PNG.')
  const frame=saved || {rev,name,at,kind:'3d',...cameraState()}
  if (frame.kind!=='3d' || !validView(frame)) throw Error(wrong)
  context.push(...viewDetails(frame))
  return {frame,title,url,context,reference,...renderFrame(frame)}
}

function installPortable() {
  canvas.addEventListener('touchstart',e=>e.preventDefault(),{passive:false})
  const button=document.createElement('button'), resume=document.createElement('button')
  const status=document.createElement('p')
  const style=document.createElement('style')
  style.textContent=`
    #stage nav button,#stage nav select{min-height:42px}
    #sketch{display:inline-flex;align-items:center;gap:4px}
    #frameImage,#tourImage{display:inline-flex;align-items:center;justify-content:center;gap:4px}
    #tourDraw{min-height:40px;color:var(--green);flex-shrink:0}
    #stage{container-type:inline-size}
    #stage #view{min-width:0}
    @container(max-width:550px){
      #stage nav,#stage #tools{gap:4px;flex-wrap:nowrap;min-width:0}
      #stage nav button{flex-shrink:0;padding-inline:5px}
      #stage #frameImage svg,#stage #sketch svg,#stage #measure::before,#stage #measure span{display:none}
    }
    #stage .sketch-status[data-sketch-error]{position:absolute;inset:auto 10px 45px;background:#fff2df;padding:10px;z-index:3}
    /* Leave the manual view's orientation compass and scale readable. */
    #stage #resume{position:absolute;z-index:2;right:10px;bottom:122px;min-height:42px;color:var(--green);border-color:var(--green)}
    .watching #stage #resume{bottom:auto;top:10px}
    @container(max-width:549px){
      .assembling:not(.watching) #stage #resume{right:8px;bottom:100px;max-width:74px;
        padding:5px 6px;font-size:.81rem;line-height:1.2}
    }
    @container(max-width:355px){
      .watching #stage #resume,#tourTools button{padding-inline:6px;font-size:.78rem}
    }
    .assembling #stage nav,.assembling #stage #tools{flex-wrap:nowrap;min-width:0}
    .assembling #view{min-width:0;flex-shrink:1}
    .assembling #stage nav button{flex-shrink:0}
    .assembling #stage{container-type:inline-size}
    @container(max-width:445px){
      .assembling #stage nav,.assembling #stage #tools{gap:4px}
      .assembling #stage nav button,.assembling #stage nav select{padding-inline:5px;font-size:.8rem}
      .assembling #stage #measure::before,.assembling #stage #sketch svg{display:none}
    }
    @container(max-width:380px){
      .assembling #stage #measure span{display:none}
      .assembling #stage nav button,.assembling #stage nav select{font-size:.77rem}
    }
    @container(max-width:340px){
      .assembling #stage #inside{max-width:52px;padding-block:4px;line-height:1.15}
    }
    @media(max-height:540px) and (orientation:landscape) and (max-width:710px){
      .assembling aside{padding:0 10px}
      #assembly #joinNav button,#assembly #buildLabel>*{padding-inline:6px;font-size:.8rem}
      #joinList::before{display:none}
    }
    @media(max-width:360px),(max-height:540px) and (orientation:landscape) and (max-width:710px){
      #assembly #joinControls{display:grid;grid-template-columns:40px 1fr 1fr 40px}
      #playJoin,#joinRate{grid-column:span 2;max-width:none}
      #track{grid-column:span 2}
    }
    @media(max-width:550px),(max-height:540px) and (orientation:landscape){
      .assembling #stage nav button,.assembling #stage nav select{padding-inline:5px}
      .assembling #sketch svg,.assembling #measure::before{display:none}
      #tourHead #tourDraw,#tourHead #inspectStep,#tourHead #tourVideo{padding-inline:6px;min-width:0}
    }
    @media(max-width:400px){
      #tourHead #tourVideo svg{display:none}
      #tourHead #tourDraw,#tourHead #inspectStep,#tourHead #tourVideo{font-size:.77rem}
    }
    #stage:has(#measure[aria-pressed=true]) #canvas{cursor:crosshair}
    @media(max-width:425px){
      #stage nav,#stage #tools{flex-wrap:nowrap}
      #stage #tools,#stage nav #view{min-width:0}
      #stage nav button{flex-shrink:0}
      #stage nav button,#stage nav select{padding-inline:5px}
      #sketch svg{display:none}
    }
    @media(max-width:370px){
      #stage nav button,#stage nav select{font-size:11.5px}
    }
    @media(max-width:350px){
      #stage nav #measure{max-width:68px;line-height:1.15;padding-block:4px}
    }
    @container(max-width:370px){
      #stage nav button,#stage nav select{padding-inline:4px;font-size:.73rem}
      #stage #measure{max-width:65px;line-height:1.15;padding-block:4px}
    }`
  document.head.append(style)
  button.id='sketch'
  button.className='primary'
  button.innerHTML=icon('pen')+' Draw'
  button.firstElementChild.setAttribute('width',16)
  button.firstElementChild.setAttribute('height',16)
  button.title='Draw on this view'
  resume.id='resume'
  resume.textContent='Resume sketch'
  status.setAttribute('role','status')
  option('toggle').after(button)
  button.after(imageButton(currentImage))
  const measure=option('measure')
  measure.setAttribute('aria-label','Mark / measure')
  measure.innerHTML='Mark<span> / measure</span>'
  if (model.walkthroughs) {
    // The sidebar disappears in the player. Keep the draft with its canvas
    // in the standalone file, the local reader and the published copy.
    option('stage').append(resume)
    option('tourVideo').before(imageButton(currentImage,'tourImage'))
    status.className='sketch-status'
    option('stage').append(status)
    if (glProgram && typeof theater!=='undefined' && theater?.freeze) {
      const draw=document.createElement('button')
      draw.id='tourDraw'
      draw.textContent='Draw'
      draw.title='Pause and draw on this frame'
      draw.onclick=()=>button.click()
      option('tourImage').before(draw)
    }
  } else option('linkWarning').after(resume,status)
  sketchLauncher({capture:portableCapture,button,resume,status})
}

// The review unpacks its CAD meshes asynchronously, even on file://.
const notice=option('notice')
if (notice.hidden) installPortable()
else {
  const ready=new MutationObserver(()=>{
    if (!notice.hidden) return
    ready.disconnect()
    installPortable()
  })
  ready.observe(notice,{attributes:true,attributeFilter:['hidden']})
}
