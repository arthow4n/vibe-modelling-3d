// Adapter for the classic script in cad_inspection/review.html. Use the same
// renderer and surface picker as the live review, including cuts and motion.
// portable.txt lists the modules in dependency order for offline export.
import {sketchLauncher} from './launch.mjs'
import {sourceURL} from './transfer.mjs'
import {icon} from './ui.mjs'

const option=id=>document.getElementById(id)
const cameraState=()=>({
  width:w,height:h,axes,center,fit,zoom,pan,clip,marks:[...marks],hidden:[...hidden],
  cap:option('cap').checked,arrows:option('arrows').checked,finish:option('finish').checked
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

// Re-render at the author's aspect ratio, before WebGL discards the frame.
// No pose, camera or measurement change escapes this synchronous operation.
function renderFrame(s) {
  const previous=cameraState(), wasDrawing=drawing
  const noArrows=option('arrowsOption').hidden
  function apply(state) {
    ;({width:w,height:h,axes,center,fit,zoom,pan,clip,marks}=state)
    hidden.clear()
    for (const name of state.hidden) hidden.add(name)
    for (const id of ['cap','arrows','finish']) option(id).checked=state[id]
  }
  try {
    apply(s)
    drawing=false
    refreshParts()
    dpr=Math.min(2.5,1920/Math.max(w,h))
    const image=document.createElement('canvas'), ctx=image.getContext('2d')
    for (const surface of [canvas,overlay,image]) {
      surface.width=Math.round(w*dpr)
      surface.height=Math.round(h*dpr)
    }
    pen.setTransform(dpr,0,0,dpr,0,0)
    gl.viewport(0,0,canvas.width,canvas.height)
    draw()
    ctx.fillStyle='#f3f5f3'
    ctx.fillRect(0,0,image.width,image.height)
    ctx.drawImage(canvas,0,0)
    ctx.drawImage(overlay,0,0)
    const inputs={w,h,pan,scale,axes,center,items,hidden:new Set(hidden),clip}
    function sample(x,y) {
      if (x<0 || y<0 || x>=inputs.w || y>=inputs.h) return
      const hit=surfaceAt(inputs,x,y)
      if (hit) return {part:hit.name,point:hit.point}
    }
    return {image,sample}
  } finally {
    apply(previous)
    drawing=wasDrawing
    refreshParts()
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
  if (s.hidden.length) {
    const shown=scene.parts.map(p=>p.name).filter(name=>!s.hidden.includes(name))
    details.push(shown.length<s.hidden.length?'Visible · '+shown.join(', '):'Hidden · '+s.hidden.join(', '))
  }
  const lines=[details.join(' · ')]
  s.marks.forEach(({name,point},i)=>lines.push('AB'[i]+' · '+name+' ≈ ('+xyz(point)+') mm'))
  if (s.marks.length===2) lines.push('AB ≈ '+len(sub(s.marks[0].point,s.marks[1].point)).toFixed(1)+' mm')
  return lines
}

async function portableCapture(saved) {
  if (typeof pause==='function') pause()
  // Keep the selected points in the snapshot without leaving the next
  // tap armed when the user returns to browsing.
  if (measuring) { setMeasuring(false); feedback() }
  const wrong='This sketch needs the original review and pose. Ask for the PNG.'
  if (saved && saved.rev!==rev) throw Error(wrong)
  const fallback=saved?saved.kind==='fallback':!glProgram && !!model.fallback
  const fixed=saved?saved.kind==='drawing':drawing
  const name=fallback?'':scene?.name
  const at=!fallback && !fixed && scene?.evidence?.moving?scene.evidence.samples[step]:null
  if (saved && (name!==saved.name || at!==saved.at)) throw Error(wrong)
  const params=new URLSearchParams()
  if (name) params.set('view',name)
  if (at!==null) params.set('at',at)
  const url=sourceURL(params.size?'#'+params:'')
  // Pages gives each older review a descriptive catalogue heading. A
  // standalone file can still identify the model separately from its pose.
  const title=document.querySelector('header h1:not(#title)')?.textContent ||
    (typeof subject==='string'?subject:model.source.replace(/\.py$/,'').replaceAll('_',' '))
  const reference=[model.source,rev,name].filter(Boolean).join(' · ')
  const context=[]
  if (!fallback && scene.title && scene.title!=='Model') context.push(scene.title)
  if (!fallback && scene?.series) context.push(option('position').textContent)
  if (at!==null) context.push(option('sample').textContent)
  if (fixed || fallback) {
    const png=fallback?model.fallback:scene?.drawing
    if (!png) throw Error(wrong)
    const image=new Image()
    image.src='data:image/png;base64,'+png
    await image.decode()
    const frame={rev,name,at,kind:fallback?'fallback':'drawing',width:image.naturalWidth,height:image.naturalHeight}
    context.push(fallback?'Shaded views':'Original drawing')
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
  option('linkWarning').after(resume,status)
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
