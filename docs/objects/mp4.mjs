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

const unavailable='This browser cannot create MP4 video here. Try a recent browser with H.264 encoding support.';
let reviewing=false;
export async function makeMovie(settings,output,seconds,draw){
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

export function movieWorker(render){
  self.onmessage=async({data})=>{
    if('reviewing' in data){reviewing=data.reviewing;return}
    try{postMessage({file:await render(data)})}
    catch(err){postMessage({error:err.message||unavailable})}
  };
}
