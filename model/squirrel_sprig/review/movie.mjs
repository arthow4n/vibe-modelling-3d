import {makeMovie,movieWorker} from '../../../docs/objects/mp4.mjs'
import {scenePixels} from '../../../docs/objects/orbit.mjs'
import {pose,atTime,steps,duration} from './model.mjs'

movieWorker(async ({model,one,contrast,rate})=>{
  const span=one?steps.find(s=>s.id===one).seconds:duration
  const output=new OffscreenCanvas(1080,720),ctx=output.getContext('2d',{alpha:false})
  const scene=new OffscreenCanvas(680,660),surface=scene.getContext('2d')
  const settings={codec:'avc1.42001f',width:1080,height:720,framerate:18,
    bitrate:4200000,latencyMode:'realtime',avc:{format:'avc'}}
  function words(text,x,y,w,line) {
    let row=''
    for(const word of text.split(' ')) {
      if(ctx.measureText(row+word).width>w){ctx.fillText(row.trim(),x,y);row='';y+=line}
      row+=word+' '
    }
    ctx.fillText(row.trim(),x,y)
    return y
  }
  return makeMovie(settings,output,span/rate+.65,seconds=>{
    const t=seconds*rate
    const {s,at}=atTime(t,one)
    ctx.fillStyle='#f8f3ec';ctx.fillRect(0,0,1080,720)
    const view=pose(model,s,at,s.slide?'wide':'three',contrast)
    surface.putImageData(scenePixels(view,680,660),0,0)
    ctx.drawImage(scene,0,30)
    ctx.textAlign='left'
    ctx.font='bold 22px sans-serif';ctx.fillStyle='#26594c'
    ctx.fillText('SPRIG     /     '+(steps.indexOf(s)+1)+' OF 5',694,89)
    ctx.fillStyle='#36271e';ctx.font='bold 39px serif'
    const y=words(s.title,694,152,352,45)
    ctx.font='24px sans-serif'
    words(s.text,694,y+54,350,34)
    ctx.fillStyle='#744626';ctx.font='21px sans-serif'
    words(s.limit,694,533,350,28)
    ctx.font='bold 19px sans-serif';ctx.fillStyle='#943e26'
    ctx.fillText('STUDY ONLY   ·   DO NOT PRINT',694,666)
    ctx.fillStyle='#236051';ctx.fillRect(0,712,1080*Math.min(1,t/span),8)
  })
})
