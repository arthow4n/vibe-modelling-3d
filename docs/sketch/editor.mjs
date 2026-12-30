import {colour, historyFor, newNote, used} from './ink.mjs'
import {chatText, markedFrame, picture, plainText} from './sheet.mjs'
import {imageActions} from './image.mjs'
import {maxNotes, restoreNotes, sketchCode} from './transfer.mjs'
import {mountPaper} from './paper.mjs'
import {editorUI} from './ui.mjs'

export function openSketch(source, {notes=[newNote()],index,onChange,onExit,linked=false,external}={}) {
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
  const tools=['pen','arrow','erase','pan']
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
    for (const id of tools) $s(id).setAttribute('aria-pressed',String(id===name))
    paper.classList.toggle('pan',name==='pan')
    showPick()
    board.redraw()
  }
  for (const id of tools) $s(id).onclick=()=>activate(id)
  $s('pick').onclick=()=>activate(currentTool==='pick'?'pen':'pick')
  $s('title').textContent=source.image?'Draw on view':'New idea'
  $s('subtitle').textContent=source.context[0] || 'Freehand sketch'
  $s('tip').textContent=(source.sample?'Draw or hold to aim':'Draw with one finger')+' · Pinch to zoom'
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

  const tabs=$s('tabs'), list=$s('notes')
  const countNotes=({notes,index})=>notes.filter((n,i)=>i===index || used(n)).length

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
    const count=countNotes(history.value)
    const full=count===maxNotes && used(note)
    $s('new').disabled=!used(note) || full
    list.hidden=count<2
    list.querySelector('span').textContent=count+' notes'
    list.setAttribute('aria-label','View all '+count+' notes')
    showPick()
    $s('clearAll').disabled=$s('copy').disabled=!notes.some(used)
    $s('image').disabled=!source.image&&!notes.some(used)
    board.redraw()
    if (changed) onChange?.(history.value,toast)
  }
  list.onclick=()=>{
    if (board.busy) return
    const {index,notes}=history.value
    visiblePanel('list','Choose a note')
    tabs.replaceChildren(...notes.map((n,i)=>{
      if (i!==index && !used(n)) return
      const b=document.createElement('button')
      b.style.setProperty('--colour',colour(i).hex)
      if (i===index) b.setAttribute('aria-current','true')
      const num=document.createElement('span')
      num.className='number'
      num.textContent=i+1
      const text=document.createElement('span')
      text.textContent=n.text.trim() || (used(n)?colour(i).name+' marks':'New note')
      const count=document.createElement('small')
      count.textContent=n.strokes.length===1?'1 mark':n.strokes.length+' marks'
      b.append(num,text,count)
      b.onclick=()=>{
        dismiss()
        select(i)
        board.reveal(i)
      }
      return b
    }).filter(Boolean))
    tabs.querySelector('[aria-current]').scrollIntoView({block:'nearest'})
    if (notes.length===maxNotes && notes.every(used))
      $s('answer').textContent='All '+maxNotes+' notes are in use. Delete a note to make room.'
  }
  // Only an explicit Clear changes the framing. Keep its previous view
  // with the empty sheet for as long as it is in the undo stack.
  const cleared=new WeakMap()
  function clearSketch() {
    activate('pen')
    const empty=[newNote()]
    commit(empty,0)
    cleared.set(empty,board.resetView())
    toast('Sketch cleared · Undo to restore')
  }
  $s('clearAll').onclick=()=>{ if (!board.busy) clearSketch() }
  function step(action) {
    if (board.busy) return
    const {index,notes}=history.value
    history[action]()
    if (history.value.index!==index && currentTool==='pick') activate('pen')
    refresh(true)
    if (action==='undo') cleared.get(notes)?.()
    else if (cleared.has(history.value.notes)) board.resetView()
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
    tabs.hidden=type!=='list'
    $s('export').hidden=type!=='export'
    $s('manual').hidden=true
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
  $s('explain').onclick=()=>{
    if (board.busy) return
    if (currentTool==='pick') activate('pen')
    const {index,notes}=history.value
    words.value=notes[index].text
    words.placeholder=source.image?'What should change or stay the same?':'What does this part do?'
    $s('remove').querySelector('span').textContent=notes.some((n,i)=>i!==index && used(n))?'Delete note':'Start over'
    visiblePanel('edit','Note '+(index+1))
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
    dismiss()
    if (keep===-1) return clearSketch()
    commit(next,keep)
    toast('Note and marks removed · Undo to restore')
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
      toast(text.split('\n').at(-1).length>8000?'Copied · If chat trims the link, attach Image too':'Copied with sketch · Paste the whole message')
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
  async function showImage(shared=false,withNotes=shared||!source.image) {
    if (board.busy) return
    let preview, overflow=false
    try {
      preview=withNotes?picture(source,history.value.notes):markedFrame(source,history.value.notes)
    } catch (error) {
      if (!withNotes || !(error instanceof RangeError)) return toast(error.message)
      overflow=true
      preview=picture(source,history.value.notes,true)
    }
    const save=$s('save'), native=$s('native'), png=$s('png'), answer=$s('answer')
    const name=!withNotes?'marked-frame.png':source.image?'design-feedback.png':'new-idea.png'
    visiblePanel('export',shared?'Shared sketch':'Save image')
    $s('imageKind').hidden=!source.image
    $s('frameOnly').setAttribute('aria-pressed',String(!withNotes))
    $s('withNotes').setAttribute('aria-pressed',String(withNotes))
    $s('frameOnly').onclick=()=>showImage(shared,false)
    $s('withNotes').onclick=()=>showImage(shared,true)
    $s('imageHelp').textContent=withNotes?'Scroll to read the notes. Tap a detail to zoom.':
      'Original frame with ink. Choose With notes to include the margins and comments.'
    if (overflow) $s('imageHelp').textContent='Too much text for one PNG. Image shows marks only. Use Copy for chat for all notes.'
    $s('overflowNotes').hidden=!overflow
    $s('restore').hidden=!external || history.value.notes!==notes
    $s('back').hidden=!shared
    $s('preview').replaceChildren(preview)
    $s('preview').setAttribute('aria-pressed','false')
    const description=plainText(source,history.value.notes)
    preview.setAttribute('aria-label',description)
    $s('overflowNotes').value=overflow?description:''
    $s('preview').scrollTop=0
    $s('preview').scrollLeft=0
    await imageActions({preview,name,save,copy:png,native,status:answer})
  }
  $s('preview').onclick=e=>{
    const frame=$s('preview')
    const sheet=frame.firstElementChild
    const before=sheet.getBoundingClientRect()
    const x=e.detail?e.clientX-before.x:frame.scrollLeft+frame.clientWidth/2
    const y=e.detail?e.clientY-before.y:frame.scrollTop+frame.clientHeight/2
    frame.setAttribute('aria-pressed',String(frame.getAttribute('aria-pressed')!=='true'))
    // Keep the detail under the finger when enlarging a long note sheet.
    const scale=sheet.getBoundingClientRect().width/before.width
    frame.scrollBy(x*(scale-1),y*(scale-1))
  }
  $s('restore').querySelector('button').onclick=()=>{
    try {
      const paste=$s('restore').querySelector('textarea').value
      const restored=restoreNotes(paste,sketchCode(location.hash),{notes,external})
      external=null
      $s('restore').querySelector('textarea').value=''
      commit(restored)
      showImage(true)
    } catch (error) { $s('answer').textContent=error.message }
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
