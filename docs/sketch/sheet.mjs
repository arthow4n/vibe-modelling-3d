import {badges, bounds, colour, distance, drawBadge, drawNotes, used} from './ink.mjs'
import {encodeSketch, linkWithInk, noteHeading} from './transfer.mjs'

export function boxFor({width,height}, notes, blank=false) {
  const points=notes.flatMap(n=>n.strokes.flatMap(s=>s.points))
  if (!blank || !points.length) points.push([0,0],[width,height])
  const box=bounds(points)
  const maxPen=notes.reduce((w,n)=>n.strokes.reduce((v,s)=>Math.max(v,s.width),w),0)
  const pad=Math.max(26,5*maxPen,Math.max(box.width,box.height)*.075)
  const w=Math.max(box.width+pad*2, blank?width*.55:0)
  const h=Math.max(box.height+pad*2, w*.45)
  return {x:(box.right+box.left-w)/2,y:(box.bottom+box.top-h)/2,width:w,height:h}
}

// Pinching in makes a precise line very thin when we put it back in the
// full view. If the marks fit together in a meaningful enlargement, keep
// both scales. The full view still locates the detail on the assembly.
export function detailBox(notes, overviewScale) {
  const strokes=notes.flatMap(n=>n.strokes)
  if (!strokes.some(s=>s.width*overviewScale<1.6)) return
  const b=bounds(strokes.flatMap(s=>s.points))
  const span=Math.max(b.width,b.height)
  const pad=Math.max(15/overviewScale,span*.3)
  const width=Math.max(b.width+2*pad,(b.height+2*pad)*1.75,100/overviewScale)
  if (width*overviewScale>230) return
  const height=width/1.75
  return {x:(b.right+b.left-width)/2,y:(b.bottom+b.top-height)/2,width,height}
}

function where([x,y],box) {
  const u=(x-box.x)/box.width, v=(y-box.y)/box.height
  const side=u<.37?'left':u>.63?'right':''
  const band=v<.37?'top':v>.63?'bottom':''
  return [band,side].filter(Boolean).join(' ') || 'centre'
}

function probes({tool,points}) {
  const start=points[0], end=points.at(-1)
  if (tool==='dot') return [['Dot',start]]
  if (tool==='arrow') return [['Tail',start],['Tip',end]]
  const box=bounds(points)
  // Probe inside a roughly closed loop, not a random part crossed by its rim.
  if (points.length>=5 && distance(start,end)<Math.max(box.width,box.height)*.32) {
    return [['Loop centre',[(box.left+box.right)/2,(box.top+box.bottom)/2]]]
  }
  // Sample the middle by length. A long line may have just two vertices.
  let length=0
  const lengths=points.slice(1).map((p,i)=>length+=distance(p,points[i]))
  const i=lengths.findIndex(n=>n>=length/2)
  const t=(lengths[i]-length/2)/(distance(points[i],points[i+1])||1)
  return [['Line midpoint',points[i].map((n,j)=>n*t+points[i+1][j]*(1-t))]]
}

function arrowDirection({points}) {
  const [x,y]=points[0], [u,v]=points.at(-1)
  const directions=['right','down and right','down','down and left','left','up and left','up','up and right']
  return 'Arrow '+directions[(Math.round(Math.atan2(v-y,u-x)*4/Math.PI)+8)%8]
}

export function hitLabel(hit) {
  return hit.part+' ≈ ('+hit.point.map(n=>+n.toFixed(1)).join(', ')+') mm'
}

// Hit tests are hints, never inferred edits or dimensions. Bound the work on
// detailed meshes. Include both ends of a motion and distinguish a miss.
export function describeNote(note, index, box, sample, region) {
  const {name}=colour(index)
  const details=[], hints=[]
  let sampled=false
  if (note.strokes.length) {
    const b=bounds(note.strokes.flatMap(s=>s.points))
    const loc=where([(b.left+b.right)/2,(b.top+b.bottom)/2],box)
    const count=note.strokes.length
    hints.push((count===1?'1 mark':count+' marks')+' · '+loc)
  }
  // A deliberately placed point or arrow often comes after several
  // outline strokes. Keep those anchors in the short text summary.
  const strokes=note.strokes.length>4
    ? [...note.strokes].sort((a,b)=>Number(a.tool==='pen')-Number(b.tool==='pen'))
    : note.strokes
  for (const stroke of strokes.slice(0,4)) {
    if (stroke.tool==='arrow') hints.push(arrowDirection(stroke))
    if (!sample && !region) continue
    const parts=probes(stroke).map(([label,point])=>{
      const hit=sample?.(...point)
      const pane=region?.(...point)
      if (!sample && !pane) return ''
      let text=label+' · '+where(point,box)
      if (hit) {
        sampled=true
        text+=' over '+hitLabel(hit)
      } else if (pane) text+=' in “'+pane+'” (2D)'
      return text
    })
    const line=parts.filter(Boolean).join(' → ')
    if (line && !details.includes(line)) details.push(line)
  }
  if ((sample || details.length) && strokes.length>4)
    details.push('+'+(strokes.length-4)+(strokes.length===5?' more mark':' more marks'))
  const label=(index+1)+'. '+name
  return {index,label,text:note.text,details:details.join(' / '),hint:hints.join(' · '),sampled}
}

export function captions(source, notes) {
  const box=boxFor(source.frame,notes,!source.image)
  return notes.flatMap((n,i)=>used(n)?[describeNote(n,i,box,source.sample,source.region)]:[])
}

// A proposed silhouette can cross several unrelated parts. Keep the
// author's words together and give the sampled geometry its own key.
function locationHeading(rows) {
  return rows.some(row=>row.sampled)?'Under the marks · approximate surface XYZ':'Where the marks fall in the view'
}

export function plainText(source, notes) {
  const lines=[source.image?'Sketch on '+source.title:'New idea · Rough sketch, no scale', ...source.context]
  const rows=captions(source,notes)
  for (const {label,text,hint} of rows) {
    lines.push(label+(hint?' ('+hint+')':'')+(text?' — '+text:''))
  }
  const locations=rows.filter(row=>row.details)
  if (locations.length) {
    lines.push('',locationHeading(rows))
    for (const {index,details} of locations) lines.push((index+1)+'. '+details)
  }
  if (rows.some(row=>row.sampled)) lines.push('Use the notes to decide what to change. Check dimensions in CAD.')
  else if (source.image && !source.sample) lines.push('2D drawing. Locations refer to the image.')
  if (source.reference) lines.push('View · '+source.reference)
  return lines.join('\n')
}

export async function chatText(source, notes) {
  const help=source.url.startsWith('http')?
    'View the sketch locally with node cad_inspection/read-sketch.mjs (paste this text on stdin)':
    'Open this fragment in the matching review or paste into node cad_inspection/read-sketch.mjs --review FILE'
  const lengths=notes.map(n=>n.text.length)
  // Avoid even constructing a huge URL for a transcript. Short, compressible
  // messages still reopen directly, including on earlier compatible viewers.
  if (!lengths.some(Boolean) || lengths.reduce((a,b)=>a+b,0)<=32000) {
    try {
      const url=linkWithInk(source.url,await encodeSketch(source.frame,notes))
      if (url.length<=4000 || !lengths.some(Boolean)) return plainText(source,notes)+'\n'+help+'\n'+url
    } catch (error) {
      if (!lengths.some(Boolean)) throw error
    }
  }
  const marks=notes.map(({text,strokes},i)=>({strokes,text:text?'See note '+(i+1)+' in chat.':''}))
  const code=await encodeSketch(source.frame,marks,lengths)
  const body=notes.map(({text},i)=>text?noteHeading(i)+text:'').join('')
  return plainText(source,marks)+'\n'+help+'\nSend this whole message. The link contains only the view and marks.'+
    body+'\n'+linkWithInk(source.url,code)
}

function wrapText(ctx, text, width) {
  const lines=[]
  for (const paragraph of text.split('\n')) {
    let line=''
    for (const word of paragraph.split(/\s+/)) {
      if (line && ctx.measureText(line+' '+word).width>width) {
        lines.push(line)
        line=''
      }
      if (ctx.measureText(word).width>width) {
        for (const char of word) {
          if (ctx.measureText(line+char).width>width) { lines.push(line); line='' }
          line+=char
        }
      } else line+=(line?' ':'')+word
    }
    lines.push(line)
  }
  return lines
}

// Keep the full original frame at its own pixel resolution. Ink coordinates
// are in the author's logical pixels, independent of editor pan and zoom.
export function markedFrame({image,frame},notes){
  const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d')
  canvas.width=image.naturalWidth||image.width
  canvas.height=image.naturalHeight||image.height
  ctx.drawImage(image,0,0)
  const {width,height}=frame
  ctx.scale(canvas.width/width,canvas.height/height)
  const radius=Math.min(12,Math.max(6,Math.min(width,height)/30))
  drawNotes(ctx,notes,badges(notes,radius,{x:0,y:0,width,height}),radius)
  return canvas
}

// Render the legend into the image itself. Android share targets, chat apps
// and image processors can drop filenames, captions or embedded metadata.
export function picture(source, notes, marksOnly=false) {
  const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d')
  const w=540, inner=w-48, box=boxFor(source.frame,notes,!source.image)
  const scale=Math.min(inner/box.width,740/box.height)
  let y=20
  const paint=[]
  function paragraph(text,font,lineHeight,x=24,ink='#173334') {
    ctx.font=font+' system-ui, sans-serif'
    const lines=wrapText(ctx,text,w-24-x)
    const top=y
    paint.push(()=>{
      ctx.font=font+' system-ui, sans-serif'
      ctx.textAlign='left'
      ctx.textBaseline='top'
      ctx.fillStyle=ink
      lines.forEach((s,i)=>ctx.fillText(s,x,top+i*lineHeight))
    })
    y+=lines.length*lineHeight
  }
  paragraph(source.image?source.title:'New idea','bold 21px',27)
  for (const line of source.image?source.context:['Rough sketch · No scale']) {
    paragraph(line,'500 15px',21,24,'#425f60')
  }
  y+=10
  function illustration(area, zoom) {
    const top=y, height=area.height*zoom
    const pins=badges(notes,11/zoom,area)
    paint.push(()=>{
      ctx.save()
      ctx.fillStyle='#f3f5f3'
      ctx.beginPath()
      ctx.roundRect(16,top,w-32,height,14)
      ctx.fill()
      ctx.clip()
      ctx.translate((w-area.width*zoom)/2,top)
      ctx.scale(zoom,zoom)
      ctx.translate(-area.x,-area.y)
      if (source.image) ctx.drawImage(source.image,0,0,source.frame.width,source.frame.height)
      drawNotes(ctx,notes,pins,11/zoom)
      ctx.restore()
    })
    y+=height+18
  }
  illustration(box,scale)
  const detail=source.image && detailBox(notes,scale)
  if (detail) {
    paragraph('Enlarged detail','600 15px',25,24,'#425f60')
    illustration(detail,inner/detail.width)
  }
  const rows=marksOnly?[]:captions(source,notes)
  rows.forEach(({text,index:i})=>{
    const row=y
    paint.push(()=>drawBadge(ctx,[37,row+10],i,12))
    paragraph(text || colour(i).name+' marks','600 18px',24,61)
    y+=12
  })
  const locations=rows.filter(row=>row.details)
  if (locations.length) {
    y+=6
    paragraph(locationHeading(rows),'650 16px',25)
    for (const {index,details} of locations) {
      paragraph((index+1)+'. '+details,'400 14px',19,24,'#455e61')
      y+=4
    }
  }
  if (source.reference) {
    y+=8
    paragraph('View · '+source.reference,'500 14px',19,24,'#455e61')
  }
  y+=8
  const resolution=Math.min(2.5,12000/y,Math.sqrt(15000000/(w*y)))
  if (resolution<1) throw RangeError('Too much text for one image. Use Copy for chat.')
  canvas.width=Math.ceil(w*resolution)
  canvas.height=Math.ceil(y*resolution)
  ctx.scale(resolution,resolution)
  ctx.fillStyle='#fff'
  ctx.fillRect(0,0,w+1,y+1)
  for (const run of paint) run()
  return canvas
}
