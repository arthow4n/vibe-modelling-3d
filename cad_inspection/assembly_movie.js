// The shared renderer uses logical pixels. A separate pair of drawing
// surfaces lets the reviewer keep navigating while this worker is running.
let gl,pen,model,w,h;
const u={};
function moviePage(output,portrait,plan,depth,canvasOnly){
  const page=output.getContext('2d',{alpha:false});
  const width=output.width/2,height=output.height/2,top=canvasOnly?0:44;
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
    if(canvasOnly){
      drawWalkthrough(shot,depth,guide);
      page.fillStyle=wash;page.fillRect(0,0,w,h);
      page.drawImage(gl.canvas,0,0,w,h);
      return;
    }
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
    if(canvasOnly)return;
    page.fillStyle='#d2dfdb';page.fillRect(x,height-22,panel,4);
    page.fillStyle=green;page.fillRect(x,height-22,panel*time/plan.duration,4);
    for(const [i,t] of plan.chapters.entries()){
      const warn=plan.route[i].assembly.status!=='passed';
      page.fillStyle=warn?'#b64519':'#fbfcfa';
      page.fillRect(x+panel*t/plan.duration-2,height-24,4,8);
    }
  };
}

async function exportAssembly({source,first,settings,rate,canvasOnly}){
  if(typeof OffscreenCanvas==='undefined')throw Error(unavailable);
  const portrait=settings.width<settings.height;
  const output=new OffscreenCanvas(settings.width,settings.height);
  w=canvasOnly?settings.width/2:portrait?360:366;
  h=canvasOnly?settings.height/2:portrait?398:316;
  gl=new OffscreenCanvas(2*w,2*h).getContext('webgl2',{alpha:true,antialias:true});
  if(!gl)throw Error('Assembly video needs WebGL 2 in a worker.');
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
  const draw=moviePage(output,portrait,plan,Math.max(1,len(sub(hi,lo)))*4,canvasOnly);
  return makeMovie(settings,output,plan.duration/rate,t=>draw(t*rate));
}

movieWorker(exportAssembly);
