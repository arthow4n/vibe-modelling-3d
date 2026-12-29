// A worker owns its own scene and software drawing surfaces. Sampling a
// movie never has to change the live camera, controls, mark or sketch.
import {makeMovie,movieWorker} from './mp4.mjs'
import {scenePixels} from './orbit.mjs'
import {sequence} from './use-sequence.mjs'
import {loadModel} from './use-model.mjs'

function pageFor(output,source,guide,plan,only,canvasOnly) {
  const page=output.getContext('2d',{alpha:false})
  const width=output.width/2,height=output.height/2,portrait=height>width
  const w=canvasOnly?width:portrait?360:366,h=canvasOnly?height:portrait?366:316
  const model=new OffscreenCanvas(w*2,h*2).getContext('2d')
  if(!page||!model)throw Error('This browser could not draw the video.')
  const x=portrait?20:w+20,panel=width-x-20
  const ink='#172e32',green='#006555'
  page.scale(2,2)
  function label(text,x,y,size,weight,colour,limit){
    page.font=weight+' '+size+'px system-ui, sans-serif'
    page.fillStyle=colour
    page.fillText(text,x,y,limit)
  }
  function block(text,y,size,weight,colour){
    page.font=weight+' '+size+'px system-ui, sans-serif'
    const lines=[]
    let line=''
    for(const word of text.split(' ')){
      const next=line?line+' '+word:word
      if(line&&page.measureText(next).width>panel){lines.push(line);line=word}
      else line=next
    }
    for(const value of [...lines,line]){
      label(value,x,y,size,weight,colour,panel)
      y+=size+5
    }
    return y
  }
  function paint(shot){
    const pose=source.pose(shot.state)
    model.putImageData(scenePixels(pose,2*w,2*h),0,0)
    if(canvasOnly){
      page.fillStyle='#edf0ec'
      page.fillRect(0,0,width,height)
      page.drawImage(model.canvas,0,0,w,h)
      return
    }
    page.fillStyle='#fbfcf9'
    page.fillRect(0,0,width,height)
    label(guide.name,18,28,15,700,ink,width-115)
    page.textAlign='right'
    label('CAD · In use',width-18,28,12,650,green,78)
    page.textAlign='left'
    page.fillStyle='#edf0ec'
    page.fillRect(0,44,w,h)
    page.drawImage(model.canvas,0,44,w,h)
    const top=portrait?44+h+27:88
    label(only?'IN USE':'STEP '+(shot.index+1)+' OF '+plan.steps.length,x,top,12,700,green,92)
    if(pose.value){
      page.textAlign='right'
      label(pose.value,width-20,top,12,600,green,panel-95)
      page.textAlign='left'
    }
    const y=block(shot.step.title,top+32,21,700,ink)
    const bottom=block(shot.caption,y+4,16,450,'#344e52')
    if(bottom>height-36)throw Error('These directions need more room. Try the other layout.')
    label(shot.notice,x,height-35,12,650,'#8e4019',panel)
  }
  let previous
  return time=>{
    const shot=plan.sample(time)
    if(shot.cue!==previous?.cue||shot.at!==previous.at)paint(shot)
    previous=shot
    if(canvasOnly)return
    page.fillStyle='#d2dfdb'
    page.fillRect(x,height-22,panel,4)
    page.fillStyle=green
    page.fillRect(x,height-22,panel*time/plan.duration,4)
    page.fillStyle='#fbfcf9'
    for(const t of plan.chapters.slice(1))page.fillRect(x+panel*t/plan.duration-2,height-22,4,4)
  }
}

movieWorker(async({model,guide,only,rate,settings,canvasOnly})=>{
  const source=await loadModel(model)
  const plan=sequence(guide,only)
  const output=new OffscreenCanvas(settings.width,settings.height)
  const draw=pageFor(output,source,guide,plan,only,canvasOnly)
  return makeMovie(settings,output,plan.duration/rate,t=>draw(t*rate))
})
