import {unit,cross,dot,subtract} from './solids.mjs'

// A small orthographic viewer for the editable concepts. No WebGL, CDN or
// network fetch is needed after the modules load. Depth is in millimetres.
const prepared = new WeakMap()

// The offline review opens the real controls and reads the geometry that
// reached the canvas. A requested pose may never have made it to a paint.
const paints = new WeakMap()
export function lastPaint(canvas) { return paints.get(canvas) }

// A slider can replace a posed mesh on every input. Keep the three
// coordinates and the three vertex indices together without flattening
// a second large JS array or allocating vectors for every triangle.
const topology = new WeakMap()
function pack(rows,Type) {
  const values = new Type(rows.length*3)
  for (let i=0,k=0; i<rows.length; ++i) {
    const row=rows[i]
    values[k++]=row[0]
    values[k++]=row[1]
    values[k++]=row[2]
  }
  return values
}

function prepare(mesh) {
  if (prepared.has(mesh)) return prepared.get(mesh)
  const xyz=pack(mesh.points,Float32Array)
  if (!topology.has(mesh.faces)) topology.set(mesh.faces,pack(mesh.faces,Uint32Array))
  const indices=topology.get(mesh.faces)
  const normals=new Float32Array(indices.length)
  for (let i=0; i<indices.length; i+=3) {
    const a=mesh.points[indices[i]], b=mesh.points[indices[i+1]], c=mesh.points[indices[i+2]]
    const x=b[0]-a[0], y=b[1]-a[1], z=b[2]-a[2]
    const u=c[0]-a[0], v=c[1]-a[1], w=c[2]-a[2]
    const nx=y*w-z*v, ny=z*u-x*w, nz=x*v-y*u
    const length=Math.hypot(nx,ny,nz)||1
    normals[i]=nx/length
    normals[i+1]=ny/length
    normals[i+2]=nz/length
  }
  const result = {xyz,indices,normals,screen:new Float32Array(xyz.length)}
  prepared.set(mesh,result)
  return result
}

function projection(eye) {
  const view = unit(eye), right = unit(cross([0,0,1],view))
  return {view,right,up:cross(view,right)}
}

function frame(parts,width,height,eye) {
  const {right,up} = projection(eye)
  let u0=Infinity, u1=-Infinity, v0=Infinity, v1=-Infinity
  for (const {mesh,shift=[0,0,0]} of parts) {
    const du = dot(shift,right), dv = dot(shift,up)
    for (const p of mesh.points) {
      const u = dot(p,right)+du, v = dot(p,up)+dv
      u0 = Math.min(u0,u)
      u1 = Math.max(u1,u)
      v0 = Math.min(v0,v)
      v1 = Math.max(v1,v)
    }
  }
  return {target:right.map((r,j) => (r*(u0+u1)+up[j]*(v0+v1))/2),
    span:Math.max(u1-u0,(v1-v0)*width/height)*1.13}
}

function raster(parts,width,height,eye,{target,span},hit) {
  const {view,right,up} = projection(eye)
  const {min,max,ceil,floor} = Math, k = width/span
  const pixels = new Uint8ClampedArray(width*height*4)
  const depth = new Float32Array(width*height).fill(-Infinity)
  if (hit) Object.assign(hit,{width,height,view,right,up,k,target,depth,
    owner:new Uint16Array(width*height)})
  let part=0
  const light = unit(view.map((v,i) => .48*v+.82*up[i]-.42*right[i]))
  const half = unit(light.map((v,i) => v+view[i]))
  for (const {mesh,color,shift=[0,0,0]} of parts) {
    part++
    const {xyz,indices,normals,screen:p} = prepare(mesh)
    const col = [1,3,5].map(i => parseInt(color.slice(i,i+2),16))
    const q = subtract(target,shift)
    const left = width/2-.5-k*dot(q,right), top = height/2-.5+k*dot(q,up)
    const far = dot(q,view)
    for (let i=0; i<xyz.length; i+=3) {
      const x=xyz[i], y=xyz[i+1], z=xyz[i+2]
      p[i] = left+k*(right[0]*x+right[1]*y)
      p[i+1] = top-k*(up[0]*x+up[1]*y+up[2]*z)
      p[i+2] = view[0]*x+view[1]*y+view[2]*z-far
    }
    for (let f=0; f<indices.length; f+=3) {
      const a=3*indices[f], b=3*indices[f+1], c=3*indices[f+2]
      const x=p[a], y=p[a+1], z=p[a+2], bx=p[b]-x, by=p[b+1]-y
      const cx=p[c]-x, cy=p[c+1]-y, area=cx*by-bx*cy
      if (area<1e-8) continue
      const x0=max(0,ceil(min(x,p[b],p[c]))), x1=min(width-1,floor(max(x,p[b],p[c])))
      const y0=max(0,ceil(min(y,p[b+1],p[c+1]))), y1=min(height-1,floor(max(y,p[b+1],p[c+1])))
      if (x1<x0 || y1<y0) continue
      const nx=normals[f], ny=normals[f+1], nz=normals[f+2]
      const nl=max(0,nx*light[0]+ny*light[1]+nz*light[2])
      const nh=max(0,nx*half[0]+ny*half[1]+nz*half[2])
      const diffuse=Math.sqrt(.52+.56*nl+.065*nz), spec=20*nh**22
      const red=col[0]*diffuse+spec, green=col[1]*diffuse+spec, blue=col[2]*diffuse+spec
      const dz=(p[b+2]-z)/area, dw=(p[c+2]-z)/area
      // Large flat surfaces often contain long, very thin triangles.
      // Clip each wide row to the three inside half-planes before doing
      // any per-pixel work. Keep one extra pixel at the rounded ends.
      for (let j=y0; j<=y1; ++j) {
        let u=(j-y)*cx-(x0-x)*cy, v=(x0-x)*by-(j-y)*bx
        let first=x0,last=x1
        if (x1-x0>18) {
          const lo=(u+1e-5)/cy, hi=-(v+1e-5)/by, edge=(area+1e-5-u-v)/(by-cy)
          if (cy>0) last=min(last,x0+ceil(lo))
          if (cy<0) first=max(first,x0+floor(lo))
          if (by<0) last=min(last,x0+ceil(hi))
          if (by>0) first=max(first,x0+floor(hi))
          if (by>cy) last=min(last,x0+ceil(edge))
          if (by<cy) first=max(first,x0+floor(edge))
          u-=(first-x0)*cy
          v+=(first-x0)*by
        }
        for (let i=first; i<=last; ++i,u-=cy,v+=by) {
          if (u < -1e-5 || v < -1e-5 || u+v > area+1e-5) continue
          const d=z+u*dz+v*dw, id=j*width+i
          if (d<=depth[id]) continue
          depth[id]=d
          if (hit) hit.owner[id]=part
          const o=4*id
          pixels[o]=red
          pixels[o+1]=green
          pixels[o+2]=blue
          pixels[o+3]=255
        }
      }
    }
  }
  return pixels
}

// Interactive inspection, sketches and video share the same projection,
// framing and depth test. The worker has no DOM or display pixel ratio.
function angleOf({eye:[x,y,z],zoom=1}) {
  return [Math.atan2(x,-y),Math.atan2(z,Math.hypot(x,y)),zoom]
}

export function scenePixels(scene,width,height,[a,t,z,x=0,y=0]=angleOf(scene),buffer) {
  const {parts,focus}=scene
  const eye=[Math.sin(a)*Math.cos(t),-Math.cos(a)*Math.cos(t),Math.sin(t)]
  const camera=focus ?
    {target:focus.target,span:focus.span*Math.max(1,width/height/(focus.aspect||1.53))} :
    frame(parts,width,height,eye)
  camera.span/=z
  if(x||y){
    const {right,up}=projection(eye)
    const unit=camera.span*Math.min(1,height/width)
    camera.target=camera.target.map((p,i)=>p+unit*(y*up[i]-x*right[i]))
  }
  return new ImageData(raster(parts,width,height,eye,camera,buffer),width,height)
}

// Named viewpoints may use a still from the same model. Dragging, zooming
// or moving a part immediately switches to the live geometry.
function viewer(canvas,poster,{onDraw,onTap,onMove,canPan=false}={}) {
  let parts=[], zoom=1, azimuth=0, tilt=0, current, request
  let dx=0,dy=0
  const angle=()=>dx||dy?[azimuth,tilt,zoom,dx,dy]:[azimuth,tilt,zoom]
  function setAngle(values){ [azimuth,tilt,zoom,dx=0,dy=0]=values }
  const fingers=new Map()
  let tap, moving=false, pinching=false
  let awaitingStill=false
  const hit = onDraw ? {} : null
  const context = canvas.getContext('2d')
  function render(moving=false) {
    request=undefined
    if (!parts.length || canvas.hidden) return
    const scale = moving ? .72 : Math.min(1.7,window.devicePixelRatio || 1)
    const width = Math.min(1550,Math.round((canvas.clientWidth||660)*scale))
    const height = Math.round(width*(canvas.clientHeight||410)/(canvas.clientWidth||660))
    if (canvas.width!==width) canvas.width=width
    if (canvas.height!==height) canvas.height=height
    context.putImageData(scenePixels(current,width,height,angle(),hit),0,0)
    paints.set(canvas,{parts,angle:angle()})
    poster.hidden=true
    onDraw?.()
    canvas.dispatchEvent(new Event('orbitpaint'))
  }
  function draw() {
    awaitingStill=false
    cancelAnimationFrame(request)
    request=requestAnimationFrame(() => render(moving))
  }
  function reset() {
    setAngle(angleOf(current))
    cancelAnimationFrame(request)
    if (current.still) {
      // From a cold cache the new photo may arrive after the next turn.
      // Show the actual geometry immediately and never undo a camera move.
      poster.src=current.still
      poster.alt=current.alt
      awaitingStill=!poster.complete || !poster.naturalWidth
      if (awaitingStill) render()
      else poster.hidden=false
    } else draw()
  }
  function restoreCamera(camera){
    setAngle(camera)
    draw()
  }
  function show(view, {keepAngle=false, camera=null, playing=false, immediate=playing}={}) {
    current=view
    parts=view.parts
    if (immediate) {
      // Draw on the calling animation tick. A second queued tick would
      // let the caption and picking buffer get ahead of the visible pose.
      // Only the guide opts into a smaller buffer during continuous play.
      cancelAnimationFrame(request)
      awaitingStill=false
      if (!keepAngle) setAngle(camera||angleOf(current))
      render(playing)
    } else if (camera) restoreCamera(camera)
    else if (keepAngle) draw()
    else reset()
  }
  function turn(dx,dy) {
    azimuth+=dx
    tilt=Math.max(-1.55,Math.min(1.55,tilt+dy))
    draw()
  }
  // Store translation in fractions of the short side of the view. Zoom
  // about the pointer or pinch centre while the two fingers also pan.
  function magnify(ratio,shiftX=0,shiftY=0,x,y) {
    const next=Math.max(.6,Math.min(3,zoom*ratio))
    if(canPan){
      const box=canvas.getBoundingClientRect(),side=Math.min(box.width,box.height)
      if(side){
        const k=next/zoom
        dx=(dx+shiftX/side)*k+(x===undefined?0:(x-box.left-box.width/2)/side*(1-k))
        dy=(dy+shiftY/side)*k+(y===undefined?0:(y-box.top-box.height/2)/side*(1-k))
      }
    }
    zoom=next
    draw()
  }
  canvas.addEventListener('contextmenu',e=>{if(canPan)e.preventDefault()})
  canvas.addEventListener('wheel',e=>{
    if(!canPan)return
    e.preventDefault()
    onMove?.()
    magnify(Math.exp(-e.deltaY*.0016),0,0,e.clientX,e.clientY)
  },{passive:false})
  // Pointer events own the gesture. A native fling after a quick orbit
  // otherwise consumes the next tap on Draw or another review control.
  canvas.addEventListener('touchstart',e=>e.preventDefault(),{passive:false})
  canvas.addEventListener('pointerdown',e => {
    canvas.setPointerCapture(e.pointerId)
    fingers.set(e.pointerId,[e.clientX,e.clientY])
    pinching=fingers.size>1
    tap=fingers.size===1 && e.button===0 && !e.shiftKey?fingers.get(e.pointerId):null
  })
  canvas.addEventListener('pointermove',e => {
    const before=fingers.get(e.pointerId)
    if (!before) return
    // Test the whole gesture. Returning to the starting spot after a drag
    // cannot select a point, even when the user has chosen Mark.
    if (tap && Math.hypot(e.clientX-tap[0],e.clientY-tap[1])<=5) return
    tap=null
    fingers.set(e.pointerId,[e.clientX,e.clientY])
    if (pinching && fingers.size!==2) return
    moving=true
    onMove?.()
    if (fingers.size===2) {
      const [, [x,y]]=[...fingers].find(([id])=>id!==e.pointerId)
      magnify(Math.hypot(x-e.clientX,y-e.clientY)/Math.max(1,Math.hypot(x-before[0],y-before[1])),
        (e.clientX-before[0])/2,(e.clientY-before[1])/2,(x+e.clientX)/2,(y+e.clientY)/2)
    } else if(canPan&&(e.shiftKey||e.buttons&6))magnify(1,e.clientX-before[0],e.clientY-before[1])
    else turn((before[0]-e.clientX)*.009,(e.clientY-before[1])*.009)
  })
  function release(e) {
    if (!fingers.delete(e.pointerId)) return
    if (tap && e.type==='pointerup' && Math.hypot(e.clientX-tap[0],e.clientY-tap[1])<=5)
      onTap?.(e.clientX,e.clientY)
    tap=null
    // A touch alone must leave a named still in place.
    if (!fingers.size && moving) {
      moving=false
      draw()
    }
  }
  for (const type of ['pointerup','pointercancel','lostpointercapture'])
    canvas.addEventListener(type,release)
  canvas.addEventListener('keydown',e => {
    const v = {ArrowLeft:[-.19,0],ArrowRight:[.19,0],ArrowUp:[0,.19],ArrowDown:[0,-.19]}[e.key]
    if (v) {
      e.preventDefault()
      turn(...v)
    }
    if (e.key==='Home') reset()
  })
  window.addEventListener('resize',() => { if (poster.hidden) draw() })
  poster.addEventListener('load',()=>{
    if (awaitingStill && !canvas.hidden && poster.complete && poster.naturalWidth) {
      awaitingStill=false
      poster.hidden=false
    }
  })
  poster.addEventListener('error',draw)
  // Keep the inspection angle across a mechanism stroke. A shared
  // link can now bring a reader back to this exact side of the object.
  function camera() {
    return poster.hidden ? angle() : null
  }
  // Only reviews with a marker request the depth buffer. Pixel centres
  // follow the same orthographic transform as raster(), in assembly mm.
  function pick(clientX,clientY) {
    if (!hit) return
    awaitingStill=false
    // A tap can follow a turn or slider move before the next paint.
    // Read the depth and part IDs for the pose the link will share.
    if (!poster.hidden||request!==undefined) {
      cancelAnimationFrame(request)
      render()
    }
    const box=canvas.getBoundingClientRect()
    return sample(hit,parts,(clientX-box.left)/box.width,(clientY-box.top)/box.height)
  }
  function sample(buffer,visible,u,v) {
    const {width:w,height:h,target,view,right,up,k,depth,owner}=buffer
    if (!w) return
    const x=Math.floor(u*w), y=Math.floor(v*h)
    const i=y*w+x
    if (x<0 || y<0 || x>=w || y>=h || !owner[i]) return
    const point=target.map((a,j)=>+(a+view[j]*depth[i]+
      (right[j]*(x+.5-w/2)+up[j]*(h/2-y-.5))/k).toFixed(1))
    return {part:visible[owner[i]-1].name,point}
  }
  function project(p) {
    if (!hit?.width) return
    return screenPoint(hit,p)
  }
  function screenPoint(buffer,p) {
    const {width:w,height:h,target,right,up,view,k,depth}=buffer
    const q=subtract(p,target)
    const x=w/2+dot(q,right)*k,y=h/2-dot(q,up)*k
    // Do not pin a different face after the marked surface turns away.
    if(depth[Math.floor(y)*w+Math.floor(x)]>dot(q,view)+1.5/k+.15)return
    return [x/w,y/h]
  }
  // Freeze geometry and the matching depth buffer at the *author's* aspect
  // ratio. Rotating the phone or resizing the live view cannot move a mark.
  function snapshot(width,height) {
    const visible=parts, buffer={}
    const angle=camera()||[azimuth,tilt,zoom].map(x=>+x.toFixed(5))
    const image=document.createElement('canvas')
    image.width=width
    image.height=height
    image.getContext('2d').putImageData(scenePixels(current,width,height,angle,buffer),0,0)
    // Detect a review which now draws a different revision at the same URL.
    // Round at the display precision to tolerate platform math differences.
    let stamp=0
    for (const char of JSON.stringify(current.focus || null)) stamp=Math.imul(31,stamp)+char.charCodeAt(0)|0
    for (const {mesh,shift=[0,0,0],name,color} of visible) {
      for (const char of name+color) stamp=Math.imul(31,stamp)+char.charCodeAt(0)|0
      stamp=Math.imul(31,stamp)+mesh.faces.length|0
      for (const p of mesh.points) for (let j=0;j<3;j++)
        stamp=Math.imul(31,stamp)+Math.round((p[j]+shift[j])*100)|0
    }
    return {image, angle, stamp, sample:(u,v)=>sample(buffer,visible,u,v),
      project:p=>screenPoint(buffer,p)}
  }
  return {show,reset,magnify,turn,camera,restoreCamera,pick,project,snapshot}
}

// A named, indexed GLB mesh per visible part. Right-handed Z-up mm to Y-up m.
function glb(parts) {
  const doc = {asset:{version:'2.0'},scene:0,scenes:[{nodes:[]}],
    nodes:[],meshes:[],materials:[],buffers:[{byteLength:0}],bufferViews:[],accessors:[]}
  const chunks = []
  function add(data,meta,target) {
    const view = {buffer:0,byteOffset:doc.buffers[0].byteLength,byteLength:data.byteLength,target}
    const bufferView = doc.bufferViews.push(view)-1
    doc.buffers[0].byteLength += data.byteLength
    chunks.push(new Uint8Array(data.buffer))
    return doc.accessors.push({bufferView,...meta})-1
  }
  for (const {mesh,name,color,shift=[0,0,0]} of parts) {
    const length = mesh.points.length
    const points = new Float32Array(length*3)
    const min = [Infinity,Infinity,Infinity], max = [-Infinity,-Infinity,-Infinity]
    mesh.points.forEach(([x,y,z],i) => {
      const v = [(x+shift[0])*.001,(z+shift[2])*.001,-(y+shift[1])*.001]
      points.set(v,3*i)
      for (let j=0; j<3; ++j) {
        min[j] = Math.min(min[j],points[3*i+j])
        max[j] = Math.max(max[j],points[3*i+j])
      }
    })
    const position = add(points,{type:'VEC3',componentType:5126,count:length,min,max},34962)
    const indices = add(new Uint32Array(mesh.faces.flat()),
      {type:'SCALAR',componentType:5125,count:mesh.faces.length*3},34963)
    const rgb = [1,3,5].map(i => {
      const x = parseInt(color.slice(i,i+2),16)/255
      return x<.04045 ? x/12.92 : ((x+.055)/1.055)**2.4
    })
    const material = doc.materials.push({pbrMetallicRoughness:{
      baseColorFactor:[...rgb,1],metallicFactor:0,roughnessFactor:.72}})-1
    const shape = doc.meshes.push({name,primitives:[{attributes:{POSITION:position},indices,material}]})-1
    doc.scenes[0].nodes.push(doc.nodes.push({mesh:shape,name})-1)
  }
  const header = new TextEncoder().encode(JSON.stringify(doc))
  const padded = Math.ceil(header.length/4)*4
  const out = new Uint8Array(28+padded+doc.buffers[0].byteLength)
  const view = new DataView(out.buffer)
  function word(i,x) { view.setUint32(i,x,true) }
  word(0,0x46546c67)
  word(4,2)
  word(8,out.length)
  word(12,padded)
  word(16,0x4e4f534a)
  out.fill(32,20,20+padded)
  out.set(header,20)
  word(20+padded,doc.buffers[0].byteLength)
  word(24+padded,0x004e4942)
  let pos = 28+padded
  for (const block of chunks) {
    out.set(block,pos)
    pos += block.length
  }
  return out
}

function saveView(parts,filename) {
  const file = new Blob([glb(parts)],{type:'model/gltf-binary'})
  const url = URL.createObjectURL(file)
  const link = document.createElement('a')
  link.download = filename+'.glb'
  link.href = url
  link.click()
  setTimeout(() => URL.revokeObjectURL(url),30000)
}

export {viewer,glb,saveView,raster}
