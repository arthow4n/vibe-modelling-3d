// Runs only in the export worker. One silent H.264 track, identical frame
// durations and no reordered pictures. No external codec or network access.
'use strict';

// ISO base media file (MP4). The browser supplies length-prefixed samples and
// the AVCDecoderConfigurationRecord, as specified by the WebCodecs AVC
// registration. Store the index before the media so the file is seekable.
function assemblyMP4(width,height,fps,config,frames,keys){
  const u16=n=>Uint8Array.of(n>>8,n);
  const u32=n=>Uint8Array.of(n>>>24,n>>>16,n>>>8,n);
  const words=values=>{
    const data=new Uint8Array(4*values.length),view=new DataView(data.buffer);
    values.forEach((v,i)=>view.setUint32(i*4,v));
    return data;
  };
  const id=s=>new TextEncoder().encode(s);
  function atom(name,...fields){
    const len=fields.reduce((n,f)=>n+f.length,8);
    const bytes=new Uint8Array(len);
    let offset=0;
    for(const field of [u32(len),id(name),...fields]){
      bytes.set(field,offset);offset+=field.length;
    }
    return bytes;
  }
  const full=(name,flags,...fields)=>atom(name,u32(flags),...fields);
  const count=frames.length;
  const matrix=words([65536,0,0,0,65536,0,0,0,1<<30]);
  const ftyp=atom('ftyp',id('isom'),u32(512),id('isomiso2avc1mp41'));
  const mvhd=full('mvhd',0,words([0,0,fps,count,65536]),u16(256),new Uint8Array(10),
    matrix,new Uint8Array(24),u32(2));
  const tkhd=full('tkhd',7,words([0,0,1,0,count,0,0,0,0]),matrix,u32(width<<16),u32(height<<16));
  const mdhd=full('mdhd',0,words([0,0,fps,count]),u16(0x55c4),u16(0));
  const hdlr=full('hdlr',0,u32(0),id('vide'),new Uint8Array(12),id('Video\0'));
  const dinf=atom('dinf',full('dref',0,u32(1),full('url ',1)));
  const avc1=atom('avc1',new Uint8Array(6),u16(1),new Uint8Array(16),u16(width),u16(height),
    words([72<<16,72<<16,0]),u16(1),new Uint8Array(32),u16(24),u16(65535),atom('avcC',config));
  const tables=[
    full('stsd',0,u32(1),avc1),full('stts',0,words([1,count,1])),
    full('stss',0,u32(keys.length),words(keys)),full('stsc',0,words([1,1,count,1])),
    full('stsz',0,u32(0),u32(count),words(frames.map(f=>f.length)))
  ];
  // The track occupies a single contiguous chunk.
  function movie(offset){
    const stbl=atom('stbl',...tables,full('stco',0,u32(1),u32(offset)));
    const minf=atom('minf',full('vmhd',1,new Uint8Array(8)),dinf,stbl);
    return atom('moov',mvhd,atom('trak',tkhd,atom('mdia',mdhd,hdlr,minf)));
  }
  const moov=movie(ftyp.length+movie(0).length+8);
  const size=frames.reduce((n,f)=>n+f.length,8);
  return new Blob([ftyp,moov,u32(size),id('mdat'),...frames],{type:'video/mp4'});
}

const unavailable='This browser cannot create MP4 video here. Try a recent browser with H.264 encoding and WebGL 2 support.';
let reviewing=false;
async function makeMovie(settings,output,seconds,draw){
  if(typeof VideoEncoder==='undefined'||typeof VideoFrame==='undefined')throw Error(unavailable);
  const {width,height,framerate:fps}=settings;
  const stamp=i=>Math.round(i*1000000/fps);
  if(!(await VideoEncoder.isConfigSupported(settings)).supported)throw Error(unavailable);
  const count=Math.ceil(seconds*fps),frames=[],keys=[];
  let config,failed,size=0;
  const encoder=new VideoEncoder({
    error:()=>{failed=unavailable},
    output(chunk,metadata){
      if(failed)return;
      const description=metadata?.decoderConfig?.description;
      if(description){
        const bytes=new Uint8Array(description);
        if(config&&(config.length!==bytes.length||bytes.some((v,i)=>v!==config[i]))){
          failed='The video encoder changed format. Try another browser.';return;
        }
        config=bytes;
      }
      // Never publish a clip with missing frames or misplaced warnings.
      if(Math.abs(chunk.timestamp-stamp(frames.length))>1){
        failed='The encoder skipped or reordered frames. Try another browser.';return;
      }
      size+=chunk.byteLength;
      if(size>96*1024*1024){
        failed='This video exceeds the 96 MB export limit. Choose a faster speed.';return;
      }
      const data=new Uint8Array(chunk.byteLength);
      chunk.copyTo(data);
      frames.push(data);
      if(chunk.type==='key')keys.push(frames.length);
    }
  });
  try{
    encoder.configure(settings);
    let previous=-1;
    for(let i=0;i<count;i++){
      // Bound the queue even when the GPU is much faster than the encoder.
      while(encoder.encodeQueueSize>3&&!failed)await new Promise(r=>setTimeout(r,5));
      if(failed)throw Error(failed);
      const start=reviewing?performance.now():0;
      draw(i/fps);
      const frame=new VideoFrame(output,{timestamp:stamp(i),duration:stamp(i+1)-stamp(i)});
      try{encoder.encode(frame,{keyFrame:i%(fps*2)===0})}finally{frame.close()}
      const percent=Math.floor(100*i/count);
      if(percent!==previous){postMessage({percent});previous=percent}
      // When both views are drawing, give back the time spent on a frame.
      // This changes throughput only. Encoded timestamps stay on the movie clock.
      if(reviewing){
        const cost=performance.now()-start;
        if(cost>4)await new Promise(r=>setTimeout(r,Math.min(100,cost)));
      }
    }
    await encoder.flush();
    if(failed)throw Error(failed);
    if(!config?.length||frames.length!==count||keys[0]!==1)throw Error(unavailable);
    return assemblyMP4(width,height,fps,config,frames,keys);
  }finally{
    if(encoder.state!=='closed')encoder.close();
  }
}

// The shared renderer uses logical pixels. A separate pair of drawing
// surfaces lets the reviewer keep navigating while this worker is running.
let gl,pen,model,w,h;
const u={};
function moviePage(output,portrait,plan,depth){
  const page=output.getContext('2d',{alpha:false});
  const width=output.width/2,height=output.height/2,top=44;
  page.scale(2,2);
  const title=plan.route[0].assembly.title.split(' · ')[0];
  const ink='#172e32',green='#006555',alert='#963816';
  const wash=page.createRadialGradient(w*.42,top+h*.42,0,w*.42,top+h*.42,Math.max(w,h)*.8);
  wash.addColorStop(0,'#fcfcfa');wash.addColorStop(1,'#e1ece9');
  const x=portrait?20:w+20;
  const panel=width-x-20;
  const font=(size,weight)=>{page.font=weight+' '+size+'px system-ui, sans-serif'};
  function text(value,x,y,color,size,weight=500,limit=width){
    font(size,weight);page.fillStyle=color;page.fillText(value,x,y,limit);
  }
  function wrap(value,size,weight){
    font(size,weight);
    const lines=[];
    let line='';
    for(const word of value.split(/\s+/)){
      const next=line?line+' '+word:word;
      if(line&&page.measureText(next).width>panel){lines.push(line);line=word}
      else line=next;
    }
    return [...lines,line];
  }
  // Fit the whole instruction. Never clip a warning or a stop condition.
  function caption(shot,info){
    const room=height-(portrait?top+h:top)-52;
    const heading=wrap(shot.title,portrait?21:20,700);
    let size=16,body,block;
    do{
      body=wrap(shot.caption,size,400);
      block=32+heading.length*26+body.length*(size+5);
      if(block<=room)break;
    }while(--size>=11);
    if(block>room)throw Error('An instruction is too long to fit this video. Try the other layout.');
    let y=(portrait?top+h:top)+26+Math.min(portrait?10:50,(room-block)/2);
    text(info.label.toUpperCase(),x,y,info.issue?alert:green,12,700,info.flag?94:panel);
    if(info.flag){
      page.textAlign='right';
      text(info.flag,width-20,y,info.clear?green:alert,12,650,panel-92);
      page.textAlign='left';
    }
    y+=32;
    for(const line of heading){text(line,x,y,ink,portrait?21:20,700,panel);y+=26}
    for(const line of body){text(line,x,y,'#2e464a',size,400,panel);y+=size+5}
  }
  function paint(shot){
    const guide=plan.route[shot.index].assembly;
    const info=walkthroughLabels(plan,shot);
    // A standalone movie has no pause or inspection controls of its own.
    if(shot.kind==='kit'&&!guide.overview)shot.caption=guide.assumptions;
    drawWalkthrough(shot,depth,guide);
    page.fillStyle='#fbfcfa';page.fillRect(0,0,width,height);
    text(title,20,28,ink,15,700,width-138);
    page.textAlign='right';text('CAD preview',width-20,28,green,12,650);page.textAlign='left';
    page.fillStyle=wash;page.fillRect(0,top,w,h);
    page.drawImage(gl.canvas,0,top,w,h);
    page.drawImage(pen.canvas,0,top,w,h);
    if(info.detail){
      font(12,600);
      const size=page.measureText(info.detail).width+(info.color?37:24);
      const left=(w-size)/2,bottom=top+h-10;
      page.beginPath();page.roundRect(left,bottom-26,size,26,13);
      page.fillStyle='#ffffffed';page.fill();
      if(info.color){page.fillStyle=info.color;page.fillRect(left+12,bottom-17,8,8)}
      text(info.detail,left+(info.color?25:12),bottom-8.5,info.issue?alert:ink,12,600);
    }
    caption(shot,info);
  }
  // Holds reuse the same layers. Keep the composed frame on the 2D canvas
  // and advance just the progress bar, leaving the GPU free for inspection.
  let layers;
  return time=>{
    const shot=plan.sample(time);
    if(gl.isContextLost())throw Error('The 3D drawing surface was lost. Close other 3D tabs and try again.');
    if(shot.layers!==layers){paint(shot);layers=shot.layers}
    page.fillStyle='#d2dfdb';page.fillRect(x,height-22,panel,4);
    page.fillStyle=green;page.fillRect(x,height-22,panel*time/plan.duration,4);
    for(const [i,t] of plan.chapters.entries()){
      const warn=plan.route[i].assembly.status!=='passed';
      page.fillStyle=warn?'#b64519':'#fbfcfa';
      page.fillRect(x+panel*t/plan.duration-2,height-24,4,8);
    }
  };
}

async function exportAssembly({source,first,settings,rate}){
  if(typeof OffscreenCanvas==='undefined')throw Error(unavailable);
  const portrait=settings.width<settings.height;
  const output=new OffscreenCanvas(settings.width,settings.height);
  w=portrait?360:366;h=portrait?398:316;
  gl=new OffscreenCanvas(2*w,2*h).getContext('webgl2',{alpha:true,antialias:true});
  if(!gl)throw Error(unavailable);
  pen=new OffscreenCanvas(2*w,2*h).getContext('2d');
  pen.scale(2,2);
  pipeline();
  model=JSON.parse(source);
  const names=model.walkthroughs.find(row=>row[0]===first);
  const route=names.map(name=>model.scenes.find(s=>s.name===name));
  const needed=new Set();
  for(const s of route){
    for(const p of s.parts)needed.add(p.mesh);
    for(const pose of s.assembly.poses)for(const hit of pose.hits)needed.add(hit.mesh);
  }
  for(const id of needed)await unpack(model.meshes[id]);
  const [lo,hi]=box(route.flatMap(s=>bounds(s.parts,s)));
  const plan=assembleTimeline(route,model.meshes,w,h);
  const draw=moviePage(output,portrait,plan,Math.max(1,len(sub(hi,lo)))*4);
  return makeMovie(settings,output,plan.duration/rate,t=>draw(t*rate));
}

self.onmessage=async({data})=>{
  if('reviewing' in data){reviewing=data.reviewing;return}
  try{postMessage({file:await exportAssembly(data)})}
  catch(err){postMessage({error:err.message||unavailable})}
};
