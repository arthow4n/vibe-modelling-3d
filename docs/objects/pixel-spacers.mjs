import {standalone} from './use-video.mjs'
import {action} from './use-sequence.mjs'
import {stock} from './solids.mjs'

const guide={
  name:'Pixel 11 Pro XL · Test one gap',notice:'Measurement only · Charging untested',
  steps:[
    action('baseline','Start bare',{page:'bare'},0,[
      [0,5,'Check stable charging for several minutes with the same centred bank. Remove it. The bank is omitted here.']
    ]),
    action('seat','Lower one 5 mm block',{page:'5'},22,[
      [0,5,'Measure the block first. Keep the screen down on a clean level surface. Leave the camera clear and the rounded corners toward USB.'],
      [0,6,'Check for rocking. Centre the bank as before. Watch for sustained charging. Stop for heat, warnings or interruptions.']
    ]),
    action('remove','Lift clear',{page:'5'},0,[
      [22,5,'Remove the bank first, then the block. Record actual thickness and stability. If 5 mm fails, stop here.']
    ])
  ]
}

export const load=standalone(import.meta.url,async()=>{
  const response=await fetch(new URL('./pixel-spacers.json',import.meta.url))
  if(!response.ok)throw Error('Missing Pixel geometry')
  const {phone,samples,y,z}=await response.json()
  const bed=stock()
  bed.block(-135,135,-135,135,-2,0)
  const plate={name:'Q2C bed',mesh:bed.finish(),color:'#455866'}
  const part=({mesh,t},shift)=>({name:t+' mm',mesh,color:'#fba648',shift})
  function pose({page,at=0}){
    if(page==='plate')return {
      parts:[plate,...samples.map(s=>part(s,s.offset))],eye:[0,-1,1.35],
      value:'Left to right · 5, 10 and 15 mm'
    }
    const parts=[{name:'Pixel reference',mesh:phone,color:'#455866'}]
    const sample=samples.find(s=>s.t===Number(page))
    if(sample)parts.push(part(sample,[0,y,z+at]))
    return {parts,eye:[.95,-.48,1.2],value:sample?sample.t+' mm block · '+at+' mm lift':'Bare phone · 0 mm'}
  }
  return {id:'pixel-spacers',guide,pose}
})
