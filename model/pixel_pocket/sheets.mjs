// Matched longitudinal cuts. USB left in the pickup study. The hinge
// stays at the left in both mechanical details. All geometry is in mm.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {scenes} from '../../docs/objects/pocket.mjs'
import {section,padMotion} from '../../docs/objects/pocket-sections.mjs'
const read=path=>fs.readFileSync(new URL(path,import.meta.url))
const scene=scenes(unpack(JSON.parse(read('../../docs/objects/pixel-pocket.json'))))
const frame=(lines,view,offset,width,height)=>{
  const paths=lines.map(({color,d})=>'<path fill="'+color+'" d="'+d+'"/>')
  const [x,y,w]=view.split(' ').map(Number)
  const id='crop'+offset
  return '<clipPath id="'+id+'"><rect width="'+width+'" height="'+height+'"/></clipPath>'+
    '<g transform="translate(0 '+offset+')" clip-path="url(#'+id+')">'+
    '<rect width="'+width+'" height="'+height+'" fill="#efeee8" stroke="none"/>'+
    '<g transform="scale('+width/w+') translate('+(-x)+' '+(-y)+')">'+
    paths.join('\n')+'</g></g>'
}
function sheet(file,w,h,title,frames){
  const content='<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+
    '" viewBox="0 0 '+w+' '+h+'" stroke="#253f43" stroke-width="0.080" stroke-linejoin="round" fill-rule="evenodd">'+
    '<title>'+title+'</title>\n'+frames.join('\n')+'\n</svg>\n'
  fs.writeFileSync(new URL(file,import.meta.url),content)
}
const core={key:'case',at:5.85,angle:0}
sheet('joint.svg',896,492,'Bearing roof and key, then the loop resting on a rigid foot',
  [1,2].map((cut,i)=>frame(section(scene(core),cut===1?9.31:14.96),'-38 -11.2 56',252*i,896,240)))
const pad=padMotion(scene)
sheet('entry.svg',836,999,'Pad approaching from the left, catching the rim and lifting it',
  [-34,-28,-16].map((y,i)=>frame(pad(y,7).lines,'-48 -20.5 64',337*i,836,325)))
for(const r of [7,9]){
  let angle=5.85
  for(let i=0;i<=300;i++){
    const {fold}=pad(-40+i/10,r)
    if(fold<angle||fold>=32)throw Error('Non-monotone motion')
    angle=fold
  }
  console.log('Radius',r,'first contact',pad(-40,r).first,'terminal fold',angle)
}
