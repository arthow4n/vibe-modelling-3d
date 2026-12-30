import {icon} from './ui.mjs'

// Encode once, before the next button press. Clipboard write and native
// share can then run directly in a user gesture, including on mobile.
export async function imageActions({preview,name,save,copy,native,status}) {
  save.disabled=copy.disabled=true
  if(native)native.hidden=true
  status.textContent='Preparing PNG…'
  const blob=await new Promise(resolve=>preview.toBlob(resolve,'image/png'))
  if(!preview.isConnected)return
  if(!blob){status.textContent='This browser couldn’t save the image.';return}
  save.disabled=false
  const size=preview.width+' × '+preview.height+' PNG'
  status.textContent=size
  save.onclick=()=>{
    const a=document.createElement('a')
    a.href=URL.createObjectURL(blob)
    a.download=name
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),30000)
    status.textContent='Download started · '+name
  }
  const fallback='Image copy unavailable. Choose Download image.'
  const canCopy=navigator.clipboard?.write && window.ClipboardItem &&
    (!ClipboardItem.supports || ClipboardItem.supports('image/png'))
  copy.hidden=false
  copy.disabled=!canCopy
  if(!canCopy)status.textContent=fallback
  copy.onclick=async()=>{
    try {
      await navigator.clipboard.write([new ClipboardItem({'image/png':blob})])
      status.textContent='Image copied. '+size
    } catch { status.textContent=fallback }
  }
  if(native && navigator.share && navigator.canShare) {
    const share={files:[new File([blob],name,{type:'image/png'})]}
    let available=false
    try { available=navigator.canShare(share) } catch {}
    if(available) {
      native.hidden=false
      native.onclick=async()=>{
        try { await navigator.share(share) }
        catch(e){if(e.name!=='AbortError')status.textContent='Sharing unavailable. Choose Download image.'}
      }
    }
  }
}

// Take the pixels at the instant of the click, not when encoding ends.
// The preview stays independent of the canvas as playback continues.
export function imageButton(capture,id='frameImage') {
  const button=document.createElement('button')
  button.id=id
  button.innerHTML=icon('image')+' Image'
  button.firstElementChild.setAttribute('width',17)
  button.firstElementChild.setAttribute('height',17)
  button.title='Download or copy the current frame'
  button.setAttribute('aria-haspopup','dialog')
  button.onclick=async()=>{
    const dialog=document.createElement('dialog')
    dialog.id='frameDialog'
    dialog.setAttribute('aria-labelledby','frameTitle')
    dialog.innerHTML=`
      <style>
        #frameDialog{border:0;border-radius:16px;background:#fbfcfa;color:#172e32;box-sizing:border-box;
          width:min(94vw,480px);max-width:100%;max-height:94dvh;padding:16px;
          font:15px/1.4 system-ui,sans-serif;box-shadow:0 12px 60px #102f3940;overscroll-behavior:contain}
        #frameDialog::backdrop{background:#102e3680}
        #frameDialog div{display:flex;align-items:center;justify-content:space-between;gap:8px}
        #frameDialog strong{font-size:1.15rem}
        #frameDialog button{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:44px;
          font:600 .92rem/1.2 system-ui,sans-serif;color:#075e53;background:white;
          border:1px solid #cad9d5;border-radius:10px;padding:8px;cursor:pointer}
        #frameDialog button:disabled{opacity:.5;cursor:default}
        #frameDialog button:hover:enabled{border-color:#075e53}
        #frameDialog #downloadImage{background:#075e53;color:white}
        #frameDialog #frameActions button{flex:1}
        #frameDialog svg{width:18px;height:18px}
        #frameDialog canvas{display:block;position:static;width:100%;height:auto;
          max-height:54dvh;object-fit:contain;margin:12px auto;cursor:auto;border-radius:8px}
        #frameDialog p{color:#415958;margin:10px 0 0;overflow-wrap:anywhere;font-size:.88rem}
        @media(max-width:415px){#frameDialog #frameActions svg{display:none}}
      </style>
      <div><strong id="frameTitle">Current frame</strong><button id="closeImage" autofocus>Close</button></div>
      <div id="frameActions">
        <button id="downloadImage" disabled>${icon('download')} Download image</button>
        <button id="copyImage" disabled>${icon('copy')} Copy image</button>
      </div>
      <p role="status">Preparing PNG…</p>`
    const status=dialog.querySelector('p')
    dialog.querySelector('#closeImage').onclick=()=>dialog.close()
    dialog.onclose=()=>dialog.remove()
    document.body.append(dialog)
    try{
      const snapshot=capture()
      dialog.showModal()
      const preview=await snapshot
      if(!dialog.open)return
      const filename=location.pathname.split('/').pop().replace(/\.html$/,'')||'review'
      dialog.querySelector('#frameActions').before(preview)
      await imageActions({preview,name:filename+'-frame.png',status,
        save:dialog.querySelector('#downloadImage'),copy:dialog.querySelector('#copyImage')})
    }catch(error){
      if(!dialog.isConnected)return
      if(!dialog.open)dialog.showModal()
      status.textContent='Couldn’t save this frame. Wait for the view to load and try again.'
    }
  }
  return button
}
