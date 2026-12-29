// Bind the offline study to the actual interactive review. Discover routes
// from the browser, not from the adapter or a second list of actions.
import {createHash} from 'node:crypto'
import {launchBrowser,openReview} from '../../cad_inspection/read-sketch.mjs'

// The browser runs this same function. Include the full surface (even
// hidden faces), part order and shifts. Quantise well below the narrowest
// contact screen so V8 builds need not agree to the last bit of a sine.
export function packet(parts){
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
  const queue=new Set(['']),found=[],guides=new Set()
  // A local fragment naming a section of the document (print files,
  // assembly notes, etc.) is not an interaction.
  function discover(){
    for(const a of visible('nav a[href^="#"], .product a[href^="#"]')){
      if(!a.matches('#useTools #playUse')&&a.hash&&!document.getElementById(a.hash.slice(1)))queue.add(a.hash)
    }
    for(const link of visible('#useTools a#playUse')){
      if(!link.hash.includes('&play=use'))throw Error('Missing product guide at '+location.hash)
      guides.add(link.hash)
    }
    for(const control of visible('button,select,input:not([type=range])')){
      if(control.matches('#useTools #reviewVideo')&&visible('#playUse').length)continue
      if(!['minus','plus','reset','mark','share','hands','arms','side','plain','run',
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
  }
  // Read the actual shared pose after every seek. Do not call the timeline
  // or infer the pose from the instruction, duration or label on the screen.
  const tours=[]
  for(const guide of guides){
    location.hash=guide
    await new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
    await next()
    const [seek]=visible('#useTime')
    if(!seek||!visible('#inspectUse').length)throw Error('No guide for '+guide)
    for(const control of visible('button,select,input')){
      if(!['minus','plus','reset','mark','share','sketch','useVideo','useTime','usePrev',
           'useToggle','useNext','useRate','inspectUse','useSingle'].includes(control.id)&&
          !control.matches('#useChapters button'))throw Error('Unexamined guide control '+control.outerHTML.slice(0,120))
    }
    const shots=[]
    let previous
    const count=Math.round(+seek.max/+seek.step)
    if(+seek.min!==0||!Number.isInteger(count)||count<=0)throw Error('Missing guide range '+guide)
    for(let i=0;i<=count;i++){
      seek.value=i*+seek.step
      seek.dispatchEvent(new Event('input',{bubbles:true}))
      const [page,...params]=location.hash.split('&')
      const q=new URLSearchParams(params.join('&'))
      if(q.get('play')!=='use'||!q.has('at')||!q.has('time')||+q.get('time')!==seek.valueAsNumber)
        throw Error('Missing guide pose at '+location.hash+' / '+seek.value)
      const at=Number(q.get('at'))
      for(const field of ['at','time','play'])q.delete(field)
      const route=page+(q.size?'&'+q:'')
      if(route===previous?.route&&at===previous.at)continue
      await next()
      const shot={route,at,frame:await capture()}
      shots.push(shot)
      previous=shot
    }
    tours.push({guide,shots})
    const last=shots.at(-1)
    document.getElementById('inspectUse').click()
    await new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
    await next()
    if(visible('#useTime').length||await capture()!==last.frame)
      throw Error('Inspect step differs at '+guide)
  }
  return {found,tours}
}

// A guide is another public path to an existing action. Every guided
// surface must agree with the manual control, in order, through release.
export function bindGuides(routes,tours){
  if(!tours.length)return routes
  const byRoute=new Map(routes.map(row=>[row.route,row]))
  const seen=new Set()
  for(const {guide,shots} of tours){
    let active,next
    if(!shots.length)throw Error('Empty guide '+guide)
    for(const {route,at,frame} of shots){
      const row=byRoute.get(route)
      if(!row||!Number.isInteger(at))throw Error('Unknown guide pose '+route+' '+at)
      if(row!==active){
        if(seen.has(row)||active&&next!==active.end+1)throw Error('Incomplete or repeated guide action '+route)
        seen.add(row)
        active=row
        next=row.start
      }
      if(at!==next++||frame!==row.frames[at-row.start])
        throw Error('Guide differs from displayed geometry at '+route+' '+at)
      if(at===row.end)row.guide=guide
    }
    if(next!==active.end+1)throw Error('Incomplete guide action '+active.route)
  }
  if(seen.size!==routes.length)throw Error('Missing guided actions')
  return routes
}

export async function browserFrames(page){
  const browser=await launchBrowser()
  try{
    const tab=await browser.newPage({viewport:{width:620,height:850},serviceWorkers:'block',reducedMotion:'reduce'})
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
    const {found,tours}=await tab.evaluate(explore)
    const routes=bindGuides(found,tours)
    if(errors.length)throw Error(errors.join('\n'))
    return {routes,assets:[...assets].sort()}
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
      if(at===end)checked[label]={route,start,end,guide:state.guide,digest:digest(state.frames.join(''))}
    }
  }
  function finish(){
    if(unseen.size)throw Error('Unchecked public action '+[...unseen.keys()].join(', '))
    if(Object.keys(checked).length!==routes.length)throw Error('Incomplete public playback')
    return checked
  }
  return {action,finish}
}
