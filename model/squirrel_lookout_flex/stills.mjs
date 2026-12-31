// Run with Node and sharp from the repository root.
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {raster} from '../../docs/objects/orbit.mjs'
import {unpack} from '../../docs/objects/solids.mjs'
import {loadFlex} from '../../docs/objects/lookout-flex.mjs'
import {loadModel} from '../../docs/objects/use-model.mjs'
const sharp=createRequire(import.meta.url)('sharp')
const read=id=>JSON.parse(readFileSync('docs/objects/'+id+'.json'))
const product=await loadFlex(process.argv[2]||'lookout-flex',read)
const {data}=product
const folder='docs/images/'+product.variant+'/'
mkdirSync(folder,{recursive:true})

function render(parts,eye,target,span,w,h){
  const pixels=Buffer.from(raster(parts,2*w,2*h,eye,{target,span}))
  return sharp(pixels,{raw:{width:2*w,height:2*h,channels:4}})
    .flatten({background:'#f7f4ec'}).resize(w,h)
}
async function snap(key,...args){
  await render(...args).webp({quality:92}).toFile(folder+key+'.webp')
}
function view(page='flick',at=0,plain=0){
  return product.pose({page,at,plain}).parts
}
for(const [i,[frame]] of data.poses.entries()){
  await snap('cad-'+frame,view('flick',i),[0,-1,.001],[13.2,0,67],171.6,572,540)
}
await snap('folded',view('flick',0,1),[-.55,-1,.26],[4,0,34],128,940,790)
await snap('raised',view('flick',6),[-.32,-1,.16],[4,0,54],126,730,846)
await snap('hook',view('flick',8),[-.33,-1,.19],[5,0,47],132,768,718)
await snap('off',view('off'),[.94,-1,.31],[-6,0,22],91,844,584)
await snap('back',view('flick',0,1),[.26,1,.19],[5,0,35],130,864,668)
for(const [name,at] of [['open',1],['aligned',2],['loose',3]]){
  await snap(name,view('remove',at),[.47,-1,.25],[6,0,at===3?60:43],at===3?153:133,664,657)
}
await snap('entry',view('remove',2+10/data.draw),[.47,-1,.25],[6,0,49],139,664,657)
const flat=Object.entries(unpack(data.parts)).filter(([name])=>name!=='body')
  .map(([name,mesh],i)=>({mesh,color:i%2?'#ecaa52':'#d58e3a'}))
await snap('plate',flat,[.01,-.12,1],[30,55,10],95,536,640)

for(const [key,at] of [['seat',1],['align',2],['slide',2.12]]){
  const {angle,dx,dz}=product.pose({page:'remove',at})
  const [x,,z]=data.pivot
  const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="11.5 -26 24 16">
<rect x="11.5" y="-26" width="24" height="16" fill="#f7f4ec"/>
<g transform="scale(1,-1)" fill-rule="evenodd">
<path fill="#955336" d="${product.bodySlice}"/>
<path fill="#dda14c" transform="translate(${dx} ${dz}) rotate(${angle} ${x} ${z})" d="${product.tailSlice}"/>
</g></svg>\n`
  writeFileSync(folder+key+'.svg',svg)
}

const width=570,height=406
const shots=[]
for(const id of ['lookout','flick','lookout-flex']){
  const model=await loadModel(id,read)
  const {parts}=model.pose({plain:1})
  const input=await render(parts,[0,-1,.001],[5,0,35],127,width,height).png().toBuffer()
  shots.push({input,top:0,left:shots.length*width})
}
await sharp({create:{width:3*width,height,channels:3,background:'#f7f4ec'}})
  .composite(shots).webp({quality:91}).toFile(folder+'comparison.webp')

// Both current bodies share one camera and scale. The earlier tail
// comes from the immutable pre-shortening revision for comparison.
if(product.variant==='flick-flex'){
  const {execFileSync}=await import('node:child_process')
  const baseline=JSON.parse(execFileSync('git',['show','576288ca:docs/objects/lookout-flex.json'],{maxBuffer:2e6}))
  const earlier=await loadModel('lookout-flex',id=>id==='lookout-flex'?baseline:read(id))
  const current=await loadModel('lookout-flex',read)
  for(const [name,models,eye,target,span] of [
    ['bodies',[current,product],[.28,-1,.21],[4,0,35],128],
    ['shorter',[earlier,current],[Math.sin(.37965348668)*Math.cos(.29879437788),-Math.cos(.37965348668)*Math.cos(.29879437788),Math.sin(.29879437788)],[32,0,19],33]
  ]){
    const panels=[]
    for(const model of models){
      const parts=model.pose({page:'refit',at:3}).parts
      const input=await render(parts,eye,target,span,width,height).png().toBuffer()
      panels.push({input,top:0,left:panels.length*(width+4)})
    }
    await sharp({create:{width:2*width+4,height,channels:3,background:'#fff'}})
      .composite(panels).webp({quality:95}).toFile(folder+name+'.webp')
  }
}
