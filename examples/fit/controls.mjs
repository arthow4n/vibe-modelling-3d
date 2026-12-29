// Bind the offline study to the actual interactive review. Discover routes
// from the browser, not from the adapter or a second list of actions.
import {createHash} from 'node:crypto'
import {launchBrowser,openReview} from '../../cad_inspection/read-sketch.mjs'

// The browser runs this same function. Include the full surface (even
// hidden faces), part order and shifts. Quantise well below the narrowest
// contact screen so V8 builds need not agree to the last bit of a sine.
function packet(parts){
  const header=new TextEncoder().encode(JSON.stringify(parts.map(({name,mesh})=>
    [name,mesh.points.length,mesh.faces.length])))
  const first=1+Math.ceil(header.length/4)
  const out=new Int32Array(first+parts.reduce((n,{mesh})=>n+3*(mesh.points.length+mesh.faces.length),0))
  out[0]=header.length
  new Uint8Array(out.buffer).set(header,4)
  let i=first
  for(const {mesh,shift=[0,0,0]} of parts){
    for(const p of mesh.points)for(let j=0;j<3;j++){
      const v=p[j]+shift[j]
      if(!(Math.abs(v)<2e5))throw Error('Invalid point in displayed scene')
      out[i++]=Math.round(v*1e4)
    }
    for(const f of mesh.faces)for(let j=0;j<3;j++)out[i++]=f[j]
  }
  return out
}
const digest=data=>createHash('sha256').update(data).digest('hex')
export const sceneId=parts=>digest(packet(parts))

// Operates inside Chromium against the ordinary controls. Never import
// the adapter, call an action builder or infer a scene from the caption.
async function explore(){
  const canvas=document.querySelector('canvas')
  const {lastPaint}=await import(new URL('../objects/orbit.mjs',location.href))
  const current=()=>lastPaint(canvas)
  const next=()=>new Promise(resolve=>requestAnimationFrame(resolve))
  const visible=selector=>[...document.querySelectorAll(selector)].filter(x=>x.checkVisibility())
  const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('')
  async function capture(parts=current()?.parts){
    if(!canvas.checkVisibility()||!current())throw Error('Missing painted scene')
    const data=window.reviewPacket(parts)
    return hex(await crypto.subtle.digest('SHA-256',data))
  }
  const queue=new Set(['']),found=[],runs=[],played=new Set()
  // A local fragment naming a section of the document (print files,
  // assembly notes, etc.) is not an interaction.
  function discover(){
    for(const a of visible('nav a[href^="#"], .product a[href^="#"]')){
      if(a.hash&&!document.getElementById(a.hash.slice(1)))queue.add(a.hash)
    }
    for(const control of visible('button,select,input:not([type=range])')){
      if(!['minus','plus','reset','mark','share','hands','arms','side','plain','run','sequence',
           'sketch','rear'].includes(control.id)&&!control.hasAttribute('data-at'))
        throw Error('Unexamined control '+control.outerHTML.slice(0,120))
    }
  }
  await next()
  for(const route of queue){
    if(route){
      const before=current()
      location.hash=route
      await new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
      await next()
      if(!current()||before===current())throw Error('No scene for '+route)
    }
    discover()
    const sliders=visible('input[type=range]')
    if(!sliders.length){
      if(current().parts.some(({mesh})=>window.hasHand(mesh)))
        throw Error('Hand outside a checked action at '+route)
      continue
    }
    if(sliders.length!==1)throw Error('Expected one motion slider at '+route)
    const slider=sliders[0]
    const start=Number(slider.min),end=Number(slider.max),initial=slider.valueAsNumber
    if(![start,end,initial].every(Number.isInteger)||end<=start||Number(slider.step||1)!==1)
      throw Error('Expected integer steps at '+route)
    const opened=await capture(),parts=current().parts
    const withoutHands=parts.filter(p=>!window.hasHand(p.mesh))
    if(withoutHands.length===parts.length)throw Error('No visible hands at '+route)
    for(const button of visible('#hands,#arms,#plain,#side,#rear')){
      const before=current()
      button.click()
      await next()
      const hide=button.id==='hands',overlay=button.id==='arms'
      const altered=current().parts
      const shown=overlay?altered.slice(0,parts.length):altered
      if(current()===before||overlay&&altered.length<=parts.length||
          await capture(shown)!==(hide?await capture(withoutHands):opened))
        throw Error(button.id+' changes the action at '+route)
      button.click()
      await next()
      if(await capture()!==opened)throw Error(button.id+' failed to restore '+route)
    }
    const frames=[]
    for(let at=start;at<=end;at++){
      const before=current()
      slider.value=at
      slider.dispatchEvent(new Event('input',{bubbles:true}))
      await next()
      if(current()===before||slider.valueAsNumber!==at)throw Error('No paint at '+route+' '+at)
      frames.push(await capture())
    }
    if(opened!==frames[initial-start])throw Error('Opening pose disagrees with slider at '+route)
    for(const button of visible('button[data-at]')){
      const at=Number(button.dataset.at)
      button.click()
      await next()
      if(slider.valueAsNumber!==at||await capture()!==frames[at-start])
        throw Error('Shortcut disagrees with slider at '+route+' '+at)
    }
    const [run]=visible('#run')
    if(run){
      const before=current()
      run.click()
      // A play request must advance and paint the same path. Stop on
      // the first new paint. The full slider sweep above covers every step.
      for(let i=0;i<30&&current()===before;i++)await next()
      if(current()===before)throw Error('Play never painted a step at '+route)
      const at=slider.valueAsNumber
      if(at<end)run.click()
      if(at===end||await capture()!==frames[at-start])throw Error('Playback differs at '+route+' '+at)
    }
    found.push({route,start,end,frames})
    const [all]=visible('#sequence')
    if(all&&!played.has(route)){
      // Read both controls synchronously with each actual paint. By the
      // next animation callback the slider may already be one tick ahead.
      const frames=[]
      function observe(){
        const active=visible('nav a[aria-current="step"]')[0]?.hash
        if(!active)throw Error('Missing current step during playback')
        played.add(active)
        frames.push({route:active,at:slider.valueAsNumber,scene:capture()})
      }
      canvas.addEventListener('orbitpaint',observe)
      all.click()
      const started=performance.now()
      while(all.getAttribute('aria-pressed')==='true'){
        if(performance.now()-started>180000)throw Error('Playback stalled on '+route)
        await next()
      }
      await next() // The last pose is painted after the player stops.
      canvas.removeEventListener('orbitpaint',observe)
      if(!frames.length||!played.has(route))throw Error('Missing playback for '+route)
      for(const row of frames)row.scene=await row.scene
      runs.push(frames)
    }
  }
  return {found,runs}
}

export function playback(routes,runs){
  const byRoute=new Map(routes.map(r=>[r.route,r]))
  return runs.map(run=>{
    const order=[]
    let prior,state
    for(const {route,at,scene} of run){
      if(route!==state?.route){
        if(prior&&(prior.at!==state.end||prior.scene!==scene))
          throw Error('Disconnected hand or object at '+route)
        state=byRoute.get(route)
        if(!state||at!==state.start||order.includes(route))throw Error('Unexpected start of '+route)
        order.push(route)
      }else if(at!==prior.at+1)throw Error('Skipped step at '+route+' '+at)
      if(state.frames[at-state.start]!==scene)throw Error('Playback differs at '+route+' '+at)
      prior={at,scene}
    }
    if(!prior||prior.at!==state.end)throw Error('Incomplete playback')
    return order
  })
}

export async function browserFrames(page){
  const browser=await launchBrowser()
  try{
    const tab=await browser.newPage({viewport:{width:620,height:850},serviceWorkers:'block'})
    const assets=new Set(),errors=[]
    tab.on('pageerror',err=>errors.push(err.message))
    tab.on('request',request=>{
      const {pathname}=new URL(request.url())
      if(pathname.endsWith('.json'))assets.add('docs'+pathname)
    })
    await tab.addInitScript({content:'window.reviewPacket = '+packet.toString()})
    await openReview(tab,{page:page.slice(5),hash:''})
    await tab.waitForSelector('canvas:visible')
    // Static views do not enter study(). Identify the shared WebXR skin
    // there too, including its mirrored winding and forearm extensions.
    await tab.evaluate(async()=>{
      const {triangles,vertices}=await import(new URL('../objects/webxr-hand.mjs',location.href))
      const key=f=>[...f].sort((a,b)=>a-b).join(',')
      const ids=new Set(triangles.slice(0,30).map(key))
      window.hasHand=mesh=>mesh.points.length>=vertices.length&&
        mesh.faces.slice(0,30).filter(f=>ids.has(key(f))).length>20
    })
    const {found:routes,runs}=await tab.evaluate(explore)
    if(errors.length)throw Error(errors.join('\n'))
    return {routes,sequences:playback(routes,runs),assets:[...assets].sort()}
  }finally{
    await browser.close()
  }
}

export function bindControls(routes){
  const unseen=new Map(routes.map(row=>[row.route,row]))
  if(!routes.length||unseen.size!==routes.length)throw Error('Missing or duplicate public actions')
  const checked={}
  function action({label,route,start,end}){
    const state=unseen.get(route)
    if(!state||start!==state.start||end!==state.end)throw Error(label+' disagrees with public range '+route)
    unseen.delete(route)
    let next=start
    return ({at,parts})=>{
      if(at!==next++||sceneId(parts)!==state.frames[at-start])
        throw Error(label+' differs from displayed geometry at '+at)
      if(at===end)checked[label]={route,start,end,digest:digest(state.frames.join(''))}
    }
  }
  function finish(){
    if(unseen.size)throw Error('Unchecked public action '+[...unseen.keys()].join(', '))
    if(Object.keys(checked).length!==routes.length)throw Error('Incomplete public playback')
    return checked
  }
  return {action,finish}
}
