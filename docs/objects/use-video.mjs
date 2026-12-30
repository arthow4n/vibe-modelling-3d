import {sequence} from './use-sequence.mjs'

const $=id=>document.getElementById(id)
const format=(width,height)=>({codec:'avc1.42E01F',avc:{format:'avc'},width,height,
  framerate:24,bitrate:3000000,latencyMode:'quality'})
const formats={portrait:format(720,1280),landscape:format(1280,720)}
const unsupported='This browser cannot create MP4 video here. You can still watch and inspect every step.'

function videoDialog(){
  const dialog=document.createElement('dialog')
  dialog.id='videoDialog'
  dialog.setAttribute('aria-labelledby','videoTitle')
  dialog.innerHTML=`
    <div class="videoTop"><h2 id="videoTitle">Export video</h2><button id="closeVideo">Close</button></div>
    <p id="videoSubject"></p>
    <div id="videoSettings">
      <p>Save a silent MP4 with the guide’s camera on this device.</p>
      <label>What to save<select id="movieScope"></select></label>
      <div class="fields">
        <label>Layout<select id="movieShape">
          <option value="portrait">Portrait · 9∶16</option><option value="landscape">Landscape · 16∶9</option>
        </select></label>
        <label>Video speed<select id="movieSpeed"></select></label>
      </div>
      <label><input type="checkbox" id="canvasOnly"> 3D view only (no captions)</label>
      <p id="movieDetails"></p>
      <button id="createVideo">Create MP4</button>
    </div>
    <div id="videoWorking" hidden>
      <progress id="movieProgress" value="0" max="100" aria-label="Video export"></progress>
      <p>Keep this page open. You can hide this window and keep inspecting the model.</p>
      <button id="cancelVideo">Cancel export</button>
    </div>
    <div id="videoReady" hidden>
      <video id="videoPreview" controls playsinline preload="metadata" aria-label="Product use video"></video>
      <p id="videoSize"></p>
      <div class="videoActions"><a id="saveVideo" download>Save MP4</a><button id="shareVideo" hidden>Share</button></div>
      <button id="newVideo">Make another video</button>
    </div>
    <p id="movieError" role="alert" hidden></p>`
  document.body.append(dialog)
  return dialog
}

export function videoControls(buttons,selection,playing) {
  let open
  for(const button of buttons){
    button.setAttribute('aria-label','Export use video')
    button.onclick=()=>{
      open??=setup(buttons,selection,playing)
      open()
    }
  }
}

function setup(buttons,selection,playing) {
  const dialog=videoDialog(),scope=$('movieScope'),speed=$('movieSpeed'),layout=$('movieShape')
  const preview=$('videoPreview'),save=$('saveVideo')
  let job,worker,url,file,support
  for(const opt of $('useRate').options)speed.add(opt.cloneNode(true))
  layout.value=innerHeight>=innerWidth?'portrait':'landscape'

  function show(state,percent=0){
    const working=state==='working',ready=state==='ready'
    $('videoSettings').hidden=state!=='settings'
    $('videoWorking').hidden=!working
    $('videoReady').hidden=!ready
    $('movieError').hidden=true
    $('movieProgress').value=percent
    $('closeVideo').textContent=working?'Hide':'Close'
    $('videoTitle').textContent=working?'Making video · '+percent+'%':ready?'Video ready':'Export video'
    for(const button of buttons){
      button.textContent=working?percent+'%':ready?'Save':'Video'
      button.setAttribute('aria-label',working?'Making video · '+percent+'%':ready?'Save use video':'Export use video')
      button.dataset.state=state
    }
  }
  function message(text){
    $('movieError').textContent=text
    $('movieError').hidden=false
  }
  function dispose(){
    worker?.terminate()
    worker=null
    if(url){
      preview.pause()
      preview.removeAttribute('src')
      preview.load()
      save.removeAttribute('href')
      URL.revokeObjectURL(url)
      url=file=null
    }
  }
  function details(){
    const {width,height,framerate}=formats[layout.value]
    const seconds=sequence(job.guide,scope.value).duration/+speed.value
    $('movieDetails').textContent=width+' × '+height+' · '+framerate+' fps · '+seconds.toFixed(1)+' s'+
      (!$('canvasOnly').checked&&+speed.value>2?' · Captions will pass quickly.':'')
  }
  async function prepare(current){
    dispose()
    job=current
    show('checking')
    $('videoSubject').textContent=job.guide.name
    if(!window.Worker||!window.OffscreenCanvas||!window.VideoEncoder||!window.VideoFrame){
      message(unsupported)
      return
    }
    const options=[...layout.options]
    support??=Promise.all(options.map(async opt=>{
      try{opt.disabled=!(await VideoEncoder.isConfigSupported(formats[opt.value])).supported}
      catch{opt.disabled=true}
    }))
    await support
    if(job!==current)return
    const available=options.find(opt=>!opt.disabled)
    if(!available){message(unsupported);return}
    if(layout.selectedOptions[0].disabled)layout.value=available.value
    speed.value=job.rate
    const steps=job.guide.steps
    scope.replaceChildren(new Option('All '+steps.length+' steps',''),
      ...steps.map((s,i)=>new Option((i+1)+'. '+s.title,s.id)))
    scope.value=job.only||''
    show('settings')
    details()
  }
  function failed(reason){
    dispose()
    show('settings')
    message(reason||unsupported)
  }
  function complete(blob){
    dispose()
    const name=$('videoSubject').textContent.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/-$/,'')
    file=new File([blob],name+'.mp4',{type:'video/mp4'})
    url=URL.createObjectURL(file)
    save.href=url
    save.download=file.name
    preview.src=url
    $('videoSize').textContent='MP4 · '+speed.value+'× · '+(file.size/1000000).toFixed(1)+' MB'
    $('shareVideo').hidden=true
    try{$('shareVideo').hidden=!navigator.share||!navigator.canShare?.({files:[file]})}catch{}
    show('ready')
  }
  function priority(){
    worker?.postMessage({reviewing:!dialog.open&&!document.hidden&&playing()})
  }
  function start(){
    show('working')
    const action=job.guide.steps.find(s=>s.id===scope.value)
    $('videoSubject').textContent=job.guide.name+' · '+(action?.title||'Full use walkthrough')
    try{
      const task=new Worker(new URL('./use-movie.mjs',import.meta.url),{type:'module'})
      worker=task
      task.onerror=e=>{e.preventDefault();if(worker===task)failed(unsupported)}
      task.onmessage=({data})=>{
        if(task!==worker)return
        if(data.error)failed(data.error)
        else if(data.file){
          try{complete(data.file)}catch{failed('This browser could not save the video. Try another browser.')}
        }else{show('working',data.percent);priority()}
      }
      task.postMessage({...job,only:scope.value,rate:+speed.value,
        canvasOnly:$('canvasOnly').checked,settings:formats[layout.value]})
    }catch{failed(unsupported)}
  }
  function open(){
    const current=selection()
    if(!worker&&!file)prepare(current)
    $('newVideo').textContent=job.guide.name===current.guide.name?'Make another video':'Make a video for '+current.guide.name
    dialog.showModal()
    priority()
  }
  $('canvasOnly').onchange=speed.onchange=scope.onchange=layout.onchange=details
  $('closeVideo').onclick=()=>dialog.close()
  dialog.onclose=()=>{preview.pause();priority()}
  $('createVideo').onclick=start
  $('cancelVideo').onclick=$('newVideo').onclick=()=>prepare(selection())
  $('shareVideo').onclick=async()=>{
    try{await navigator.share({files:[file]})}
    catch(e){if(e.name!=='AbortError')message('Sharing is unavailable. Use Save MP4 to keep a copy.')}
  }
  window.addEventListener('pagehide',e=>{if(!e.persisted)dispose()})
  return open
}
