import {sketchLauncher} from './launch.mjs'
import {sourceURL} from './transfer.mjs'
import {icon} from './ui.mjs'
import {imageButton} from './image.mjs'

// A few reviews combine the orbit view with live SVG sections, or switch
// entirely to drawings. Keep their geometry, layout and captions together.
// Capture only the review stage, never the surrounding page or device UI.
async function diagram(svg,w,h) {
  const copy=svg.cloneNode(true)
  const originals=[svg,...svg.querySelectorAll('*')]
  const styles=['fill','fill-rule','stroke','stroke-width','stroke-linejoin','stroke-dasharray',
    'font-family','font-size','font-weight','text-anchor','visibility','background-color']
  ;[copy,...copy.querySelectorAll('*')].forEach((el,i)=>{
    const style=getComputedStyle(originals[i])
    for (const name of styles) el.style.setProperty(name,style.getPropertyValue(name))
  })
  copy.setAttribute('width',w)
  copy.setAttribute('height',h)
  const img=new Image()
  img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(copy))
  await img.decode()
  return img
}

const round=n=>Math.round(n*100)/100

// A changed section or part layout must not silently inherit yesterday's ink.
function fingerprint(text) {
  let value=0
  for (let i=0;i<text.length;i++) value=Math.imul(31,value)+text.charCodeAt(i)|0
  return value
}

// Engines round the trigonometry in a computed SVG path slightly differently.
// Compare the layout to a millionth of a drawing unit, well below a pixel.
function layoutStamp(nodes) {
  const contents=nodes.map(n=>{
    if (n instanceof SVGSVGElement) return n.outerHTML.replace(
      /-?\d+(?:\.\d+(?:e[+-]?\d+)?|e[+-]\d+)/g,s=>String(Math.round(Number(s)*1e6)/1e6))
    return n instanceof HTMLImageElement?n.getAttribute('src'):n.textContent
  })
  return fingerprint(contents.join('|'))
}

function layout(stage,nodes) {
  const box=stage.getBoundingClientRect()
  return nodes.map(el=>{
    const {left,top,width,height}=el.getBoundingClientRect()
    return [left-box.left,top-box.top,width,height].map(round)
  })
}

function validBox(box,width,height) {
  return Array.isArray(box) && box.length===4 && box.every(Number.isFinite) &&
    box[0]>=-2 && box[1]>=-2 && box[2]>0 && box[3]>0 &&
    box[0]+box[2]<=width+2 && box[1]+box[3]<=height+2
}

async function freeze(stage,view,marker,saved,live=false) {
  const width=saved?.width || stage.clientWidth, height=saved?.height || stage.clientHeight
  const nodes=[...stage.querySelectorAll('canvas, svg, .photo img, figcaption, #clipped')]
    .filter(n=>n.getBoundingClientRect().width && !n.closest('button'))
  const boxes=saved?.boxes || layout(stage,nodes)
  if (nodes.length!==boxes.length || !nodes.length || !boxes.every(b=>validBox(b,width,height)))
    throw Error('This view has changed. Open the original review or use the PNG.')
  // A live image copies the displayed raster, including a lower resolution
  // frame during playback. A replayable sketch needs its own depth buffer.
  const raster=live&&nodes.length===1&&nodes[0] instanceof HTMLCanvasElement&&
    stage.querySelector('#poster, #still')?.hidden&&nodes[0]
  const ratio=Math.min(3,1800/Math.max(width,height))
  const image=document.createElement('canvas'), ctx=image.getContext('2d')
  image.width=raster?.width||Math.round(width*ratio)
  image.height=raster?.height||Math.round(height*ratio)
  ctx.scale(image.width/width,image.height/height)
  ctx.fillStyle=getComputedStyle(stage).backgroundColor
  ctx.fillRect(0,0,width,height)
  const frame={width,height,boxes,layout:layoutStamp(nodes)}
  const extra=[], regions=[]
  let sample
  for (const [i,node] of nodes.entries()) {
    let [x,y,w,h]=boxes[i]
    if (node instanceof HTMLCanvasElement) {
      // Fractional CSS widths must not resample a full-canvas frame.
      if(raster)[x,y,w,h]=[0,0,width,height]
      // Named views use object-fit:contain. The Pixel hand views also
      // scale overscan around the centre to fill a wide or tall stage.
      const poster=stage.querySelector('#poster, #still')
      let photo
      if (poster && (saved?saved.still:!poster.hidden)) {
        await poster.decode()
        frame.still=poster.getAttribute('src')
        const transform=getComputedStyle(poster).transform
        const zoom=transform==='none'?1:new DOMMatrix(transform).a
        const k=Math.min(w/poster.naturalWidth,h/poster.naturalHeight)*zoom
        const pw=poster.naturalWidth*k, ph=poster.naturalHeight*k
        photo=[x+(w-pw)/2,y+(h-ph)/2,pw,ph]
        if (zoom===1) [x,y,w,h]=photo
        else frame.overscan=zoom
      }
      const shot=live?null:view.snapshot(Math.max(1,Math.round(w*ratio)),Math.max(1,Math.round(h*ratio)))
      if (photo) {
        ctx.save()
        ctx.beginPath()
        ctx.rect(x,y,w,h)
        ctx.clip()
        ctx.drawImage(poster,...photo)
        ctx.restore()
      } else ctx.drawImage(shot?.image||node,x,y,w,h)
      if(live){
        const pin=stage.querySelector('#pin:not([hidden])')
        if(pin){
          const [px,py,pw,ph]=layout(stage,[pin])[0]
          const style=getComputedStyle(pin)
          ctx.beginPath()
          ctx.arc(px+pw/2,py+ph/2,pw/2,0,Math.PI*2)
          ctx.fillStyle=style.borderColor
          ctx.fill()
          ctx.strokeStyle=getComputedStyle(stage).getPropertyValue('--ink')
          ctx.stroke()
          ctx.beginPath()
          ctx.arc(px+pw/2,py+ph/2,pw/2-parseFloat(style.borderWidth),0,Math.PI*2)
          ctx.fillStyle=style.backgroundColor
          ctx.fill()
        }
        continue
      }
      frame.eye=shot.angle
      frame.model=shot.stamp
      sample=(u,v)=>{
        if (photo && (u<photo[0] || v<photo[1] || u>photo[0]+photo[2] || v>photo[1]+photo[3])) return
        return shot.sample((u-x)/w,(v-y)/h)
      }
      const pin=marker && shot.project(marker.point)
      if (pin && pin.every(p=>p>=0 && p<=1)) {
        const [u,v]=pin
        ctx.beginPath()
        ctx.arc(x+w*u,y+h*v,7,0,Math.PI*2)
        ctx.fillStyle='#aa421c'
        ctx.fill()
        ctx.lineWidth=2
        ctx.strokeStyle='white'
        ctx.stroke()
        const part=shot.sample(u,v)?.part || 'surface'
        frame.mark=marker.point
        extra.push('Marked '+part+' ≈ ('+marker.point.join(', ')+') mm')
      }
    } else if (node instanceof SVGSVGElement) {
      const img=await diagram(node,Math.round(w*ratio),Math.round(h*ratio))
      ctx.drawImage(img,x,y,w,h)
      const label=node.closest('figure')?.querySelector('figcaption')?.textContent ||
        (node.closest('.photo')?'Simulated photo':null)
      if (label) regions.push({x,y,w,h,label})
    } else if (node instanceof HTMLImageElement) {
      await node.decode()
      ctx.drawImage(node,x,y,w,h)
    } else {
      ctx.font='600 '+Math.min(14,h*.6)+'px system-ui, sans-serif'
      ctx.fillStyle='#244e4c'
      ctx.textAlign='center'
      ctx.textBaseline='middle'
      ctx.fillText(node.textContent,x+w/2,y+h/2,w)
      // Section names are already on the picture. Include the relevant
      // section with each mark, instead of listing every pane twice.
      if (node.id==='clipped') extra.push(node.textContent)
    }
  }
  const region=regions.length?(u,v)=>regions.find(({x,y,w,h})=>u>=x && u<x+w && v>=y && v<y+h)?.label:null
  return {image,frame,sample,extra,region}
}

// The original reviews already hand us their live view and share callbacks.
// An optional player can share that stage without editing their controllers.
let useTools
export function registerUseTools(install){ useTools=install }

export async function reviewSketch(review) {
  const {view,marker,ready}=review
  let {fragment,caption}=review
  if(useTools){
    try{ ({fragment,caption}=await useTools(review)) }
    catch(error){ console.error(error) } // Keep manual annotation available.
  }
  const share=document.getElementById('share')
  const stage=document.querySelector('.scene, .viewer')
  const status=document.getElementById('message')
  const button=document.createElement('button'), resume=document.createElement('button')
  button.id='sketch'
  button.innerHTML=icon('pen')+' Draw'
  button.title='Draw on this view'
  resume.id='resume'
  resume.textContent='Resume sketch'
  status.before(resume)
  if (share) share.before(button)
  else document.getElementById('reset').after(button)
  button.after(imageButton(async()=> (await freeze(stage,view,null,null,true)).image))
  sketchLauncher({button,resume,status,async capture(saved) {
    view.cancelMark?.()
    await ready?.()
    // Let pending pointer/route changes finish drawing and locating a marker.
    await new Promise(resolve=>requestAnimationFrame(resolve))
    const title=document.title
    const pose=caption()
    const result=await freeze(stage,view,marker?.(),saved)
    const url=sourceURL(fragment())
    const file=location.pathname.split('/').filter(Boolean).pop().replace(/\.html$/,'')+'.html'
    const reference=file+'#'+url.split('#')[1].replace(/&(?:eye|pan|mark)=[^&]*/g,'')
    return {...result,title,context:[pose,...result.extra],reference,url}
  }})
}
