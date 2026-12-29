import {badges, closestMark, colour, completeStroke, distance, drawNotes, drawStroke, moveMark, nearStroke, onPaper, transformView} from './ink.mjs'
import {boxFor, hitLabel} from './sheet.mjs'

const midpoint=([p,q])=>[(p[0]+q[0])/2,(p[1]+q[1])/2]

// A stationary hold lifts the target out from underneath the finger. Paint
// the magnifier only on the editor surface, never into the exported sketch.
function loupe(ctx,canvas,x,y,width,height,hex) {
  const radius=49, left=Math.max(radius+5,Math.min(width-radius-5,x))
  const top=y<radius+102?y+94:y-94
  const sx=canvas.width/width, sy=canvas.height/height
  ctx.save()
  ctx.translate(left,top)
  ctx.fillStyle='#f6f8f6'
  ctx.beginPath()
  ctx.arc(0,0,radius,0,Math.PI*2)
  ctx.clip()
  ctx.fillRect(-radius,-radius,2*radius,2*radius)
  ctx.drawImage(canvas,(x-24)*sx,(y-24)*sy,48*sx,48*sy,-radius,-radius,radius*2,radius*2)
  for (const [color,size] of [['white',4],[hex,2]]) {
    ctx.beginPath()
    ctx.arc(0,0,radius-3,0,2*Math.PI)
    for (let i=0;i<4;i++) {
      ctx.moveTo(2,0)
      ctx.lineTo(13,0)
      ctx.rotate(Math.PI/2)
    }
    ctx.strokeStyle=color
    ctx.lineWidth=size
    ctx.stroke()
  }
  ctx.restore()
}

export function mountPaper({canvas,layer,fit,source,history,tool,commit,select,tip,toast}) {
  const ctx=canvas.getContext('2d'), live=layer.getContext('2d')
  const prompt=tip.textContent
  const fingers=new Map()
  let view, width, height, normal=1, draft, pins=[], panning=false, request, moved=false, hold
  let fitInk=history.value.notes.some(n=>n.strokes.length), clipped=false
  const pad=source.image?14:0

  // The sheet and its numbered strokes stay still while a finger draws.
  // Both the view and notes are replaced on change. Only then do we need
  // to draw the model again and find space for each number.
  let paintedView, paintedNotes
  function background(shown) {
    paintedView=view
    paintedNotes=shown
    const {scale,x,y}=view
    ctx.setTransform(canvas.width/width,0,0,canvas.height/height,0,0)
    ctx.clearRect(0,0,width,height)
    ctx.save()
    ctx.translate(x,y)
    ctx.scale(scale,scale)
    // Keep an uncluttered margin around the captured frame. Anything drawn
    // out there goes into the handoff too, even if it is now off screen.
    const spacing=20 * 2**Math.round(-Math.log2(scale))
    ctx.fillStyle='#cedbd6'
    for (let u=-Math.floor(x/scale/spacing)*spacing; u<(width-x)/scale; u+=spacing) {
      for (let v=-Math.floor(y/scale/spacing)*spacing; v<(height-y)/scale; v+=spacing) {
        ctx.beginPath()
        ctx.arc(u,v,1/scale,0,Math.PI*2)
        ctx.fill()
      }
    }
    const {image,frame}=source
    if (image) ctx.drawImage(image,0,0,frame.width,frame.height)
    const radius=11.5/scale
    pins=badges(shown,radius,{x:-x/scale,y:-y/scale,width:width/scale,height:height/scale})
    drawNotes(ctx,shown,pins,radius)
    ctx.restore()
  }

  function paint() {
    request=null
    const {notes,index}=history.value
    const {scale,x,y}=view
    const shown=draft?.preview || notes
    if (paintedView!==view || paintedNotes!==shown) background(shown)
    live.setTransform(layer.width/width,0,0,layer.height/height,0,0)
    live.clearRect(0,0,width,height)
    if (draft?.aim || draft?.tool==='pick') {
      const [u,v]=draft.points[0]
      loupe(live,canvas,u*scale+x,v*scale+y,width,height,colour(index).hex)
    } else if (draft && draft.tool!=='erase') {
      live.translate(x,y)
      live.scale(scale,scale)
      drawStroke(live,{points:draft.points,width:3/scale,tool:draft.tool},colour(index).hex)
    } else if (!draft && pins[index] && pins.some((pin,i)=>pin && i!==index)) {
      // The active number stands out even when two notes share a colour.
      // Keep the focus ring out of the picture sent to chat.
      const [u,v]=pins[index].position
      live.beginPath()
      live.arc(x+u*scale,y+v*scale,14,0,Math.PI*2)
      live.strokeStyle=colour(index).hex
      live.lineWidth=2
      live.stroke()
    }
    fit.hidden=!moved && !clipped
    const picking=tool()==='pick', pan=tool()==='pan'
    tip.hidden=!!draft || panning || (!picking && (moved || (!pan && notes.some(n=>n.strokes.length))))
    tip.classList.toggle('picking',picking)
    if (!tip.hidden) tip.textContent=picking?'Tap marks to move them to note '+(index+1):
      pan?'Drag the sheet · Pinch to zoom':prompt
  }

  function redraw() {
    request??=requestAnimationFrame(paint)
  }

  function reset() {
    const {notes}=history.value
    const hasInk=notes.some(n=>n.strokes.length)
    const box=fitInk && hasInk?boxFor(source.frame,notes,!source.image):
      {x:0,y:0,width:source.frame.width,height:source.frame.height}
    const scale=Math.min((width-pad)/box.width,(height-pad)/box.height,normal*3)
    view={x:width/2-(box.x+box.width/2)*scale,y:height/2-(box.y+box.height/2)*scale,scale}
    // Ink in the margin might leave the viewport after turning the phone.
    moved=false
    clipped=!fitInk && notes.some(n=>n.strokes.some(s=>s.points.some(([u,v])=>
      u*scale+view.x<0 || u*scale+view.x>width || v*scale+view.y<0 || v*scale+view.y>height)))
    redraw()
  }
  function fitAll() {
    fitInk=history.value.notes.some(n=>n.strokes.length)
    reset()
  }
  function resetView() {
    const saved={width,height,view,fitInk,moved,clipped}
    fitInk=false
    reset()
    return ()=>{
      if (width!==saved.width || height!==saved.height) return fitAll()
      ;({view,fitInk,moved,clipped}=saved)
      redraw()
    }
  }
  fit.onclick=fitAll

  function reveal(index) {
    // Keep a useful close-up unless the selected note is off the screen.
    const {x,y,scale}=view
    const strokes=history.value.notes[index].strokes
    if (strokes.length && !strokes.some(s=>s.points.some(([u,v])=>
      x+u*scale>=0 && x+u*scale<=width && y+v*scale>=0 && y+v*scale<=height)))
      fitAll()
  }

  function resize() {
    const w=canvas.clientWidth,h=canvas.clientHeight
    if (!w || !h || (w===width && h===height)) return
    const old=[width/2,height/2], ratio=Math.min(2.5,devicePixelRatio||1)
    width=w
    height=h
    normal=Math.max(.01,Math.min((w-pad)/source.frame.width,(h-pad)/source.frame.height))
    canvas.width=layer.width=Math.round(width*ratio)
    canvas.height=layer.height=Math.round(height*ratio)
    // Fit to ink only on an explicit Fit or when reopening a drawing.
    // Rotating a phone twice should not enlarge a half-drawn idea.
    if (!view || !moved) reset()
    else {
      view=transformView(view,old,[w/2,h/2],1,normal)
      redraw()
    }
  }

  const observer=new ResizeObserver(resize)
  observer.observe(canvas)
  resize()

  function position(e) {
    const rect=canvas.getBoundingClientRect()
    return [e.clientX-rect.left,e.clientY-rect.top]
  }
  function addPoint(e) {
    const point=onPaper(view,position(e)), previous=draft.points.at(-1)
    if (previous && distance(previous,point)*view.scale<.4) return
    if (draft.aim || draft.tool==='pick') {
      draft.points=[point]
      if (draft.tool==='pick') {
        const picked=closestMark(history.value.notes,point,13/view.scale)
        if (picked!==draft.picked) {
          draft.picked=picked
          draft.preview=moveMark(history.value,picked)
        }
      }
      redraw()
      return
    }
    draft.points.push(point)
    if (draft.tool==='erase') {
      const r=10/view.scale
      const count=previous?Math.ceil(distance(previous,point)/r):1
      const samples=Array.from({length:count},(_,i)=>previous?
        point.map((v,k)=>v+(previous[k]-v)*i/count):point)
      const notes=draft.preview || history.value.notes
      const next=notes.map(n=>{
        const strokes=n.strokes.filter(s=>!samples.some(p=>nearStroke(p,s,r)))
        return strokes.length===n.strokes.length?n:{...n,strokes}
      })
      if (next.some((n,i)=>n!==notes[i])) draft.preview=next
    }
    redraw()
  }
  function finish() {
    const {notes,index}=history.value
    if (draft.tool==='pick' || draft.tool==='erase') {
      if (draft.preview && draft.preview!==notes) commit(draft.preview)
      else if (draft.tool==='pick') toast(draft.picked?'Already in this note':'Tap closer to a mark')
      return
    }
    const stroke=completeStroke(draft.points,draft.tool,view.scale)
    let message
    if (stroke.tool==='dot') {
      let closest=19, target=-1
      pins.forEach((pin,i)=>{
        if (!pin) return
        const d=distance(pin.position,stroke.points[0])*view.scale
        if (d<closest) { closest=d; target=i }
      })
      if (target!==-1 && !draft.aim) return select(target)
      const hit=source.sample?.(...stroke.points[0])
      if (hit) message=hitLabel(hit)
      else if (draft.aim) message='No mesh at this point'
    }
    commit(notes.map((n,i)=>i===index?{...n,strokes:[...n.strokes,stroke]}:n))
    if (message) toast(message)
  }
  // Chromium can treat a fast pen lift as a fling and swallow the very
  // next tap on a tool. Cancel default touch handling on the paper only.
  canvas.addEventListener('touchstart',e=>e.preventDefault(),{passive:false})
  canvas.onpointerdown=e=>{
    if (e.button!==0 && e.button!==1) return
    e.preventDefault()
    canvas.setPointerCapture(e.pointerId)
    fingers.set(e.pointerId,position(e))
    // The first finger can already have drawn a short line when the other
    // lands. Roll the entire provisional gesture back, even for the eraser.
    if (fingers.size>1 || tool()==='pan' || e.shiftKey || e.button===1) {
      clearTimeout(hold)
      draft=null
      panning=true
      redraw()
    } else {
      draft={tool:tool(),points:[]}
      addPoint(e)
      if (source.sample && draft.tool==='pen' && e.pointerType==='touch') {
        hold=setTimeout(()=>{
          if (!draft || draft.points.some(p=>distance(p,draft.points[0])*view.scale>5)) return
          draft.aim=true
          draft.points=[draft.points.at(-1)]
          redraw()
        },350)
      }
    }
  }
  canvas.onpointermove=e=>{
    if (!fingers.has(e.pointerId)) return
    const before=[...fingers.values()]
    fingers.set(e.pointerId,position(e))
    if (panning) {
      const after=[...fingers.values()]
      if (before.length===2) {
        const ratio=distance(...after)/Math.max(1,distance(...before))
        view=transformView(view,midpoint(before),midpoint(after),ratio,normal)
      } else if (before.length===1) {
        view=transformView(view,before[0],after[0],1,normal)
      }
      moved=true
      redraw()
    } else if (draft) {
      for (const p of e.getCoalescedEvents?.() || []) addPoint(p)
      addPoint(e)
    }
  }
  function release(e) {
    if (!fingers.delete(e.pointerId)) return
    clearTimeout(hold)
    if (draft && e.type==='pointerup') {
      addPoint(e)
      finish()
    }
    draft=null
    if (!fingers.size) panning=false
    redraw()
  }
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=release
  canvas.oncontextmenu=e=>e.preventDefault()
  canvas.onwheel=e=>{
    e.preventDefault()
    if (fingers.size) return
    const p=position(e)
    view=transformView(view,p,p,Math.exp(-e.deltaY*.002),normal)
    moved=true
    redraw()
  }
  return {
    redraw,reveal,resetView,
    get busy(){return fingers.size>0},
    dispose(){
      clearTimeout(hold)
      observer.disconnect()
      cancelAnimationFrame(request)
    }
  }
}
