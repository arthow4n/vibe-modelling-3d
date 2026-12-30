// Run from the repository root with Node and sharp. Use the actual
// interactive poses. One fixed camera and one scale for the film strip.
import {readFileSync as file} from 'node:fs'
import {createRequire} from 'node:module'
import {raster} from '../../docs/objects/orbit.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {flickReview} from '../../docs/objects/flick.mjs'
const sharp=createRequire(import.meta.url)('sharp')

const data=JSON.parse(file('docs/objects/flick.json'))
const product=flickReview(data)
const folder='docs/images/flick/'

async function snap(key,parts,eye,target,span,w,h){
  const pixels=Buffer.from(raster(parts,2*w,2*h,eye,{target,span}))
  await sharp(pixels,{raw:{width:2*w,height:2*h,channels:4}})
    .flatten({background:'#f7f4ec'}).resize(w,h).webp({quality:92}).toFile(folder+key+'.webp')
}

function view(page='flick',at=0,plain=0){
  return product.pose({page,at,plain}).parts
}
for(const [i,[frame]] of data.poses.entries()){
  await snap('cad-'+frame,view('flick',i),[0,-1,.001],[13.2,0,69.2],171.6,572,540)
}
await snap('folded',view('flick',0,1),[-.55,-1,.26],[0,-1,35.8],118,940,790)
await snap('raised',view('flick',6),[-.32,-1,.16],[1,0,56],116,730,846)
await snap('hook',view('flick',8),[-.33,-1,.19],[0,0,47],124,768,718)
await snap('off',view('off'),[.94,-1,.31],[-6,0,22],91,844,584)
await snap('back',view('flick',0,1),[.26,1,.19],[1,0,36.5],117,864,668)
await snap('hip',view(),[.72,-1,.27],[29.5,0,21],54,656,538)
for(const [name,at] of [['over',1],['loose',2],['seat',0]]){
  await snap(name,view('remove',at),[.46,-1,.2],[35,0,16],61,612,408)
}
const flat=Object.entries(unpack(data.parts)).filter(([name])=>name!=='body')
  .map(([name,mesh],i)=>({mesh,color:i%2?'#ecaa52':'#d58e3a'}))
await snap('plate',flat,[.01,-.12,1],[20,54,10],95,536,640)

// Read the untracked diagnostic mesh of the trial plate without
// moving either part. Receiver to the left of the two captive solids.
const {block,stem,end}=JSON.parse(file('model/squirrel_flick/.execution/trial-parts.json'))
const split=[block,stem,end].map((mesh,i)=>({mesh,color:i?'#e0a045':'#9f5938'}))
await snap('trial',split,[.18,-.34,1],[12,36,9],104,780,584)

// Hold the actual stem still. Compare both stops and the print pose from
// the same overhead location. Darken the moving piece to show the seam.
const [u,v]=data.first
for(const at of [0,data.print[0],data.travel[0]]){
  const a=(data.print[0]-at)*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
  const points=end.points.map(([x,y,z])=>[u+(x-u)*c-(y-v)*s,v+(x-u)*s+(y-v)*c,z])
  const pair=[{mesh:stem,color:'#ecaa52'},{mesh:{points,faces:end.faces},color:'#9f5938'}]
  await snap('stop-'+at,pair,[0,-.001,1],[33.2,35.8,10],48,396,546)
}
