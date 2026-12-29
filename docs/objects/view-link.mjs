// Share a product state, optional camera and surface point. Keep these
// details in the fragment so the workshop needs no server or account.
import {viewer} from './orbit.mjs'
import {usePlayer} from './use-player.mjs'

const $=id=>document.getElementById(id)
function vector(value,limit=1e4) {
  if(!value)return
  const fields=value.split(',')
  if(fields.length!==3||fields.some(s=>!s.trim()))return
  const v=fields.map(Number)
  if(v.every(n=>Number.isFinite(n)&&Math.abs(n)<=limit))return v
}

// A tap in the normal viewer is harmless. Mark arms one selection and
// leaves the point available for Copy or Draw until explicitly cleared.
export function markedView(onMove) {
  const canvas=document.querySelector('canvas'),poster=$('poster')
  const pin=$('pin'),msg=$('message'),manual=$('manual')
  const button=document.createElement('button')
  button.id='mark'
  $('share').before(button)
  let marker=null, armed=false
  function locate() {
    const p=marker&&view.project(marker.point)
    pin.hidden=!p||p.some(x=>x<0||x>1)
    if(!pin.hidden){
      pin.style.left=p[0]*100+'%'
      pin.style.top=p[1]*100+'%'
    }
  }
  function set(next,picking=false) {
    armed=picking
    marker=next
    button.textContent=marker?'Clear mark':armed?'Cancel':'Mark'
    button.setAttribute('aria-pressed',String(armed))
    canvas.classList.toggle('marking',armed)
    pin.hidden=true
    manual.hidden=true
    msg.textContent=armed?'Tap a surface to mark it.':marker?
      'Marked '+(marker.part?marker.part+' · ':'at ')+marker.point.join(', ')+' mm':''
  }
  const view=viewer(canvas,poster,{onDraw:locate,onMove,onTap(x,y){
    if (!armed) return
    const hit=view.pick(x,y)
    if (hit) {
      set(hit)
      locate()
    } else msg.textContent='No surface here. Tap the model or cancel.'
  }})
  const cancelMark=()=>{ if (armed) set(null) }
  button.onclick=()=>{
    if (marker && location.hash.includes('&mark='))
      history.replaceState(null,'',location.hash.replace(/&mark=[^&]*/,''))
    set(null,!armed&&!marker)
  }
  canvas.addEventListener('keydown',e=>{ if (e.key==='Escape') cancelMark() })
  set(null)
  return {...view,setMark:set,cancelMark,marker:()=>pin.hidden?null:marker}
}

export function linkView({name,fragment,caption:describe,reset,ready,usage}) {
  const canvas=document.querySelector('canvas'),poster=$('poster')
  const msg=$('message'),manual=$('manual')
  let adjusted=false
  const view=markedView(()=>{adjusted=true})
  const player=usage&&usePlayer({source:usage,view,link:hash,keepAngle(newCue){
    // Let an authored camera follow the moving model again after a cut.
    if(newCue)adjusted=false
    return adjusted
  }})
  const caption=()=>player?.caption()||describe()
  function show(scene,params,keep=false) {
    player?.leave()
    const eye=vector(params?.get('eye'))
    const camera=eye&&Math.abs(eye[1])<=1.571&&eye[2]>=.6&&eye[2]<=3?eye:null
    const point=vector(params?.get('mark'))
    view.setMark(scene&&point&&camera?{point}:null)
    canvas.hidden=$('tools').hidden=!scene
    adjusted=Boolean(keep||camera)
    if(player?.update(fragment(),scene&&params,camera))return
    if(!scene){
      poster.hidden=true
      return
    }
    canvas.setAttribute('aria-label',scene.alt+' Drag or use arrow keys to turn. Choose Mark to select a surface. Home resets the view.')
    view.show(scene,{keepAngle:keep,camera})
  }
  function hash(detail=false){
    const [page,params]=player?.fragment()||fragment()
    if(detail&&!canvas.hidden){
      const eye=view.camera()
      if(eye)params.set('eye',eye.join(','))
      const marker=view.marker()
      if(eye&&marker)params.set('mark',marker.point.join(','))
    }
    return '#'+page+(params.size?'&'+params:'')
  }
  const replace=()=>history.replaceState(null,'',hash())
  async function share(){
    view.cancelMark()
    const marker=view.marker()
    const url=location.href.split('#')[0]+hash(true)
    const label=marker?' · '+(marker.part||'mark')+' at '+marker.point.join(', ')+' mm':''
    const subject=player?.caption()||name+' · '+describe()
    const text=subject+label+'\n'+url
    history.replaceState(null,'',url)
    try{
      await navigator.clipboard.writeText(text)
      manual.hidden=true
      msg.textContent='View copied. Paste it into the conversation.'
    }catch{
      manual.value=text.replace('\n',' ')
      manual.hidden=false
      manual.select()
      msg.textContent='Copy the selected link to share this view.'
    }
  }
  $('share').onclick=share
  import('../sketch/review.mjs').then(({reviewSketch})=>reviewSketch({
    view,caption,ready,fragment:()=>hash(true),marker:view.marker
  }))
  function zoom(factor){adjusted=true;view.magnify(factor)}
  $('minus').onclick=()=>zoom(1/1.26)
  $('plus').onclick=()=>zoom(1.26)
  const home=()=>{if(player?.active()){adjusted=false;view.reset()}else reset()}
  $('reset').onclick=home
  canvas.addEventListener('keydown',e=>{if(e.key==='Home')home();else if(e.key.startsWith('Arrow'))adjusted=true})
  return {show,replace,hasCamera:()=>adjusted}
}
