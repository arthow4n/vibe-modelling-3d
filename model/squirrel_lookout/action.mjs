// One pinch, including the free hand before and after the task.
import {readFileSync} from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {grip,handle} from '../../docs/objects/lookout-hold.mjs'

const read=file=>JSON.parse(readFileSync(file))
const product='docs/objects/lookout-grip.json'
const high='docs/objects/lookout-hands.json'
const low='model/squirrel_lookout/notes/lower-table.json'
const record='model/squirrel_lookout/notes/grip.md'
const version='fe4868566073bbc22cf019b6822b7d20168adf5f'
const video='https://huggingface.co/datasets/freddie007/GigaHands/tree/0908ac4be5688d8c5c881807348e872c3e67cba9'
const hinge='https://documents.cdn.ifixit.com/pdf/ifixit/guide_181033_en.pdf#page=3'
const hold=(digit,region)=>({digit,region,palmar:4,alignment:.7,gap:.23})
const brush=(sign)=>([x,y,z],n)=>x>3&&x<11&&z>39&&z<48&&sign*y>12&&sign*n[1]<-.8
const shoulder=(sign)=>([x,y,z],n)=>x>-22&&x< -16&&z>16&&z<21&&sign*y>14&&sign*n[1]<-.8
function pads(place){return [hold('thumb',place(-1)),hold('index',place(1))]}

export function rules(data,posture){
  return {
    ...grip,label:'Brush',route:'#pinch',frame:handle(data,posture),
    actor:'Tail hand',object:'Tail',reference:unpack(data.parts).tail,
    neighbourGap:.65,travelError:.025,opposition:-.85,pads:pads(brush),
    support:{actor:'Shoulder hand',object:'Body',opposition:-.78,
      travelError:.001,pads:pads(shoulder)}
  }
}
export function exercise(action,lower=false){
  const spec=rules(read(product),read(lower?low:high))
  const tick=action(spec)
  for(let i=spec.start;i<=spec.end;i++)tick(spec.frame(i))
}

function view(name,at,frame,reference,eye=[.25,-1,.73],span=290){
  return {label:'Brush',at,eye,target:[0,0,45],span,frame,image:'grip/'+name+'.webp',reference}
}
function still(model,name){
  return 'https://github.com/arthow4n/vibe-modelling-3d/blob/'+version+'/model/'+model+
    '/notes/recordings/'+name+'.jpg'
}
const comparisons=[
  {record,source:video,rights:'CC BY-NC 4.0',views:[
    view('pinch',18,'036/003 · 007_cam1 · 55',still('sunglasses_wrap','036-3-007_cam1-55')),
    view('turn',39,'036/003 · 007_cam1 · 83',still('sunglasses_wrap','036-3-007_cam1-83'),[-.25,1,.43]),
    view('align',69,'036/012 · 009_cam1 · 48',still('dental_pods','036-12-009_cam1-48')),
    view('separate',83,'036/012 · 009_cam1 · 104',still('dental_pods','036-12-009_cam1-104'),[-.25,1,.43],382)
  ]},
  {record,source:hinge,rights:'Link only',views:[
    view('line',73,'Step 1 · second photo',hinge,[.2,-1,.3],178)
  ]}
]
export const review={
  page:'docs/reviews/lookout-grip.html',step:{degrees:4,mm:7,surface:5},
  tasks:[{actions:['Brush'],record,chosen:'Shoulders 260 mm above table',alternative:'Lower table by 80 mm'}],
  assets:[product,high,low,'model/squirrel_lookout/notes/purchase.json','model/squirrel_lookout/fit.py',
    'model/squirrel_lookout/lower.py','model/squirrel_lookout/broken-grip.mjs',
    'model/squirrel_lookout/purchase.mjs','model/squirrel_lookout/beds.json',
    'docs/objects/webxr-license.txt','docs/objects/myosim-license.txt',
    ...['sunglasses_wrap','dental_pods'].flatMap(model=>['ATTRIBUTION.md','LICENSE','sources.json']
      .map(f=>'model/'+model+'/notes/recordings/'+f))],
  comparisons,exercise
}
