// Fixed side camera for the licensed film sequence and a section
// through the reference journal. Run from the repository root.
import {readFileSync,writeFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {raster} from '../../docs/objects/orbit.mjs'
import {loadFlex} from '../../docs/objects/lookout-flex.mjs'

const sharp=createRequire(import.meta.url)('sharp')
const read=id=>JSON.parse(readFileSync('docs/objects/'+id+'.json'))
const product=await loadFlex('bramble',read)
const dir='docs/images/bramble/'
async function still(file,page,at,eye,target,span,width,height){
  const {parts}=product.pose({page,at})
  const pixels=Buffer.from(raster(parts,2*width,2*height,eye,{target,span}))
  await sharp(pixels,{raw:{width:2*width,height:2*height,channels:4}}).flatten({background:'#f7f4ec'})
    .resize(width,height).webp({quality:92}).toFile(dir+file+'.webp')
}
for(const [at,[frame]] of product.data.poses.entries()){
  await still('cad-'+frame,'flick',at,[0,-1,.001],[13.2,0,67],171.6,572,540)
}
await still('raised','flick',6,[-.32,-1,.16],[4,0,54],126,730,846)
await still('hook','flick',8,[-.33,-1,.19],[5,0,47],132,768,718)
for(const [key,at] of [['open',1],['aligned',2],['entry',2+10/product.data.draw]]){
  await still(key,'remove',at,[.47,-1,.25],[6,0,at>2?49:43],at>2?139:133,664,657)
}
for(const [name,at] of [['seat',1],['align',2],['slide',2.12]]){
  const {angle,dx,dz}=product.pose({page:'remove',at})
  const [x,,z]=product.data.pivot
  writeFileSync(dir+name+'.svg',`<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="11.5 -26 24 16">
<rect x="11.5" y="-26" width="24" height="16" fill="#f7f4ec"/>
<g transform="scale(1,-1)" fill-rule="evenodd">
<path fill="#955336" d="${product.bodySlice}"/>
<path fill="#dda14c" transform="translate(${dx} ${dz}) rotate(${angle} ${x} ${z})" d="${product.tailSlice}"/>
</g></svg>\n`)
}
