import {colour, historyFor, newNote, used} from './ink.mjs'
import {chatText, picture, plainText} from './sheet.mjs'
import {maxNotes, maxText} from './transfer.mjs'
import {mountPaper} from './paper.mjs'
import {editorUI} from './ui.mjs'

export function openSketch(source, {notes=[newNote()],index,onChange,onExit,linked=false}={}) {
  const dialog=document.createElement('dialog')
  dialog.setAttribute('aria-label',source.image?'Draw on this view':'Sketch an idea')
  Object.assign(dialog.style,{position:'fixed',inset:'0',padding:0,margin:0,border:0,
    maxHeight:'none',maxWidth:'none',width:'100%',height:'100%',overflow:'hidden'})
  const host=document.createElement('div')
  dialog.append(host)
  const root=host.attachShadow({mode:'open'})
  root.innerHTML=editorUI()
  const $s=id=>root.getElementById(id)
  const paper=$s('paper'), panel=$s('panel'), words=$s('words')
  const history=historyFor(notes,index??Math.max(0,notes.findIndex(used)))
  let currentTool='pen', timeout, previous
  function showPick() {
    const {index,notes}=history.value
    const available=notes.some((n,i)=>i!==index && n.strokes.length)
    const picking=currentTool==='pick'
    $s('borrow').hidden=!available
    $s('pick').hidden=!(picking || (available && !used(notes[index])))
    $s('new').hidden=!$s('pick').hidden
    $s('pick').setAttribute('aria-pressed',String(picking))
    $s('pick').textContent=picking?'Done':'Pick marks'
  }
  const activate=name=>{
    currentTool=name
    clearToast()
    for (const id of ['pen','arrow','erase']) $s(id).setAttribute('aria-pressed',String(id===name))
    showPick()
    board.redraw()
  }
  for (const id of ['pen','arrow','erase']) $s(id).onclick=()=>activate(id)
  $s('pick').onclick=()=>activate(currentTool==='pick'?'pen':'pick')
  $s('title').textContent=source.image?'Draw on view':'New idea'
  $s('subtitle').textContent=source.context[0] || 'Freehand sketch'
  $s('tip').textContent=(source.sample?'Draw or hold to aim':'Draw with one finger')+' · Pinch to zoom'
  words.maxLength=maxText
  document.body.append(dialog)
  const scrollStyle=document.documentElement.style.overflow
  document.documentElement.style.overflow='hidden'
  dialog.showModal()

  function clearToast() {
    clearTimeout(timeout)
    $s('toast').hidden=true
  }
  function toast(message) {
    const status=$s('toast')
    clearToast()
    status.textContent=message
    status.hidden=false
    timeout=setTimeout(()=>{status.hidden=true},3500)
  }

  function select(index) {
    if (board.busy) return
    history.select(index)
    if (currentTool==='erase' || currentTool==='pick') activate('pen')
    refresh()
  }
  function commit(next,index) {
    history.commit(next,index)
    refresh(true)
  }

  const board=mountPaper({canvas:paper,layer:$s('inking'),fit:$s('fit'),tip:$s('tip'),source,history,
    tool:()=>currentTool,commit,select,toast})

  const tabs=$s('tabs'), active=$s('explain')
  function showActive() {
    if (active.offsetLeft<tabs.scrollLeft || active.offsetLeft+active.offsetWidth>tabs.scrollLeft+tabs.clientWidth)
      tabs.scrollLeft=active.offsetLeft-tabs.clientWidth/2+active.offsetWidth/2
  }
  const rowObserver=new ResizeObserver(showActive)
  rowObserver.observe(tabs)

  function refresh(changed=false) {
    clearToast()
    const {index,notes}=history.value
    const note=notes[index]
    const hex=colour(index).hex
    $s('app').style.setProperty('--colour',hex)
    $s('number').textContent=$s('editNumber').textContent=index+1
    $s('noteText').textContent=note.text.trim()
    $s('explain').setAttribute('aria-label','Edit note '+(index+1)+' · '+(note.text.trim() || 'Explain marks'))
    $s('undo').disabled=!history.canUndo
    $s('redo').disabled=!history.canRedo
    $s('new').disabled=!used(note) || (notes.length>=maxNotes && notes.every(used))
    showPick()
    $s('copy').disabled=$s('image').disabled=!notes.some(used)
    tabs.replaceChildren(...notes.map((n,i)=>{
      if (i===index) return active
      if (!used(n)) return
      const b=document.createElement('button')
      b.style.setProperty('--colour',colour(i).hex)
      b.title='Note '+(i+1)+' · '+(n.text || colour(i).name)
      b.setAttribute('aria-label',b.title)
      const num=document.createElement('span')
      num.className='number'
      num.textContent=i+1
      b.append(num)
      b.onclick=()=>select(i)
      return b
    }).filter(Boolean))
    showActive()
    board.redraw()
    if (changed) onChange?.(history.value,toast)
  }
  function step(action) {
    if (board.busy) return
    const {index}=history.value
    history[action]()
    if (history.value.index!==index && currentTool==='pick') activate('pen')
    refresh(true)
  }
  $s('undo').onclick=()=>step('undo')
  $s('redo').onclick=()=>step('redo')
  $s('new').onclick=()=>{
    if (board.busy) return
    const {notes}=history.value
    activate('pen')
    const empty=notes.findIndex(n=>!used(n))
    if (empty>=0) return commit(notes,empty)
    commit([...notes,newNote()],notes.length)
  }

  function visiblePanel(type,title) {
    if (panel.hidden) previous=root.activeElement
    clearToast()
    panel.hidden=false
    $s('dialogTitle').textContent=title
    $s('edit').hidden=$s('editNumber').hidden=type!=='edit'
    $s('export').hidden=type!=='export'
    $s('manual').hidden=true
    $s('remaining').hidden=true
    $s('answer').textContent=''
    for (const el of ['board','dock','bar']) $s(el).inert=true
    $s('sheet').scrollTop=0
    $s('sheet').focus({preventScroll:true})
  }
  function dismiss() {
    panel.hidden=true
    for (const el of ['board','dock','bar']) $s(el).inert=false
    previous?.focus({preventScroll:true})
  }
  function saveNote() {
    const {index,notes}=history.value
    if (notes[index].text!==words.value) {
      commit(notes.map((n,i)=>i===index?{...n,text:words.value}:n))
    }
    dismiss()
  }
  function showLimit() {
    const remaining=maxText-words.value.length, label=$s('remaining')
    label.hidden=remaining>60
    label.classList.toggle('limit',remaining===0)
    if (!label.hidden) label.textContent=remaining?remaining+' left':'Note full'
  }
  words.oninput=showLimit
  $s('explain').onclick=()=>{
    if (board.busy) return
    if (currentTool==='pick') activate('pen')
    const {index,notes}=history.value
    words.value=notes[index].text
    words.placeholder=source.image?'What should change or stay the same?':'What does this part do?'
    $s('remove').querySelector('span').textContent=notes.some((n,i)=>i!==index && used(n))?'Delete note':'Start over'
    visiblePanel('edit','Note '+(index+1))
    showLimit()
    words.focus()
    words.setSelectionRange(words.value.length,words.value.length)
  }
  $s('edit').onsubmit=e=>{e.preventDefault();saveNote()}
  $s('borrow').onclick=()=>{saveNote();activate('pick')}
  $s('remove').onclick=()=>{
    const {index,notes}=history.value
    const next=notes.with(index,newNote())
    const previous=next.findLastIndex((n,i)=>i<index && used(n))
    const keep=previous===-1?next.findIndex(used):previous
    if (keep===-1) commit([newNote()],0)
    else commit(next,keep)
    dismiss()
    toast(keep===-1?'Sketch cleared · Undo to restore':'Note and marks removed · Undo to restore')
  }
  const done=()=>!$s('edit').hidden?saveNote():dismiss()
  $s('cancel').onclick=done
  panel.onclick=e=>{if(e.target===panel)done()}

  async function copy() {
    if (board.busy) return
    clearToast()
    const {notes}=history.value
    let text
    try {
      text=await chatText(source,notes)
      await navigator.clipboard.writeText(text)
      toast(text.length>8000?'Copied · If chat trims the link, attach Image too':'Copied with sketch · Paste into chat')
    } catch (error) {
      visiblePanel('manual','Copy for chat')
      $s('answer').textContent=text?'Select and copy the text below. It includes the sketch.':
        'Only the notes fit here. Use Image to send the full sketch.'
      const manual=$s('manual')
      manual.value=text || plainText(source,notes)
      manual.hidden=false
      manual.focus()
      manual.select()
      manual.scrollTop=0
    }
  }
  $s('copy').onclick=copy
  async function showImage(shared=false) {
    if (board.busy) return
    let preview
    try {
      preview=picture(source,history.value.notes)
    } catch (error) {
      toast(error.message)
      return
    }
    const save=$s('save'), native=$s('native'), png=$s('png'), answer=$s('answer')
    const name=source.image?'design-feedback.png':'new-idea.png'
    visiblePanel('export',shared?'Shared sketch':'Image for chat')
    $s('back').hidden=!shared
    $s('preview').replaceChildren(preview)
    $s('preview').setAttribute('aria-pressed','false')
    preview.setAttribute('aria-label',plainText(source,history.value.notes))
    $s('preview').scrollTop=0
    native.hidden=png.hidden=true
    save.disabled=true
    const blob=await new Promise(resolve=>preview.toBlob(resolve))
    if (!preview.isConnected) return
    if (!blob) { answer.textContent='Cannot save this image. Try Copy for chat.'; return }
    save.disabled=false
    save.onclick=()=>{
      const a=document.createElement('a')
      a.href=URL.createObjectURL(blob)
      a.download=name
      a.click()
      setTimeout(()=>URL.revokeObjectURL(a.href),30000)
      answer.textContent='Attach '+name+' from Downloads.'
    }
    if (navigator.clipboard?.write && window.ClipboardItem) {
      png.hidden=false
      png.onclick=async()=>{
        try {
          await navigator.clipboard.write([new ClipboardItem({'image/png':blob})])
          answer.textContent='Image copied. If it won’t paste, use Save PNG.'
        } catch { answer.textContent='Image copy unavailable. Use Save PNG.' }
      }
    }
    const share={files:[new File([blob],name,{type:'image/png'})]}
    if (navigator.share && navigator.canShare?.(share)) {
      native.hidden=false
      native.onclick=async()=>{
        try { await navigator.share(share) }
        catch (e) { if (e.name!=='AbortError') answer.textContent='Sharing unavailable. Use Save PNG.' }
      }
    }
  }
  $s('preview').onclick=()=>{
    const frame=$s('preview')
    frame.setAttribute('aria-pressed',String(frame.getAttribute('aria-pressed')!=='true'))
  }
  $s('back').onclick=dismiss
  $s('image').onclick=()=>showImage()
  dialog.onkeydown=e=>{
    if (e.key==='Escape') {
      e.preventDefault()
      if (!panel.hidden) dismiss()
      else if (currentTool==='pick') activate('pen')
      else dialog.close()
    }
    if ((e.ctrlKey || e.metaKey) && !e.isComposing) {
      const key=e.key.toLowerCase()
      if (!panel.hidden) {
        if (key==='enter' && !$s('edit').hidden) saveNote()
      } else if (key==='z' || key==='y') {
        e.preventDefault()
        step(e.shiftKey || key==='y'?'redo':'undo')
      }
    }
  }
  dialog.oncancel=e=>{
    if (!panel.hidden) { e.preventDefault(); done() }
    else if (currentTool==='pick') { e.preventDefault(); activate('pen') }
  }
  $s('leave').onclick=()=>dialog.close()

  // Mobile keyboards often resize only the visual viewport.
  const viewport=window.visualViewport
  function adjust() {
    if (viewport?.scale!==1) return
    panel.style.height=viewport.height+'px'
    panel.style.top=viewport.offsetTop+'px'
  }
  viewport?.addEventListener('resize',adjust)
  viewport?.addEventListener('scroll',adjust)
  adjust()
  dialog.onclose=()=>{
    viewport?.removeEventListener('resize',adjust)
    viewport?.removeEventListener('scroll',adjust)
    clearTimeout(timeout)
    rowObserver.disconnect()
    board.dispose()
    dialog.remove()
    document.documentElement.style.overflow=scrollStyle
    onExit?.()
  }
  activate('pen')
  refresh()
  if (linked) showImage(true)
  return dialog
}
