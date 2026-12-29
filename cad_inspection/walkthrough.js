// Inlined into portable assembly reviews. A clock position determines the entire
// shot. Seeking backwards and playing forwards use exactly the same geometry.
function orderedSteps(guide,{scenes,walkthroughs}){
  const names=guide?walkthroughs.find(row=>row.includes(guide.trial_of||guide.steps[0])):walkthroughs[0];
  return names?.map(name=>scenes.find(s=>s.name===name));
}

function assembleTimeline(route,meshes,width,height,stills=false){
  const clamp=x=>Math.min(1,Math.max(0,x));
  const ease=x=>clamp(x)**2*(3-2*clamp(x));
  const mix=(a,b,t)=>add(a,sub(b,a),t);
  const rotate=(v,axis,radians)=>{
    const c=Math.cos(radians);
    return add(add(v.map(x=>x*c),cross(axis,v),Math.sin(radians)),axis,dot(axis,v)*(1-c));
  };
  // Shortest rotation between orthonormal camera bases, including a half turn.
  function orbit(a,b){
    const r=b.map(row=>a.map(v=>dot(row,v)));
    const cos=Math.min(1,Math.max(-1,(r[0][0]+r[1][1]+r[2][2]-1)/2));
    const angle=Math.acos(cos), skew=[r[2][1]-r[1][2],r[0][2]-r[2][0],r[1][0]-r[0][1]];
    let axis=skew;
    if(cos<-.9999){
      const i=[0,1,2].reduce((i,j)=>r[i][i]>r[j][j]?i:j);
      axis=r.map((v,j)=>v[i]+r[i][j]-(i===j?2*cos:0));
      if(dot(skew,axis)<0)axis=axis.map(x=>-x);
    }
    const spin=len(axis)>1e-10?unit(axis):basis[2];
    return {angle,at:t=>!t?a:t===1?b:basis.map(row=>{
      const v=rotate(row,spin,-angle*t);
      return basis.map((_,j)=>v[0]*a[0][j]+v[1]*a[1][j]+v[2]*a[2][j]);
    })};
  }
  function between(a,b){
    const pan=orbit(a.axes,b.axes);
    const relief=.28*Math.min(1,pan.angle/Math.PI);
    return {angle:pan.angle,at:t=>({
      axes:pan.at(t), center:mix(a.center,b.center,t),
      scale:a.scale*(b.scale/a.scale)**t/(1+relief*Math.sin(Math.PI*t))
    })};
  }
  // At a checkpoint the recorded CAD matrix is authoritative. In between,
  // apply the fraction of this Move about its world axis. Interpolating the
  // two end orientations would lose complete revolutions of a screw.
  function placement(a,at){
    const recorded=a.poses.find(p=>p.at===at);
    if(recorded)return a.frames[recorded.frame];
    const i=Math.floor(at),f=at-i,leg=a.moves[i],start=a.frames[a.poses.find(p=>p.at===i).frame];
    if(!leg.turn_deg)return start.map((r,j)=>[...r.slice(0,3),r[3]+f*leg.shift_mm[j]]);
    const {axis,pivot_mm:p}=leg,angle=leg.turn_deg*f*Math.PI/180;
    const columns=basis.map((_,j)=>rotate(start.map(r=>r[j]),axis,angle));
    const shift=add(add(p,rotate(sub(start.map(r=>r[3]),p),axis,angle)),leg.shift_mm,f);
    return shift.map((v,j)=>[...columns.map(c=>c[j]),v]);
  }
  const posed=(scene,at)=>{
    const a=scene.assembly,m=placement(a,at);
    return scene.parts.map(p=>a.moving.includes(p.name)?{...p,m}:p);
  };
  // Fit actual projected vertices, so a circular disk seen diagonally doesn't
  // get the empty corners of its bounding box. Used once per shot, never per tick.
  function frame(parts,axes,fill=.84,turn){
    const low=[Infinity,Infinity,Infinity],high=low.map(v=>-v);
    // At the landing, a turning point lies on a circle about the translated
    // axis. Bound that circle on screen so a swing can't leave the shot even
    // when the two end poses coincide. Limit the bound for very short arcs.
    const pivot=turn&&add(turn.pivot_mm,turn.shift_mm);
    const chord=turn&&2*Math.sin(Math.min(180,Math.abs(turn.turn_deg))*Math.PI/360);
    for(const {mesh,m} of parts){
      const v=meshes[mesh].p;
      const local=d=>m?basis.map((_,k)=>dot(d,m.map(row=>row[k]))):d;
      const offset=m?m.map(row=>row[3]):[0,0,0];
      const axis=turn&&local(turn.axis);
      const origin=turn&&local(sub(pivot,offset));
      for(let j=0;j<3;j++){
        const d=axes[j],shift=dot(d,offset),[x,y,z]=local(d);
        const tilt=turn&&dot(d,turn.axis),base=turn&&dot(d,pivot)-shift;
        const radial=turn&&Math.sqrt(Math.max(0,1-tilt*tilt));
        let lo=Infinity,hi=-Infinity;
        for(let i=0;i<v.length;i+=3){
          const n=x*v[i]+y*v[i+1]+z*v[i+2];
          if(turn){
            const u=v[i]-origin[0],b=v[i+1]-origin[1],c=v[i+2]-origin[2];
            const along=u*axis[0]+b*axis[1]+c*axis[2],mid=base+tilt*along;
            const radius=radial*Math.sqrt(Math.max(0,u*u+b*b+c*c-along*along));
            lo=Math.min(lo,Math.max(mid-radius,n-chord*radius));
            hi=Math.max(hi,Math.min(mid+radius,n+chord*radius));
            continue;
          }
          if(n<lo)lo=n;
          if(n>hi)hi=n;
        }
        low[j]=Math.min(low[j],lo+shift);
        high[j]=Math.max(high[j],hi+shift);
      }
    }
    const mid=mix(low,high,.5),span=sub(high,low);
    const center=basis.map((_,j)=>dot(mid,axes.map(row=>row[j])));
    return {axes,center,span,scale:fill*Math.min(width/Math.max(1e-6,span[0]),height/Math.max(1e-6,span[1]))};
  }
  function include(camera,target,center=target.center){
    const offset=sub(center,camera.center);
    for(const [j,size] of [width,height].entries()){
      const extent=target.span[j]+2*Math.abs(dot(offset,camera.axes[j]));
      camera.scale=Math.min(camera.scale,.9*size/extent);
    }
  }
  // Arrange loose parts around the first pair for the opening inventory.
  // These are display positions only. They fade before the first part moves.
  function layout(start,axes){
    const rest=route.at(-1).parts.filter(p=>!start.some(x=>x.name===p.name))
      .map(p=>route.find(s=>s.parts.some(item=>item.name===p.name)).parts.find(item=>item.name===p.name));
    const groups=[start,...rest.map(p=>[p])].map(parts=>({parts,...frame(parts,axes)}));
    const gap=.13*Math.max(...groups.map(g=>Math.max(...g.span)));
    let best;
    for(let n=1;n<=groups.length;n++){
      const rows=[];
      for(let i=0;i<groups.length;i+=n){
        const row=groups.slice(i,i+n);
        rows.push({row,w:row.reduce((w,g)=>w+g.span[0]+gap,-gap),h:Math.max(...row.map(g=>g.span[1]))});
      }
      const w=Math.max(...rows.map(r=>r.w)),h=rows.reduce((h,r)=>h+r.h+gap,-gap);
      const scale=.86*Math.min(width/w,height/h);
      if(!best||scale>best.scale)best={rows,scale,h};
    }
    const parts=[];
    let y=best.h/2,origin;
    for(const {row,w,h} of best.rows){
      let x=-w/2;
      for(const group of row){
        const offset=add(axes[0].map(v=>v*(x+group.span[0]/2)),axes[1],y-h/2);
        if(!origin)origin=sub(group.center,offset);
        else{
          const delta=sub(add(origin,offset),group.center);
          parts.push({...group.parts[0],m:basis.map((r,j)=>[...r,delta[j]])});
        }
        x+=group.span[0]+gap;
      }
      y-=h+gap;
    }
    return {parts,camera:{axes,center:origin,scale:best.scale}};
  }
  // Carry the view with the already built unit, even if it's the moving unit
  // in the next join. Its exact position on screen is invariant at the handoff.
  function follow(view,m){
    if(!m)return view;
    return {...view,center:transform(m,view.center),axes:view.axes.map(v=>m.map(row=>dot(v,row)))};
  }
  const clips=[],chapters=[],firstIssue=route.findIndex(s=>s.assembly.status!=='passed');
  let duration=0;
  function clip(seconds,info,render){
    clips.push({start:duration,seconds,info,render});
    duration+=seconds;
  }
  function sample(time){
    const t=Math.max(0,Math.min(duration,time));
    const c=clips.find(c=>t<c.start+c.seconds)||clips.at(-1);
    const f=clamp((t-c.start)/c.seconds);
    return {...c.info,...c.render(f)};
  }
  const layer=(parts,camera,alpha=1,slide=0)=>({parts,camera,alpha,slide});
  const still=shot=>()=>shot;
  const hold=(scene,at,camera,parts=posed(scene,at))=>still({at,layers:[layer(parts,camera)]});
  const main=route.at(-1),count=main.parts.length;
  const overview=route[0].assembly.overview;
  const intro={index:0,kind:'kit',title:stills?'Before you start':count+' loose parts',
    caption:overview||'Tap the model to pause. Choose Inspect step to check a fit.'};
  const finish={index:route.length-1,kind:'finish',title:'Target assembly',caption:main.assembly.finish_note||
      (firstIssue<0?'All sampled positions were within the stated limits. Printed fit remains untested.':
        'This view assumes the flagged step can be completed.')};
  const trouble=(a)=>{
    const peak=a.maximum_sampled_overlap;
    if(peak?.overlap_mm3&&a.poses[peak.sample].status==='failed')return a.poses[peak.sample];
    const issue=a.first_failed||a.first_inconclusive;
    return issue?a.poses[issue.sample]:null;
  };
  const problem=(p,a)=>{
    if(!p||p.status==='inconclusive')return 'Entry is uncertain. The rest assumes this step can be completed.';
    const pair=p.pairs.find(r=>r.status==='failed');
    const material=pair.overlap_mm3?readable(pair.overlap_mm3)+' mm³ overlap':'Too little clearance';
    return material+' · '+(a.fit_note||partName(pair.first)+' and '+partName(pair.second)+'. Stop if it binds.');
  };
  const plan=()=>({sample,duration,clips,chapters,firstIssue,route});
  // No WebGL: only timed stills, always at their own measured positions.
  if(stills){
    if(overview)clip(3.6,intro,still({at:0,still:route[0].assembly.poses[0].still}));
    route.forEach((s,index)=>{
      chapters.push(duration);
      const a=s.assembly;
      for(const p of a.poses.filter(p=>typeof p.still==='string')){
        const issue=p.status!=='passed';
        clip(issue?3.5:2.1,{index,kind:issue?'issue':'still',title:s.title,
          caption:issue?problem(p,a):a.cues[Math.min(Math.floor(p.at),a.moves.length-1)]||s.purpose},
          ()=>({at:p.at,still:p.still}));
      }
      if(a.forming)clip(5,{index,kind:'forming',title:'Finish in place',caption:a.forming},
        still({at:a.moves.length,still:a.poses.at(-1).still}));
    });
    clip(2.5,finish,()=>({at:main.assembly.moves.length,still:main.assembly.poses.at(-1).still}));
    return plan();
  }
  let last;
  for(const [index,s] of route.entries()){
    const a=s.assembly,n=a.moves.length,issue=trouble(a),end=posed(s,n),start=posed(s,0);
    const pick=p=>a.moving.includes(p.name);
    const wide=frame(start,s.axes),seated=frame(end,s.axes);
    // Plan both ends before recording any shots. A turn can require backing
    // out during the preceding slide to keep the pivot in view.
    const views=[wide];
    for(const [i,move] of a.moves.entries()){
      const landing=posed(s,i+1).filter(pick);
      const target=frame(landing,s.axes,n>1&&!i ? .42 : .54,move.turn_deg?move:null);
      const zoom=Math.min(target.scale/wide.scale,2.7);
      const close={axes:s.axes,scale:Math.max(wide.scale,seated.scale*.97,wide.scale*zoom),
        center:mix(seated.center,target.center,clamp((zoom-.85)/.8)*.92)};
      include(close,target);
      if(move.turn_deg)include(views[i],target,sub(target.center,move.shift_mm));
      views.push(close);
    }
    const info={index,title:s.title,caption:a.cues[0]||s.purpose};
    if(!index){
      const kit=layout(start,s.axes),push=between(kit.camera,wide);
      const opening=t=>({at:0,layers:[layer(start,push.at(t)),layer(kit.parts,push.at(t),1-ease(t*2))]});
      clip(overview?3.6:2.5,intro,still(opening(0)));
      clip(kit.parts.length?1.55:.5,{...info,kind:'setup'},t=>opening(ease(t)));
    }else{
      const names=new Set(last.parts.map(p=>p.name));
      const shared=start.filter(p=>names.has(p.name)),incoming=start.filter(p=>!names.has(p.name));
      if(shared.length){
        const pan=between(follow(last.camera,shared[0].m),wide);
        clip(1.12+pan.angle*.6,{...info,kind:'setup'},t=>{
          const cam=pan.at(ease(t));
          return {at:0,layers:[layer(shared,cam),layer(incoming,cam,ease((t-.43)/.53))]};
        });
      }else{
        // A separate subassembly is on another part of the bench. Pan between
        // views without inventing a physical trajectory from one to the other.
        const outgoing=last;
        clip(1.32,{...info,kind:'pan'},t=>{
          const q=ease(t);
          return {at:0,layers:[layer(outgoing.parts,outgoing.camera,1-ease((t-.49)*3),-q),
            layer(start,wide,ease((t-.18)*3),1-q)]};
        });
      }
    }
    chapters.push(duration);
    clip(.74,{...info,kind:'ready'},hold(s,0,wide,start));
    let view=views.at(-1);
    for(const [i,move] of a.moves.entries()){
      const leg={...info,kind:'move',move:i,caption:a.cues[i]||s.purpose};
      // Interpolate the visible width in mm with the physical translation.
      // Interpolating magnification zooms past the part on a long approach.
      const from=views[i],to=views[i+1];
      const lens=t=>({axes:s.axes,center:mix(from.center,to.center,t),
        scale:1/((1-t)/from.scale+t/to.scale)});
      const seconds=move.turn_deg?Math.max(2.5,Math.abs(move.turn_deg)/230+.7):2.85;
      const render=(at,t)=>{
        const cam=lens(at-i),parts=posed(s,at);
        const reveal=a.fade?ease((i+t)*3)*ease((n-i-t)*3):0;
        if(!reveal)return {at,layers:[layer(parts,cam)]};
        const ghost=p=>a[a.fade].includes(p.name);
        return {at,reveal,layers:[layer(parts.filter(p=>!ghost(p)),cam),
                                  layer(parts.filter(ghost),cam,1-.58*reveal)]};
      };
      if(i)clip(.39,leg,still(render(i,0)));
      if(issue&&Math.min(Math.floor(issue.at),n-1)===i){
        const dt=issue.at-i;
        if(dt)clip(Math.max(.45,seconds*dt),leg,t=>render(i+dt*ease(t),dt*t));
        const shot=lens(dt),parts=posed(s,issue.at);
        let zoomAt=shot;
        if(issue.hits.length){
          // A single join can catch at several contacts, for example on
          // both pad corners and three brake pads. Keep them all in view.
          const detail=frame(issue.hits,s.axes,issue.hits.length===1?.21:.7);
          if(detail.scale>shot.scale*1.4)zoomAt={...detail,scale:Math.min(detail.scale,shot.scale*4)};
        }
        const focus=between(shot,zoomAt);
        clip(4.1,{...info,kind:'issue',caption:problem(issue,a)},t=>{
          const cam=focus.at(ease((t-.14)*4)*ease((.97-t)*4));
          return {at:issue.at,hits:issue.hits,layers:[layer(parts,cam)]};
        });
        if(dt<1)clip(Math.max(.5,seconds*(1-dt)),leg,t=>render(issue.at+(1-dt)*ease(t),dt+(1-dt)*t));
      }else clip(seconds,leg,t=>render(i+ease(t),t));
    }
    const rest={...info,kind:'seat',caption:a.cues.at(-1)||s.purpose};
    clip(.65,rest,hold(s,n,view,end));
    // Close in on the leading tip and cut from the entry shape to the
    // checked final envelope. No heat, flow or tool motion is simulated.
    let finished=end;
    if(a.forming){
      finished=end.map(p=>pick(p)?{...p,mesh:a.formed_mesh}:p);
      const part=finished.find(pick),points=meshes[part.mesh].p;
      const lead=a.moves.at(-1).shift_mm;
      const center=frame([part],s.axes).center;
      let tip=center;
      if(len(lead)){
        const axis=unit(lead);
        let reach=0;
        for(let i=0;i<points.length;i+=3)
          reach=Math.max(reach,dot(sub(transform(part.m,points.slice(i,i+3)),center),axis));
        tip=add(center,axis,reach*.93);
      }
      const focus=between(view,{...view,center:tip,scale:view.scale*3.5});
      clip(5,{...info,kind:'forming',title:'Finish in place',caption:a.forming},t=>({
        at:n,layers:[layer(t<.47?end:finished,focus.at(ease(t*3)*ease((1-t)*3)))]
      }));
    }
    // Keep timing independent of the screen shape when the phone rotates.
    if(s!==main&&len(frame(end.filter(pick),s.axes).span)<.65*len(seated.span)){
      const pull=between(view,seated);
      clip(1.05,rest,t=>({at:n,layers:[layer(finished,pull.at(ease(t)))]}));
      view=seated;
    }
    last={camera:view,parts:finished};
  }
  const axes=main.assembly.finish_axes||main.axes.map(v=>rotate(v,main.axes[1],.44));
  const fin=frame(last.parts,axes,.8);
  const orbitOut=between(last.camera,fin);
  clip(2.45+orbitOut.angle*.6,finish,t=>({at:main.assembly.moves.length,
    layers:[layer(last.parts,orbitOut.at(ease(t)))]}));
  clip(1.4,finish,hold(main,main.assembly.moves.length,fin,last.parts));
  return plan();
}

// Render a dissolving unit at its true starting pose. A depth prepass keeps
// the far side and internal faces from accumulating opacity.
function drawWalkthrough(shot,depth,guide){
  gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.uniform4fv(u.cut,[0,0,0,0]);
  gl.uniform4fv(u.cap,[0,0,0,1]);
  const drawPart=p=>drawMesh({...p,mesh:model.meshes[p.mesh]});
  for(const {camera,parts,alpha,slide} of shot.layers){
    if(alpha<=0||!parts.length)continue;
    gl.uniformMatrix3fv(u.camera,false,matrix(camera.axes));
    gl.uniform3fv(u.center,camera.center);
    gl.uniform3f(u.scale,2*camera.scale/w,2*camera.scale/h,-1/depth);
    gl.uniform2f(u.pan,slide*2,0);
    if(alpha>=1){parts.forEach(drawPart);continue}
    gl.colorMask(false,false,false,false);parts.forEach(drawPart);
    gl.colorMask(true,true,true,true);
    gl.enable(gl.BLEND);gl.blendColor(0,0,0,alpha);
    gl.blendFunc(gl.CONSTANT_ALPHA,gl.ONE_MINUS_CONSTANT_ALPHA);
    gl.depthFunc(gl.EQUAL);parts.forEach(drawPart);
    gl.depthFunc(gl.LESS);gl.disable(gl.BLEND);
  }
  pen.clearRect(0,0,w,h);
  const leg=guide.moves[shot.move];
  if(leg?.turn_deg){
    const c=shot.layers[0].camera,fraction=shot.at-shot.move;
    const part=shot.layers.flatMap(layer=>layer.parts).find(p=>p.name===guide.moving[0]);
    const project=p=>{
      const v=sub(p,c.center);
      return [w/2+dot(v,c.axes[0])*c.scale,h/2-dot(v,c.axes[1])*c.scale];
    };
    pen.save();pen.globalAlpha=Math.min(1,12*fraction,12*(1-fraction));
    directionArrow({leg,fraction},{...part,mesh:model.meshes[part.mesh]},c.axes,c.scale,project);
    pen.restore();
  }
  if(!shot.hits?.length)return;
  gl.clear(gl.DEPTH_BUFFER_BIT);gl.uniform1i(u.hit,1);
  shot.hits.forEach(drawPart);gl.uniform1i(u.hit,0);
  const c=shot.layers[0].camera;
  for(const {mesh} of shot.hits){
    const {low,high}=model.meshes[mesh],r=len(sub(high,low))*c.scale/2;
    if(r>42)continue;
    const v=sub(add(low,high).map(n=>n/2),c.center);
    pen.beginPath();pen.arc(w/2+dot(v,c.axes[0])*c.scale,h/2-dot(v,c.axes[1])*c.scale,Math.max(11,r+5),0,2*Math.PI);
    pen.lineWidth=5;pen.strokeStyle='#fffd';pen.stroke();
    pen.lineWidth=2;pen.strokeStyle='#ba3816';pen.stroke();
  }
}

// Keep the warning, step number and travel identical on screen and in a file.
function walkthroughLabels(plan,shot){
  const {route,firstIssue:first}=plan,s=route[shot.index],a=s.assembly;
  const issue=shot.kind==='issue',intro=shot.kind==='kit',end=shot.kind==='finish';
  const label=intro?'CAD preview · '+route.length+(route.length===1?' step':' steps'):
    end?'Final view':'Step '+(shot.index+1)+' of '+route.length;
  const assumed=route.slice(0,shot.index+Number(end)).flatMap((step,i)=>step.assembly.status==='passed'?[]:[i+1]);
  const warning=!intro&&!end&&a.status!=='passed'?(a.status==='failed'?'Rigid check failed':'Entry uncertain'):
    assumed.length>1?'Assumes steps '+assumed.join(', ')+' fit':assumed.length?'Assumes step '+(first+1)+' fits':'';
  const leg=a.moves[shot.move],left=leg?1-(shot.at-shot.move):0;
  const motion=leg?.turn_deg?Math.round(Math.abs(leg.turn_deg)*left)+'°':
    leg?(len(leg.shift_mm)*left).toFixed(1)+' mm':'';
  const detail=shot.still?'CAD stills · 3 positions per step':
    issue?(shot.hits?.length?'Red marks the overlap':'Check this fit'):
    leg?(shot.reveal>.15?'See inside · ':'')+motion+' to go':'';
  return {label,flag:warning||(end?'Sampled checks passed':''),clear:end&&first<0,
    issue,detail,color:leg&&s.parts.find(p=>p.name===a.moving[0]).color};
}

function assemblyPlayer(){
  const main=document.querySelector('main'),rail=$('rail'),range=$('timeline');
  const clock=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0');
  const set=(node,text)=>{if(node.textContent!==text)node.textContent=text};
  let active=false,route,plan,depth,shot,time=0,stamp,request=null,previousStill=null;
  let density=Infinity,slow=0;
  // Reduce only the live WebGL drawing buffer on a struggling device. Labels,
  // callouts, paused frames and manual inspections retain their full resolution.
  function resolution(ratio){
    if(drawing)return false;
    const width=Math.round(w*ratio),height=Math.round(h*ratio);
    if(canvas.width===width&&canvas.height===height)return false;
    canvas.width=width;canvas.height=height;
    gl.viewport(0,0,width,height);
    return true;
  }
  function paint(){
    if(!active)return;
    const next=plan.sample(time),s=route[next.index],a=s.assembly;
    const {label,flag,clear,issue,detail,color}=walkthroughLabels(plan,next);
    if(shot?.index!==next.index||shot?.kind!==next.kind||shot?.caption!==next.caption){
      set($('tourLabel'),label);set($('tourFlag'),flag);
      $('tourFlag').dataset.clear=clear;
      set($('tourHeading'),next.title);set($('tourCopy'),next.caption);
      $('tourCaption').dataset.problem=issue;
      $('tourCaption').scrollTop=0;
    }
    const changed=shot?.layers!==next.layers;
    shot=next;
    const lens=$('lens');
    if(drawing){
      if(previousStill!==shot.still){
        $('drawing').src='data:image/png;base64,'+shot.still;
        $('drawing').alt=shot.title;
        previousStill=shot.still;
      }
    }else if(changed)drawWalkthrough(shot,depth,a);
    lens.hidden=!detail;
    if(!lens.hidden){
      const swatch=lens.firstElementChild;
      swatch.hidden=!color;
      if(color)swatch.style.background=color;
      set(lens.lastElementChild,detail);
    }
    range.value=time;
    rail.style.setProperty('--elapsed',100*time/plan.duration+'%');
    const current=clock(time),total=clock(plan.duration);
    set($('tourClock'),current+' / '+total);
    range.setAttribute('aria-valuetext',label+', '+current+' of '+total);
    $('prevStep').disabled=time===0;
    $('nextStep').disabled=time>=plan.duration;
  }
  function fitScreen(){
    plan=assembleTimeline(route,model.meshes,w,h,drawing);
    if(request!==null)resolution(Math.min(dpr,density));
    range.max=plan.duration;
    rail.replaceChildren();
    plan.chapters.forEach((start,i)=>{
      const tick=document.createElement('i');
      tick.style.left=100*start/plan.duration+'%';
      tick.dataset.alert=route[i].assembly.status!=='passed';
      rail.append(tick);
    });
    paint();
  }
  function controls(){
    const playing=request!==null;
    const action=playing?'Pause':time>=plan.duration?'Replay':'Play';
    $('runTour').setAttribute('aria-label',action);
    $('tourStage').setAttribute('aria-label',action+' walkthrough');
    $('runSymbol').setAttribute('d',playing?'M5 4h5v16H5zM14 4h5v16h-5z':'M6 3.5 21 12 6 20.5z');
  }
  function stop(){
    if(request!==null)cancelAnimationFrame(request);
    request=null;
    if(active){
      if(resolution(dpr))drawWalkthrough(shot,depth,route[shot.index].assembly);
      controls();
    }
  }
  function tick(now){
    if(!active||request===null)return;
    // Do not skip entire moves on a busy GPU or when returning from another tab.
    const dt=Math.max(0,now-stamp);
    if(!drawing){
      slow=dt>40?slow+1:Math.max(0,slow-1);
      if(slow>=5){
        const floor=Math.min(1,Math.sqrt(300000/(w*h)));
        density=Math.max(floor,Math.min(dpr,density)*.73);
        if(resolution(density))shot=null;
        slow=0;
      }
    }
    time=Math.min(plan.duration,time+Math.min(160,dt)/1000*Number($('rate').value));
    stamp=now;paint();
    if(time>=plan.duration)stop();
    else request=requestAnimationFrame(tick);
  }
  function toggle(){
    if(request!==null)return stop();
    if(time>=plan.duration){time=0;paint()}
    if(resolution(Math.min(dpr,density)))drawWalkthrough(shot,depth,route[shot.index].assembly);
    stamp=performance.now();request=requestAnimationFrame(tick);controls();
  }
  function seek(t){
    // A native range can round its maximum down when converting to text.
    time=t>=plan.duration-1e-6?plan.duration:Math.max(0,t);
    paint();
    if(time===plan.duration)stop();
    else controls();
  }
  function skip(direction){
    if(direction>0)seek(plan.chapters.find(t=>t>time+.05)??plan.duration);
    else seek(plan.chapters.findLast(t=>t<time-1)??0);
  }
  function offer(a){
    const ordered=orderedSteps(a,model);
    $('playAll').hidden=!ordered;
    $('manualVideo').hidden=!ordered;
    $('playAll').textContent=ordered&&route?.[0]===ordered[0]&&time>0&&time<plan.duration?'Resume all':'Play all';
  }
  function start(link=false,position=null){
    const ordered=orderedSteps(scene?.assembly,model);
    if(!ordered)return false;
    pause();
    if(link||route?.[0]!==ordered[0]||time>=plan.duration)time=0;
    route=ordered;
    if(!drawing){
      const [lo,hi]=box(route.flatMap(s=>bounds(s.parts,s)));
      depth=Math.max(1,len(sub(hi,lo)))*4;
    }
    $('finish').checked=false;
    set($('tourName'),route[0].assembly.title.split(' · ')[0]);
    $('cinema').hidden=false;main.classList.add('watching');active=true;
    if(drawing)fitScreen();else resize();
    controls();
    if(position!==null){
      if(!position.trim()||!Number.isFinite(+position)||+position<0||+position>plan.duration+1e-6){
        close();resize();return false;
      }
      seek(+position);
    }else if(!link||!matchMedia('(prefers-reduced-motion: reduce)').matches)toggle();
    if(!link)$('runTour').focus({preventScroll:true});
    return true;
  }
  function close(){
    stop();active=false;
    main.classList.remove('watching');$('cinema').hidden=$('lens').hidden=true;
    shot=previousStill=null;
  }
  function inspect(){
    const s=route[shot.index],a=s.assembly,at=shot.at;
    close();resetView();selectScene(groupFor(s.name));
    const poses=poseNumbers(a);
    const i=poses.findIndex(p=>p.at>=at);
    let frame=poses[i].frame;
    if(!drawing&&i&&poses[i].at>at){
      const left=poses[i-1],right=poses[i];
      frame=Math.round(left.frame+(right.frame-left.frame)*(at-left.at)/(right.at-left.at));
    }
    showFrame(frame);
    document.querySelector('aside').scrollTop=0;window.scrollTo(0,0);
    $('playAll').focus({preventScroll:true});
  }
  $('playAll').onclick=()=>start();
  $('runTour').onclick=$('tourStage').onclick=toggle;
  $('prevStep').onclick=()=>skip(-1);
  $('nextStep').onclick=()=>skip(1);
  $('inspectStep').onclick=inspect;
  range.oninput=()=>seek(Number(range.value));
  let resume=false;
  range.onpointerdown=()=>{resume=request!==null;stop()};
  range.onpointerup=range.onpointercancel=()=>{
    if(resume&&active&&time<plan.duration&&request===null)toggle();
    resume=false;
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
  document.addEventListener('keydown',e=>{
    if(!active||document.querySelector('dialog[open]')||e.altKey||e.ctrlKey||e.metaKey||e.target.tagName==='SELECT')return;
    if(e.key==='Escape')inspect();
    else if(e.code==='Space'&&e.target.tagName!=='BUTTON')toggle();
    else if(e.key==='ArrowRight'&&e.target!==range)skip(1);
    else if(e.key==='ArrowLeft'&&e.target!==range)skip(-1);
    else return;
    e.preventDefault();
  });
  function hold(){
    if(request===null)return;
    const current=route;
    stop();
    return ()=>{if(active&&route===current&&request===null&&!document.hidden)toggle()};
  }
  // Recreate a paused shot using the sketch author's viewport. Only the
  // route and clock position go in the link, never arbitrary mesh data.
  function freeze(width,height){
    stop();
    const saved=width===w&&height===h?plan:assembleTimeline(route,model.meshes,width,height);
    const snap=saved.sample(time);
    return {first:route[0].name,time,depth,shot:snap,scene:route[snap.index],labels:walkthroughLabels(saved,snap)};
  }
  return {get active(){return active},get playing(){return request!==null},start,offer,hold,freeze,resize:fitScreen,reset(){
    if(active)close();
    route=plan=null;time=0;density=Infinity;slow=0;
  }};
}
