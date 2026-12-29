// Share a product state, optional camera and surface point. Keep these
// details in the fragment so the workshop needs no server or account.
import {viewer} from './orbit.mjs'

const $=id=>document.getElementById(id)
function vector(value,limit=1e4) {
  if(!value)return
  const fields=value.split(',')
  if(fields.length!==3||fields.some(s=>!s.trim()))return
  const v=fields.map(Number)
  if(v.every(n=>Number.isFinite(n)&&Math.abs(n)<=limit))return v
}

export function linkView({name,fragment,caption,reset,ready}) {
  const canvas=document.querySelector('canvas'),poster=$('poster')
  const pin=$('pin'),msg=$('message'),manual=$('manual')
  let marker=null,down=null,adjusted=false
  function locate() {
    const p=marker&&view.project(marker.point)
    pin.hidden=!p||p.some(x=>x<0||x>1)
    if(!pin.hidden){
      pin.style.left=p[0]*100+'%'
      pin.style.top=p[1]*100+'%'
    }
  }
  const view=viewer(canvas,poster,{onDraw:locate})
  function clear(){
    marker=null
    pin.hidden=true
    msg.textContent=''
    manual.hidden=true
  }
  function show(scene,params,keep=false) {
    const eye=vector(params?.get('eye'))
    const camera=eye&&Math.abs(eye[1])<=1.571&&eye[2]>=.6&&eye[2]<=3?eye:null
    const point=vector(params?.get('mark'))
    clear()
    canvas.hidden=$('tools').hidden=!scene
    adjusted=Boolean(keep||camera)
    if(!scene){
      poster.hidden=true
      return
    }
    if(point&&camera){
      marker={point}
      msg.textContent='Marked at '+point.join(', ')+' mm in this view.'
    }
    canvas.setAttribute('aria-label',scene.alt+' Drag or use arrow keys to turn. Tap to mark. Home resets the view.')
    view.show(scene,{keepAngle:keep,camera})
  }
  function hash(detail=false){
    const [page,params]=fragment()
    if(detail&&!canvas.hidden){
      const eye=view.camera()
      if(eye)params.set('eye',eye.join(','))
      if(eye&&marker&&!pin.hidden)params.set('mark',marker.point.join(','))
    }
    return '#'+page+(params.size?'&'+params:'')
  }
  const replace=()=>history.replaceState(null,'',hash())
  async function share(){
    const url=location.href.split('#')[0]+hash(true)
    const label=marker&&!pin.hidden?' · '+(marker.part||'mark')+' at '+marker.point.join(', ')+' mm':''
    const text=name+' · '+caption()+label+'\n'+url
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
    view,caption,ready,fragment:()=>hash(true),marker:()=>pin.hidden?null:marker
  }))
  function zoom(factor){adjusted=true;view.magnify(factor)}
  $('minus').onclick=()=>zoom(1/1.26)
  $('plus').onclick=()=>zoom(1.26)
  $('reset').onclick=reset
  canvas.addEventListener('keydown',e=>{if(e.key==='Home')reset();else if(e.key.startsWith('Arrow'))adjusted=true})
  canvas.addEventListener('pointerdown',e=>{adjusted=true;down=[e.clientX,e.clientY]})
  canvas.addEventListener('pointerup',e=>{
    if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
    clear()
    marker=view.pick(e.clientX,e.clientY)
    if(marker){
      msg.textContent='Marked '+marker.part+' · '+marker.point.join(', ')+' mm'
      locate()
    }
  })
  return {show,replace,hasCamera:()=>adjusted}
}
