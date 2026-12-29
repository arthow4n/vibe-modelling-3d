// A movement is a run of the review's own slider, in its original units.
// Each cue gives the next stop, seconds (including a short hold), directions
// and optionally a named camera. Never interpolate meshes or invent a grip
// between different actions. Cut to the next view at a deliberate rest.
export function action(id,title,view,start,cues,field='at') {
  return {id,title,view,start,cues,field}
}

export function position({page,...params}) {
  return [page,new URLSearchParams(params)]
}

export function sequence(guide,only) {
  const steps=only?guide.steps.filter(s=>s.id===only):guide.steps
  if(!steps.length)throw Error('Missing use action')
  const chapters=[],spans=[]
  let duration=0
  for(const [index,step] of steps.entries()){
    chapters.push(duration)
    let from=step.start
    for(const [to,seconds,caption,view] of step.cues){
      spans.push({step,index,from,to,caption,view,start:duration,end:duration+seconds})
      duration+=seconds
      from=to
    }
  }
  function sample(time) {
    const cue=spans.find(c=>c.end>time) || spans.at(-1)
    const {index,step,caption,from,to,start,end,view}=cue
    // Include both endpoints even in a short, fast video. Ease into and
    // out of the authored stops without changing the order of samples.
    const u=Math.max(0,Math.min(1,((time-start)/(end-start)-.12)/.73))
    // Most sliders have integer stops. A joint path can also have a
    // fixed number of native slider positions between consecutive stops.
    const scale=step.scale??1
    const at=Math.round((from+(to-from)*u*u*(3-2*u))*scale)/scale
    const state={...step.view,...view,[step.field]:at}
    return {index,step,caption,state,at,cue,notice:step.notice||guide.notice}
  }
  return {steps,chapters,duration,sample}
}
