import {linkView} from './view-link.mjs'
import {unpack} from './solids.mjs'
import {types} from './three-model.mjs'
import {studies} from './three-scenes.mjs'
import {slices,plan} from './three-cuts.mjs'
import {guide,pages,label,menu,controls,picking} from './three-guide.mjs'

const $=id=>document.getElementById(id)
function choice(id,list,choose){
  const element=$(id)
  element.replaceChildren(...list.map(([text,value])=>{
    const button=document.createElement('button')
    button.value=value
    button.textContent=text
    button.onclick=()=>choose(value)
    return button
  }))
  element.hidden=!list.length
}
function active(id,selected){
  for(const b of $(id).children)b.setAttribute('aria-pressed',String(b.value===String(selected)))
}
function range(x,max,step,initial){
  const n=Number(x)
  if(x==null||x===''||!Number.isFinite(n)||n<0||n>max)return initial
  return +(Math.round(n/step)*step).toFixed(2)
}
function diagram({lines,title,box,mark,marks}){
  const figure=document.createElement('figure')
  const tag=document.createElement('figcaption')
  tag.textContent=title
  const svg=(kind,attrs)=>{
    const node=document.createElementNS('http://www.w3.org/2000/svg',kind)
    for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v)
    return node
  }
  const image=svg('svg',{viewBox:box,role:'img','aria-label':title})
  const circle=([cx,cy,r])=>svg('circle',{cx,cy,r})
  for(const {d,color,circle:c,role} of lines){
    const path=c?circle(c):svg('path',{d})
    if(role)path.setAttribute('class',role)
    if(color)path.setAttribute('fill',color)
    image.append(path)
  }
  for(const point of marks||(mark?[mark]:[])){
    const ring=circle([...point,lines.some(l=>l.role)?2:marks?1.75:1.04])
    ring.setAttribute('class','contact')
    image.append(ring)
  }
  figure.append(tag,image)
  return figure
}

function start(mesh,baseline,data){
  const scene=studies(unpack(mesh),unpack(baseline),data)
  let s,option,caption
  function fragment(){
    const {v,page,at,angle,path,look,plain}=s
    const params=new URLSearchParams()
    params.set('v',v)
    if(path)params.set('path',path)
    if(at!==option.start)params.set('at',at)
    if(angle&&option.turn)params.set('angle',angle)
    if(look&&look!==Object.keys(option.views)[0])params.set('look',look)
    if(plain)params.set('plain',1)
    return [page,params]
  }
  const link=linkView({name:'Pixel 11 Pro XL',fragment,caption:()=>caption,reset:()=>{
    draw()
    link.replace()
  }})
  function draw(q,keep=false){
    const {page,v,at,path,angle,look,plain}=s
    const shot=scene(s)
    const info=guide(s,shot,data)
    const planView=page==='mount'&&look==='plan'
    const cut=page==='joint'||page==='cut'||planView
    caption=info.caption
    $('heading').textContent=info.title
    $('description').textContent=info.text
    $('note').textContent=info.note
    $('hint').textContent=info.hint
    $('value').textContent=info.read
    $('motion').value=at
    $('angle').value=angle
    $('azimuth').textContent=angle+'°'
    $('plain').hidden=cut
    $('plain').textContent=plain?'Part colours':'One colour'
    $('plain').setAttribute('aria-pressed',String(plain))
    $('cuts').hidden=!cut
    $('cuts').classList.toggle('map',planView)
    const drawings=planView?[plan(shot)]:cut?slices(v,shot,picking(page)):[]
    $('cuts').replaceChildren(...drawings.map(diagram))
    $('cuts').classList.toggle('pin',page==='joint')
    active('actions',at)
    active('cameras',look)
    $('earlier').disabled=at===0
    $('later').disabled=at===option.end
    if(picking(page)){
      const flip=page==='cut'?'pickup':'cut'
      $('flip').href='#'+flip+'&'+fragment()[1]
      $('flip').textContent=page==='cut'?'See this pose in 3D':'Cut through this pose'
    }else{
      const flip={case:'pickup',joint:'build',hold:'pickup',mount:'case',build:'joint',compare:'case'}[page]
      $('flip').href='#'+flip+'&v='+v
      $('flip').textContent=({case:'Try pickup',joint:'Assemble the parts',hold:'See the reach',mount:'Fold the grip',build:'Cut through the joint',compare:'Open '+label(v)})[page]
    }
    anchors()
    link.show(cut?null:shot,q,keep&&link.hasCamera())
  }

  function adjust(delta,keep=true){
    s={...s,...delta}
    draw(undefined,keep)
    link.replace()
  }

  function open(q,scroll=false){
    const page=Object.hasOwn(pages,q.page)?q.page:'case'
    const v=types.includes(q.v)?q.v:'glide'
    const items=menu(page,v,data)
    const path=items.find(([k])=>k===q.path)?.[0]??items[0]?.[0]
    option=controls(page,v,path,data)
    const end=option.end??Math.max(...option.buttons.map(b=>b[1]))
    const value=range(q.at,end,option.step||1,option.start)
    const at=option.slider||option.buttons.some(b=>b[1]===value)?value:option.start
    const angle=option.turn?range(q.angle,360,1,0):0
    let look=Object.hasOwn(option.views,q.look)?q.look:Object.keys(option.views)[0]
    if(page==='mount'&&at&&look==='plan')look='side'
    const plain=q.plain===true||q.plain==='1'
    s={page,v,at,angle,path,look,plain}
    for(const a of $('products').children){
      const k=a.dataset.key
      const compare=k==='compare'
      if((page==='compare'?compare:!compare&&v===k))a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
    for(const a of $('steps').children){
      const k=a.dataset.key
      if(k===page)a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
    $('steps').hidden=page==='compare'
    for(const a of $('walks').querySelectorAll('a[data-case]')){
      const key=a.dataset.case
      a.hidden=page!=='compare'&&key!==v
      a.textContent=label(key)+(page==='compare'?'':' case')
    }
    $('trialTour').hidden=page==='compare'
    $('trialTour').href=$(v+'Trial').href
    $('trialTour').setAttribute('aria-label','Play the '+label(v)+' rigid trial assembly')
    $('scenario').hidden=!items.length
    $('scenarioName').textContent=picking(page)?'Start':page==='mount'?'Gauge':'Posture'
    $('path').replaceChildren(...items.map(([k,text])=>new Option(text,k,false,k===path)))
    $('range').hidden=!option.slider
    $('turn').hidden=!option.turn
    $('what').textContent=option.slider||''
    $('motion').max=end
    $('motion').step=option.step||1
    $('nudge').hidden=!picking(page)
    choice('actions',option.buttons,at=>{
      if(page==='mount'&&s.look==='plan'&&at)adjust({at,look:'side'},false)
      else adjust({at},page!=='build')
    })
    choice('cameras',Object.entries(option.views).map(([v,k])=>[k,v]),look=>{
      adjust(look==='plan'?{look,at:0}:{look},false)
    })
    draw(q.params)
    if(scroll)$('work').scrollIntoView({block:'start'})
  }

  const next=dir=>adjust({at:Math.max(0,Math.min(option.end,s.at+dir))})
  $('earlier').onclick=()=>next(-1)
  $('later').onclick=()=>next(1)
  $('motion').oninput=e=>adjust({at:Number(e.target.value)})
  $('angle').oninput=e=>adjust({angle:Number(e.target.value)})
  $('plain').onclick=()=>adjust({plain:!s.plain})
  $('path').onchange=e=>{
    open({...s,path:e.target.value,at:undefined})
    link.replace()
  }
  // Slider changes should carry over
  // even when a link is opened directly in another tab.
  function anchors(){
    const {page,v,path,plain,at,angle,look}=s
    for(const a of [...$('products').children,...$('steps').children]){
      const product=a.parentElement.id==='products'
      const k=a.dataset.key
      const next=product?(k==='compare'?'compare':page==='compare'?'case':page):k
      const target=product&&k!=='compare'?k:v
      const q=new URLSearchParams({v:target})
      if(plain)q.set('plain',1)
      if(product&&path)q.set('path',path)
      if(product&&look&&page===next)q.set('look',look)
      if(option.turn&&next!=='joint')q.set('angle',angle)
      if(picking(page)&&picking(next)){
        q.set('path',path)
        const track=data[target][path]
        if(track){
          const from=data[v][path],delta=at-from.at
          const remaining=from.poses.length-1-at
          const to=target===v?at:path==='pull'&&remaining<=29?track.poses.length-1-remaining:
            at===from.poses.length-1?track.poses.length-1:
            Math.min(track.poses.length-1,Math.max(0,track.at+delta))
          q.set('at',to)
        }
      }else if(['case','joint','compare'].includes(page)&&['case','joint','compare'].includes(next)){
        const t=page==='compare'?at/100:v==='span'?at/32.2:at/95
        if(next==='compare')q.set('at',t<=0?0:t<=.6?32:100)
        else q.set('at',target==='span'?Math.min(32.2,t*32.2).toFixed(1):Math.round(t*95))
      }else if(product&&page==='hold')q.set('at',at)
      a.href='#'+next+'&'+q
    }
  }
  function route(){
    const [page,...fields]=location.hash.slice(1).split('&')
    const params=new URLSearchParams(fields.join('&'))
    if(page&&!Object.hasOwn(pages,page)&&s)return
    open({...Object.fromEntries(params),page,params},Boolean(s&&window.scrollY>$('work').offsetTop+50))
  }
  route()
  $('products').hidden=false
  $('share').hidden=$('controls').hidden=false
  window.addEventListener('hashchange',route)
}

const load=name=>fetch('../objects/'+name+'.json').then(r=>{
  if(!r.ok)throw Error('Missing '+name)
  return r.json()
})
Promise.all(['pixel-three','pixel-pocket','three-reaches'].map(load))
  .then(values=>start(...values))
  .catch(error=>{
    console.error(error)
    $('hint').textContent='The 3D view could not load. The comparison and print instructions are below.'
  })
