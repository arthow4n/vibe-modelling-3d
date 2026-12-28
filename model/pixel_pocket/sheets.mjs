// Cut the assembled parts and posed fingertip at their true scale in mm.
import fs from 'node:fs'
import {unpack} from '../../docs/objects/solids.mjs'
import {scenes} from '../../docs/objects/pocket.mjs'
import {section,fingertip,linkage} from '../../docs/objects/pocket-sections.mjs'
const read=path=>fs.readFileSync(new URL(path,import.meta.url))
const scene=scenes(unpack(JSON.parse(read('../../docs/objects/pixel-pocket.json'))))
const frame=(lines,view,offset,width,height)=>{
  const paths=lines.map(({color,d,outline})=>'<path '+(outline?'fill-rule="nonzero" stroke="none" ':'')+'fill="'+color+'" d="'+d+'"/>')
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
const core=scene({key:'case',at:0,angle:180})
sheet('joint.svg',1000,454,'Along the PETG filament pin, then through the lifting plate and hinge',[
  frame(section(core,0,true),'-42 -3.2 84',0,1000,190),
  frame(section(core,14.45),'-42 -5.3 84',200,1000,254)])
sheet('entry.svg',824,2200,'USB on the left. The middle finger depresses the plate. Its opposite edge lifts the ring before the finger passes underneath.',
  [6,15,19,30].flatMap((at,i)=>{
    const view=scene({key:'pickup',at,variant:1})
    return [frame(fingertip(view),at===30?'-49 -22 84':'-46 -17 66',550*i,824,275),
      frame(linkage(view),at===30?'-39 -21 82':'-38 -17.5 72',550*i+277,824,263)]
  }))
