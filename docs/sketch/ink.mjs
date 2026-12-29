// All geometry lives on the original sheet, in CSS pixels. Viewport changes,
// pinch and pan never rewrite a stroke or change what lies underneath it.
const swatches = [
  ['Red', '#cb2544'], ['Blue', '#175ccd'], ['Purple', '#893ab8'],
  ['Green', '#007555'], ['Orange', '#b64a00'], ['Slate', '#294659']
]

export function colour(index) {
  const [name, hex] = swatches[index % swatches.length]
  return {name, hex}
}

export const distance = (a, b) => Math.hypot(a[0]-b[0], a[1]-b[1])

function toSegment([x,y], [a,b], [c,d]) {
  const u=c-a, v=d-b
  const t=Math.max(0, Math.min(1, ((x-a)*u+(y-b)*v)/(u*u+v*v || 1)))
  return Math.hypot(x-a-t*u, y-b-t*v)
}

// Ramer–Douglas–Peucker with an explicit stack for a long, uninterrupted line.
export function simplify(points, tolerance) {
  if (points.length <= 2) return points
  const last = points.length-1, pending = [[0,last]], keep = new Set([0,last])
  while (pending.length) {
    const [a,b] = pending.pop()
    let max=tolerance, split
    for (let i=a+1; i<b; i++) {
      const d = toSegment(points[i], points[a], points[b])
      if (d>max) { max=d; split=i }
    }
    if (split) {
      keep.add(split)
      pending.push([a,split],[split,b])
    }
  }
  return points.filter((_,i) => keep.has(i))
}

export function bounds(points) {
  let left=Infinity, top=Infinity, right=-Infinity, bottom=-Infinity
  for (const [x,y] of points) {
    left=Math.min(left,x)
    top=Math.min(top,y)
    right=Math.max(right,x)
    bottom=Math.max(bottom,y)
  }
  return {left,top,right,bottom,width:right-left,height:bottom-top}
}

export function completeStroke(points, tool, zoom) {
  const {width,height}=bounds(points)
  const dot=Math.hypot(width,height)*zoom<4
  const path=dot ? points.slice(0,1) : simplify(points,.6/zoom)
  // Keep the digital ink and the copy passed to chat on the same grid.
  const snapped=path.map(p=>p.map(x=>Math.round(x*8)/8))
  return {points:snapped, tool:dot?'dot':tool, width:Math.max(.5,Math.round(24/zoom)/8)}
}

// The line is exactly what the author drew. Only the head follows the last
// few pixels, so a curved arrow can show a turn as well as a displacement.
export function arrowHead({points,width}) {
  const [x,y]=points.at(-1)
  let i=points.length-2
  while (i>0 && distance(points[i],[x,y])<4*width) i--
  const [a,b]=points[i], angle=Math.atan2(y-b,x-a)
  const size=i>0?4.6*width:Math.min(4.6*width,Math.max(2*width,distance([x,y],[a,b])*.7))
  return [-.53,.53].map(t=>[x-size*Math.cos(angle+t), y-size*Math.sin(angle+t)])
}

function gapToStroke(point, stroke, stop=-Infinity) {
  const {points,tool,width}=stroke
  let gap=distance(points[0],point)-width*(tool==='dot'?1.55:.5)
  for (let i=1; i<points.length; i++) {
    if (gap<=stop) return gap
    gap=Math.min(gap,toSegment(point,points[i-1],points[i])-width/2)
  }
  if (tool==='arrow') for (const p of arrowHead(stroke))
    gap=Math.min(gap,toSegment(point,points.at(-1),p)-width/2)
  return gap
}

export function nearStroke(point, stroke, radius) {
  return gapToStroke(point,stroke,radius)<=radius
}

export function closestMark(notes,point,radius) {
  let result
  for (const note of notes) for (const stroke of note.strokes) {
    const gap=gapToStroke(point,stroke)
    if (gap<=radius) {
      radius=gap
      result=stroke
    }
  }
  return result
}

// Keep the numbers and colours of the other notes stable. An empty slot
// disappears from the toolbar and can be reused by the next new note.
export function moveMark({notes,index},stroke) {
  if (!stroke || notes[index].strokes.includes(stroke)) return notes
  return notes.map((n,i)=>{
    if (i===index) return {...n,strokes:[...n.strokes,stroke]}
    if (n.strokes.includes(stroke)) return {...n,strokes:n.strokes.filter(s=>s!==stroke)}
    return n
  })
}

export function drawStroke(ctx, stroke, hex) {
  const {points,width,tool}=stroke
  const dot=points.length===1
  ctx.lineJoin=ctx.lineCap='round'
  ctx.beginPath()
  ctx.moveTo(...points[0])
  if (dot) ctx.lineTo(...points[0])
  for (let i=1; i<points.length; i++) ctx.lineTo(...points[i])
  if (tool==='arrow' && !dot) {
    const [a,b]=arrowHead(stroke)
    ctx.moveTo(...a)
    ctx.lineTo(...points.at(-1))
    ctx.lineTo(...b)
  }
  // White keyline keeps ink legible over both a black part and a coloured cut.
  for (const [ink,extra] of [['#ffffffea',.94],[hex,0]]) {
    ctx.strokeStyle=ink
    ctx.lineWidth=width*((dot?3.1:1)+extra)
    ctx.stroke()
  }
}

export function drawBadge(ctx, position, index, radius) {
  ctx.fillStyle=colour(index).hex
  ctx.strokeStyle='#fff'
  ctx.lineWidth=radius*.18
  ctx.beginPath()
  ctx.arc(...position,radius,0,Math.PI*2)
  ctx.fill()
  ctx.stroke()
  ctx.font='bold '+radius*(index<9?1.12:.94)+'px system-ui, sans-serif'
  ctx.textAlign='center'
  ctx.textBaseline='middle'
  ctx.fillStyle='#fff'
  ctx.fillText(index+1,position[0],position[1]+radius*.025)
}

// Prefer the outside of a loop, so the badge doesn't hide the detail inside.
function enclosed([x,y],{points}) {
  if (points.length<4) return false
  let inside=false, [a,b]=points.at(-1)
  for (const [u,v] of points) {
    if ((v>y)!==(b>y) && x<(a-u)*(y-v)/(b-v)+u) inside=!inside
    a=u
    b=v
  }
  return inside
}

// Place one number near the first stroke, clear of the tip of an arrow.
// A number, colour and short leader all identify the same note.
export function badges(notes, radius, box) {
  const placed=[]
  const strokes=notes.flatMap(n=>n.strokes)
  return notes.map(({strokes:group})=>{
    if (!group.length) return
    const origin=group[0].points[0]
    let best, cost=Infinity
    for (let i=0; i<24; i++) {
      const angle=Math.PI*(i%8-3)/4
      const length=radius*(1.85+1.25*Math.floor(i/8))
      const p=[origin[0]+Math.cos(angle)*length,origin[1]+Math.sin(angle)*length]
      const outside=box && (p[0]<box.x+radius || p[0]>box.x+box.width-radius ||
        p[1]<box.y+radius || p[1]>box.y+box.height-radius)
      const penalty=i+(outside?150:0)+30*Number(strokes.some(s=>enclosed(p,s)))+
        60*Number(strokes.some(s=>nearStroke(p,s,radius*1.25)))+
        100*placed.filter(q=>distance(q,p)<radius*2.35).length
      if (penalty<cost) { best=p; cost=penalty }
      if (penalty===i) break
    }
    placed.push(best)
    return {origin,position:best}
  })
}

export function drawNotes(ctx, notes, pins, radius) {
  notes.forEach(({strokes},i)=>{
    for (const stroke of strokes) drawStroke(ctx,stroke,colour(i).hex)
  })
  pins.forEach((pin,i)=>{
    if (!pin) return
    const {origin,position}=pin
    drawStroke(ctx,{points:[origin,position],width:radius*.12},colour(i).hex)
    drawBadge(ctx,position,i,radius)
  })
}

// A two-finger gesture maps the same point on the sheet from the old
// midpoint to the new one. Limit magnification without losing the pivot.
export function transformView({x,y,scale}, before, after, ratio, fit) {
  const next=Math.max(fit*.45, Math.min(fit*10,scale*ratio))
  return {x:after[0]-(before[0]-x)*next/scale, y:after[1]-(before[1]-y)*next/scale, scale:next}
}

export const onPaper = ({x,y,scale}, [u,v]) => [(u-x)/scale,(v-y)/scale]

export function newNote() {
  return {text:'',strokes:[]}
}

export const used=note=>note.strokes.length>0 || note.text.trim()!==''

// Undo a whole gesture (including an eraser sweep) in one step. Unchanged
// strokes are shared, so the stack never contains images or point copies.
export function historyFor(notes,index=0) {
  const undo=[], redo=[]
  let current={notes,index}
  function move(from,to) {
    if (!from.length) return
    to.push(current)
    current=from.pop()
  }
  return {
    get value() { return current },
    get canUndo() { return undo.length>0 },
    get canRedo() { return redo.length>0 },
    select(index) { current={...current,index} },
    commit(next,index=current.index) {
      undo.push(current)
      if (undo.length>100) undo.shift()
      current={notes:next,index}
      redo.length=0
    },
    undo() { move(undo,redo) },
    redo() { move(redo,undo) }
  }
}
