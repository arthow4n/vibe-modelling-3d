// Display the original manual reviews unchanged. The shared sketch launcher
// supplies the stage and its link after the review has installed its controls.
// In particular, Inspect step must still resolve through the old URL handler.
import {registerUseTools} from '../sketch/review.mjs'
import {viewHash,copyView,viewCamera} from './view-link.mjs'
import {usePlayer} from './use-player.mjs'
import {loadModel} from './use-model.mjs'

const $=id=>document.getElementById(id)
const name=location.pathname.split('/').pop().replace(/\.html$/,'')
function parse(hash){
  const [page,...fields]=hash.slice(1).split('&')
  return [page,new URLSearchParams(fields.join('&'))]
}

registerUseTools(async({view,fragment,caption,ready})=>{
  const bar=$('useTools'),canvas=document.querySelector('canvas')
  const walks=$('walks')
  if(walks){
    for(const a of walks.querySelectorAll('[data-case]'))a.dataset.assembly=''
    bar.append(walks)
  }
  const assembly=document.querySelector('#watch #play, .guide-links a[href*="#play=all"]')
  if(assembly){
    assembly.dataset.assembly=''
    if(name==='pixel-pocket')assembly.textContent='Trial assembly'
    bar.append(assembly)
  }

  let source,adjusted=false,serial=0
  const models=new Map()
  // The cup predates linkView. Its manual controller only accepts and
  // emits a three-number eye. Preserve its route and the separate pan
  // through Inspect step, manual sharing, sketches and Back to guide.
  const oldCamera=name==='dental-cup'
  const panned=()=>oldCamera&&!canvas.hidden&&view.camera()?.length===5
  function link(){
    if(player.active())return viewHash(player.fragment(),view)
    const raw=fragment()
    return panned()?viewHash(parse(raw),view):raw
  }
  const player=usePlayer({source:()=>source,view,link,keepAngle(cut){
    if(cut)adjusted=false
    return adjusted
  }})
  async function navigate(){
    const stamp=++serial
    player.leave()
    await ready?.()
    if(stamp!==serial)return
    const [page,q]=parse(fragment())
    const id=name==='dental-packing'?'dental-'+page:name
    if(!models.has(id))models.set(id,loadModel(id))
    const next=await models.get(id)
    if(stamp!==serial)return
    source=next
    const [,params]=parse(location.hash)
    const camera=viewCamera(params)
    adjusted=Boolean(camera)
    const inGuide=player.update([page,q],params,camera)
    if(!inGuide&&oldCamera&&!canvas.hidden&&camera?.length===5)view.restoreCamera(camera)
  }
  await navigate()
  window.addEventListener('hashchange',navigate)
  // Manual sliders replace the URL without firing hashchange.
  for(const event of ['click','change','input'])document.addEventListener(event,e=>{
    if(!player.active()&&e.target.closest('.product, #work')&&!e.target.closest('#useTools'))
      player.update(parse(fragment()))
  })
  // Keep the manual Reset and the shared Mark, Draw and zoom controls.
  // Only intercept manual sharing when the old link would drop a pan.
  document.addEventListener('click',e=>{
    const id=e.target.closest('button')?.id
    if(!player.active()&&!(id==='share'&&panned()))return
    if(id==='minus'||id==='plus')adjusted=true
    if(id==='share'||id==='reset'){
      e.stopPropagation()
      if(id==='share')copyView(view,link(),player.caption()||document.title+' · '+caption())
      else {adjusted=false;view.reset()}
    }
  },true)
  canvas.addEventListener('pointermove',e=>{if(e.buttons)adjusted=true})
  canvas.addEventListener('wheel',()=>{adjusted=true})
  canvas.addEventListener('keydown',e=>{
    if(!player.active())return
    if(e.key.startsWith('Arrow'))adjusted=true
    if(e.key==='Home'){e.stopImmediatePropagation();adjusted=false;view.reset()}
  },true)
  return {fragment:link,caption:()=>player.caption()||caption()}
})
