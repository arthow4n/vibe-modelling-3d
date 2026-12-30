import {openSketch} from './editor.mjs'
import {used} from './ink.mjs'
import {decodeSketch, packSketch, sketchCode, sourceURL, unpackSketch} from './transfer.mjs'

// A tab holds the last edited draft per review. Store the recipe and ink,
// never a screen capture. Just opening a shared sketch leaves the draft alone.
export function sketchLauncher({capture,button,resume,status,blank=false}) {
  const key='vibe-sketch:'+location.pathname
  let draft, active, pending
  try {
    const {hash,data,index}=JSON.parse(sessionStorage.getItem(key) || '{}')
    if (typeof hash==='string' && (!hash || hash.startsWith('#'))) {
      draft={hash,...unpackSketch(data)}
      if (Number.isInteger(index) && draft.notes[index]) draft.index=index
    }
  } catch {}
  const showDraft=()=>{ resume.hidden=!draft }
  showDraft()

  function problem(message) {
    status.textContent=message
    status.dataset.sketchError=''
    status.scrollIntoView({block:'nearest'})
  }
  async function launch(saved,linked=false) {
    if (active || pending) return
    const request={hash:location.hash}
    pending=request
    status.textContent=''
    delete status.dataset.sketchError
    try {
      const source=await capture(saved?.frame)
      if (pending!==request) return
      if (saved && JSON.stringify(source.frame)!==JSON.stringify(saved.frame)) {
        throw Error('This sketch belongs to a different view or revision. Ask for the PNG to see the original.')
      }
      active=openSketch(source,{
        notes:saved?.notes,index:saved?.index,linked,external:saved?.external,
        onChange({notes,index},toast) {
          const hash=source.url.replace(/^[^#]*/,'')
          draft=notes.some(used)?{notes,index,hash,frame:source.frame}:null
          try {
            if (draft) sessionStorage.setItem(key,JSON.stringify({hash,index,data:packSketch(source.frame,notes)}))
            else sessionStorage.removeItem(key)
          } catch { toast('Draft kept until you reload this page') }
        },
        onExit(){
          active=null
          showDraft()
          if (linked && request.hash===location.hash)
            history.replaceState(null,'',location.href.split('#')[0]+location.hash.split(/[#&]sketch=/)[0])
        }
      })
    } catch (e) {
      if (pending===request) problem(e.message || 'This sketch could not be opened.')
    } finally { if (pending===request) pending=null }
  }
  button.onclick=()=>launch()
  resume.onclick=()=>{
    if (!draft) return
    // A drag can change the camera without updating the browser URL.
    if (!blank) {
      history.replaceState(null,'',draft.hash || location.pathname)
      window.dispatchEvent(new HashChangeEvent('hashchange'))
    }
    launch(draft)
  }
  async function linkedSketch() {
    // Pasting a second link into the same tab changes only the fragment.
    // Retire the previous sheet before showing this view or a link error.
    const hash=location.hash, code=sketchCode(hash)
    pending=null
    if (active) {
      await new Promise(resolve=>{
        active.addEventListener('close',resolve,{once:true})
        active.close()
      })
    }
    if (code===null || hash!==location.hash) return
    try {
      const saved=await decodeSketch(code)
      if (hash===location.hash) await launch(saved,true)
    } catch {
      if (hash===location.hash) problem('This sketch link is incomplete. Ask for the full link or PNG.')
    }
  }
  window.addEventListener('hashchange',linkedSketch)
  if (sketchCode(location.hash)!==null) linkedSketch()
  else if (blank) launch(draft)
}

export function startBlank() {
  sketchLauncher({
    blank:true,
    button:document.getElementById('sketch'),
    resume:document.getElementById('resume'),
    status:document.getElementById('message'),
    capture:frame=>({
      title:'New idea',context:[],url:sourceURL(),
      frame:{width:frame?.width || innerWidth,height:frame?.height || Math.max(100,innerHeight-190)}
    })
  })
}
