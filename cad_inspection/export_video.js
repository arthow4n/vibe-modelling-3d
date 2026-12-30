// Load the worker only after an explicit request. Playback, including
// animation on browsers with no encoder, never waits for this feature.
function videoControls(){
  const dialog=$('videoDialog'),button=$('tourVideo'),manual=$('manualVideo');
  const speed=$('movieSpeed'),layout=$('movieShape'),preview=$('videoPreview'),save=$('saveVideo');
  const unsupported='This browser cannot create MP4 video here. You can still watch and inspect every step.';
  const format=(width,height)=>({codec:'avc1.42E01F',avc:{format:'avc'},width,height,
    framerate:24,bitrate:3000000,latencyMode:'quality'});
  const formats={portrait:format(720,1280),landscape:format(1280,720)};
  let first,title,resume,worker,file,url,support;
  function show(state,percent=0){
    const working=state==='working',ready=state==='ready';
    $('videoSettings').hidden=working||ready;
    $('videoWorking').hidden=!working;
    $('videoReady').hidden=!ready;
    $('movieError').hidden=true;
    $('movieProgress').value=percent;
    $('closeVideo').textContent=working?'Hide':'Close';
    $('videoTitle').textContent=working?'Making video · '+percent+'%':ready?'Video ready':'Export video';
    button.lastElementChild.textContent=working?percent+'%':ready?'Save':'Video';
    manual.textContent=working?'Making video · '+percent+'%':ready?'Save assembly video':'Export assembly video';
    button.setAttribute('aria-label',working?manual.textContent:ready?'Save assembly video':'Export video');
    button.dataset.state=manual.dataset.state=state;
  }
  function message(text){
    $('movieError').textContent=text;
    $('movieError').hidden=false;
  }
  function dispose(){
    if(worker){worker.terminate();worker=null}
    if(url){
      preview.pause();preview.removeAttribute('src');preview.load();
      save.removeAttribute('href');
      URL.revokeObjectURL(url);
      url=file=null;
    }
  }
  function failed(reason){
    dispose();show('failed');
    button.lastElementChild.textContent='Retry';
    manual.textContent='Video export failed · Retry';
    message(reason||unsupported);
  }
  function details(){
    const {width,height,framerate}=formats[layout.value];
    $('movieDetails').textContent=width+' × '+height+' · '+framerate+' fps'+
      (!$('canvasOnly').checked&&Number(speed.value)>2?' · Captions will pass quickly.':'');
  }
  async function prepare(){
    dispose();show('settings');
    const route=orderedSteps(scene.assembly,model);
    first=route[0].name;
    title=route[0].assembly.title.split(' · ')[0];
    $('videoSubject').textContent=title+' · '+route.length+(route.length===1?' step':' steps');
    $('movieTrial').hidden=theater.active||!scene.assembly.trial_of;
    $('videoSettings').hidden=true;
    if(!window.Worker||!window.OffscreenCanvas||!window.VideoEncoder||!window.VideoFrame||!glProgram){
      message(unsupported);return;
    }
    // WebCodecs may exist with no H.264 encoder. Probe both layouts on the
    // first visit to this dialog. No worker or 3D surfaces are needed yet.
    $('videoTitle').textContent='Checking video support';
    const options=[...layout.options];
    support??=Promise.all(options.map(async opt=>{
      try{opt.disabled=!(await VideoEncoder.isConfigSupported(formats[opt.value])).supported}
      catch{opt.disabled=true}
    }));
    await support;
    $('videoTitle').textContent='Export video';
    const available=options.find(opt=>!opt.disabled);
    if(!available){message(unsupported);return}
    if(!options.some(opt=>opt.selected&&!opt.disabled))layout.value=available.value;
    $('videoSettings').hidden=false;
    speed.value=$('rate').value;
    details();
  }
  function complete(blob){
    dispose();
    const name=title.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'assembly';
    file=new File([blob],name+'-'+rev+'.mp4',{type:'video/mp4'});
    url=URL.createObjectURL(file);
    save.href=url;save.download=file.name;
    preview.src=url;
    $('videoSize').textContent='MP4 · '+speed.value+'× · '+(file.size/1000000).toFixed(1)+' MB';
    $('shareVideo').hidden=true;
    try{$('shareVideo').hidden=!navigator.share||!navigator.canShare?.({files:[file]})}catch{}
    show('ready');
  }
  // Give live motion first use of a shared GPU. Recheck on progress so
  // encoding returns to full speed when the reviewer stops or pauses.
  function priority(){
    worker?.postMessage({reviewing:!dialog.open&&!document.hidden&&
      (theater.playing||playback!==null||fingers.size>0)});
  }
  function startExport(){
    show('working');
    try{
      // Only fixed renderer code goes into the script. Send CAD data and
      // captions separately as data, never as JavaScript.
      const source=['review-math','review-renderer','assembly-player','assembly-movie']
        .map(id=>$(id).textContent);
      const script=URL.createObjectURL(new Blob(source,{type:'text/javascript'}));
      try{worker=new Worker(script)}finally{URL.revokeObjectURL(script)}
      const job=worker;
      worker.onerror=e=>{
        e.preventDefault();
        if(job===worker)failed(unsupported);
      };
      worker.onmessage=({data})=>{
        if(job!==worker)return;
        if(data.error)failed(data.error);
        else if(data.file){
          try{complete(data.file)}catch{failed('This browser could not save the video. Try another browser.')}
        }
        else{show('working',data.percent);priority()}
      };
      worker.postMessage({source:$('data').textContent,first,rate:Number(speed.value),
        canvasOnly:$('canvasOnly').checked,settings:formats[layout.value]});
    }catch{failed(unsupported)}
  }
  for(const opt of $('rate').options)speed.add(opt.cloneNode(true));
  layout.value=innerHeight>=innerWidth?'portrait':'landscape';
  $('canvasOnly').onchange=speed.onchange=layout.onchange=details;
  button.hidden=false;
  button.onclick=manual.onclick=()=>{
    if(!theater.active)pause();
    resume=theater.hold();
    const current=orderedSteps(scene.assembly,model)[0];
    if(!worker&&!file&&(button.dataset.state!=='failed'||first!==current.name))prepare();
    // Keep an earlier export available for saving when the reviewer has
    // switched builds. Identify which one the next export will use.
    $('newVideo').textContent=first===current.name?'Make another video':
      'Make a video for '+current.assembly.title.split(' · ')[0];
    dialog.showModal();
    priority();
  };
  $('closeVideo').onclick=()=>dialog.close();
  dialog.onclose=()=>{preview.pause();resume?.();resume=null;priority()};
  $('createVideo').onclick=startExport;
  $('cancelVideo').onclick=$('newVideo').onclick=prepare;
  $('shareVideo').onclick=async()=>{
    try{await navigator.share({files:[file]})}
    catch(e){if(e.name!=='AbortError')message('Sharing is unavailable. Use Save MP4 to keep a copy.')}
  };
  window.addEventListener('pagehide',e=>{if(!e.persisted)dispose()});
}
videoControls();
