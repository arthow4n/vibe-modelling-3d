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
  const queue=new Set(['']),found=[],runs=[],played=new Set(),guides=new Set()
  // The image dialog must show the painted hand and object without
  // advancing the action, moving the camera or changing the share link.
  async function checkImage(control){
    if(!control.matches('button#frameImage[aria-haspopup="dialog"]'))return false
    const url=location.href,frame=await capture(),eye=JSON.stringify(current().angle)
    const pixels=c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data
    const source=pixels(canvas)
    control.click()
    await next()
    const [preview]=visible('#frameDialog canvas')
    if(!preview||preview.width!==canvas.width||preview.height!==canvas.height||
       !visible('#downloadImage').length||!visible('#copyImage').length)
      throw Error('Missing frame preview or image controls at '+url)
    const image=pixels(preview)
    for(let i=0;i<source.length;i+=4){
      if(source[i+3]===255&&(source[i]!==image[i]||source[i+1]!==image[i+1]||
          source[i+2]!==image[i+2]||image[i+3]!==255))throw Error('Image changed a surface at '+url)
    }
    document.getElementById('closeImage').click()
    await next()
    if(location.href!==url||JSON.stringify(current().angle)!==eye||await capture()!==frame)
      throw Error('Image changed the scene at '+url)
    return true
  }
  // A local fragment naming a section of the document (print files,
  // assembly notes, etc.) is not an interaction.
  async function discover(){
    for(const a of visible('nav a[href^="#"], .product a[href^="#"]')){
      if(a.id==='playUse')continue
      if(a.hash&&!document.getElementById(a.hash.slice(1)))queue.add(a.hash)
    }
    const [tour]=visible('#playUse')
    if(tour){
      if(!tour.hash?.includes('&play=use'))throw Error('Unknown walkthrough '+tour.href)
      guides.add(tour.hash)
    }
    for(const control of visible('button,select,input:not([type=range])')){
      if(await checkImage(control))continue
      if(tour&&control.id==='reviewVideo'&&control.getAttribute('aria-haspopup')==='dialog')continue
      if(!['minus','plus','reset','mark','share','hands','arms','side','plain','run','sequence',
           'sketch','rear'].includes(control.id)&&!control.hasAttribute('data-at'))
        throw Error('Unexamined control '+control.outerHTML.slice(0,120))
    }
  }
  // Pair the slider with each actual paint. In a slow frame the next
  // slider update can be in the very same animation callback group.
  async function observe(button,slider,route){
    const frames=[]
    let updated=performance.now()
    function watch(){
      const active=visible('nav a[aria-current="step"]')[0]?.hash??route
      if(!active)throw Error('Missing current step during playback')
      frames.push({route:active,at:slider.valueAsNumber,scene:capture()})
      updated=performance.now()
    }
    canvas.addEventListener('orbitpaint',watch)
    button.click()
    const running=route?()=>frames.at(-1)?.at!==+slider.max:
      ()=>button.getAttribute('aria-pressed')==='true'
    while(running()){
      if(performance.now()-updated>5000)throw Error('Playback stalled on '+location.hash)
      if(route&&frames.length>1+Number(slider.max)-Number(slider.min))throw Error('Unexpected replay length at '+route)
      await next()
    }
    await next() // The last pose can paint just after the player stops.
    canvas.removeEventListener('orbitpaint',watch)
    for(const row of frames)row.scene=await row.scene
    return frames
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
    await discover()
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
    found.push({route,start,end,frames})
    const [run]=visible('#run')
    if(run){
      // A shortcut can leave the slider anywhere. Replay from its end.
      slider.value=end
      slider.dispatchEvent(new Event('input',{bubbles:true}))
      await next()
      const clip=await observe(run,slider,route)
      if(clip.length!==frames.length||clip.some((row,i)=>
        row.route!==route||row.at!==start+i||row.scene!==frames[i]))
        throw Error('Single-action replay differs at '+route)
    }
    const [all]=visible('#sequence')
    if(all&&!played.has(route)){
      const group=await observe(all,slider)
      for(const row of group)played.add(row.route)
      if(!group.some(row=>row.route===route))throw Error('Missing playback for '+route)
      runs.push(group)
    }
  }
  // Play the guide at its real speed. The player can advance by several
  // hundredths at a time, but every paint must match the corresponding seek.
  async function followGuide(guide,seek,expected){
    const [toggle]=visible('#useToggle'),[rate]=visible('#useRate')
    const frames=[],time=()=>Math.round(seek.valueAsNumber*100)
    let latest,updated=performance.now()
    function record(frame){
      if(frames.at(-1)?.at!==time())updated=performance.now()
      frames.push({at:time(),frame})
    }
    function watch(){
      const frame=latest=capture()
      // The guide paints synchronously before updating its time control.
      queueMicrotask(()=>record(frame))
    }
    canvas.addEventListener('orbitpaint',watch)
    toggle.click()
    while(toggle.textContent==='Pause'){
      await next()
      // A hold advances the clock without drawing a new surface.
      if(latest&&frames.at(-1)?.at!==time())record(latest)
      if(performance.now()-updated>5000)throw Error('Guide stalled on '+guide)
    }
    await next()
    canvas.removeEventListener('orbitpaint',watch)
    if(frames[0]?.at!==0||frames.at(-1)?.at!==expected.length-1)
      throw Error('Incomplete guided playback at '+guide)
    // The player limits each tick to 0.16 s before applying playback speed.
    const limit=Math.ceil(16*Number(rate.value))+1
    let prior=0
    for(const {at,frame} of frames){
      if(at<prior||at-prior>limit||await frame!==expected[at])
        throw Error('Guided playback differs at '+guide+' '+at/100)
      prior=at
    }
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
      if(await checkImage(control))continue
      if(!['minus','plus','reset','mark','share','sketch','useVideo','useTime','usePrev',
           'useToggle','useNext','useRate','inspectUse','useSingle'].includes(control.id)&&
          !control.matches('#useChapters button'))throw Error('Unexamined guide control '+control.outerHTML.slice(0,120))
    }
    const shots=[],expected=[]
    let previous
    const count=Math.round(+seek.max/+seek.step)
    if(+seek.min!==0||+seek.step!==.01||!Number.isInteger(count)||count<=0)throw Error('Missing guide range '+guide)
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
      if(route===previous?.route&&at===previous.at){
        expected.push(previous.frame)
        continue
      }
      await next()
      const shot={route,at,frame:await capture()}
      expected.push(shot.frame)
      shots.push(shot)
      previous=shot
    }
    await followGuide(guide,seek,expected)
    tours.push({guide,shots})
    const last=shots.at(-1)
    document.getElementById('inspectUse').click()
    await new Promise(resolve=>window.addEventListener('hashchange',resolve,{once:true}))
    await next()
    if(visible('#useTime').length||await capture()!==last.frame)
      throw Error('Inspect step differs at '+guide)
  }
  return {found,runs,tours}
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

export function playback(routes,runs,tours=[]){
  const byRoute=new Map(routes.map(r=>[r.route,r]))
  function checked(run){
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
  }
  const direct=runs.map(checked),guided=tours.map(checked)
  if(!direct.length)return guided
  const order=list=>JSON.stringify(list.map(group=>JSON.stringify(group)).sort())
  if(guided.length&&order(guided)!==order(direct))
    throw Error('Walkthrough and direct playback take different routes')
  return direct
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
    const {found,runs,tours}=await tab.evaluate(explore)
    const routes=bindGuides(found,tours)
    if(errors.length)throw Error(errors.join('\n'))
    const guided=tours.map(({shots})=>shots.map(({route,at,frame})=>({route,at,scene:frame})))
    return {routes,sequences:playback(routes,runs,guided),assets:[...assets].sort()}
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
