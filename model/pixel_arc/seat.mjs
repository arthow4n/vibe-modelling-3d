// Compare the actual surfaces used by the assembly player. The first rim
// is the loose print with a prescribed opening. Undo that change before
// overlaying it on the seated rim and cutting through one pair of pads.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {bands,transverse} from '../../docs/objects/sections.mjs'

const read=f=>readFileSync('docs/reviews/'+f,'utf8')
const file=read('pixel-arc.html').match(/pixel-arc-[0-9a-f]{12}\.html/)[0]
const {meshes,scenes}=JSON.parse(read(file).split('id="data">')[1].split('</script>')[0])
function section(name,loose=false){
  const scene=scenes.find(s=>s.name===(loose?'wrap':'port'))
  const ref=scene.parts.find(p=>p.name===name)
  const {data,vertices}=meshes[ref.mesh]
  const buffer=gunzipSync(Buffer.from(data,'base64'))
  const xyz=new Float32Array(buffer.buffer,buffer.byteOffset,vertices*3)
  const ids=new Uint32Array(buffer.buffer,buffer.byteOffset+xyz.byteLength,(buffer.length-xyz.byteLength)/4)
  // Assembly meshes give the same physical edge additional indices on
  // adjoining CAD faces. Join equal coordinates for the section only.
  const points=[],faces=[],seen=new Map(),vertex=[]
  for(let i=0;i<xyz.length;i+=3){
    const x=xyz[i],y=xyz[i+1],z=xyz[i+2]
    const pt=loose?[y/1.028,x/1.06,z]:[y,x,z]
    const key=pt.map(x=>Math.round(x*1e5)).join(',')
    if(!seen.has(key))seen.set(key,points.push(pt)-1)
    vertex.push(seen.get(key))
  }
  for(let i=0;i<ids.length;i+=3)faces.push([vertex[ids[i]],vertex[ids[i+1]],vertex[ids[i+2]]])
  return transverse({points,faces},-51.013)
}
const back=section('plate'),glass=section('dummy'),rim=section('sleeve'),free=section('sleeve',true)
const rotated=loops=>loops.map(loop=>loop.map(([x,z])=>[z,x]))
const side=shape=>bands(rotated(shape),1.11).at(-1)[0]
const front=shape=>bands(shape,37.63)[0][1]
assert(Math.abs(side(rim)-side(free)-.12)<.001)
assert(Math.abs(front(free)-front(rim)-.08)<.001)

function path(loops){
  return loops.map(loop=>'M'+loop.map(point=>point.map(v=>+v.toFixed(5)).join(' ')).join(' ')+'Z').join('')
}
function panel(id,x,y,w,h,cx,cz,k,detail=true){
  // All three panels have the back up. Draw the loose print last.
  const transform='translate('+(x+w/2)+' '+(y+h/2)+') scale('+k+' '+(-k)+') translate('+(-cx)+' '+(-cz)+')'
  return `<clipPath id="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="7"/></clipPath>
<g clip-path="url(#${id})">
  <g transform="${transform}">
    <use href="#seat"/>
${detail?'    <use href="#free" fill="none" stroke="#f59724" stroke-width="'+(3.2/k)+'"/>':''}
  </g>
</g>`
}

const diagram=`<svg xmlns="http://www.w3.org/2000/svg" width="780" height="528" viewBox="0 0 780 528">
<title>The right edge, 51 mm towards USB</title>
<desc>The loose TPU extends into the side of the rigid back by 0.12 mm and 0.08 mm vertically into the rounded screen edge. The solid colours show the assumed seated position.</desc>
<defs>
  <g id="seat" fill-rule="evenodd">
    <path d="${path(glass)}" fill="#b9c5cd"/>
    <path d="${path(back)}" fill="#75c5c1"/>
    <path d="${path(rim)}" fill="#334f65"/>
  </g>
  <path id="free" d="${path(free)}"/>
</defs>
<rect width="780" height="528" rx="14" fill="#f3f7f6"/>
<g font-family="DejaVu Sans,sans-serif" fill="#183641" font-size="21">
  <text x="24" y="40" font-weight="bold">Fitted edge</text>
  <path d="M398 33h38" stroke="#f59724" stroke-width="4"/>
  <text x="451" y="40">Loose TPU outline</text>
  ${panel('whole',24,64,286,428,35.35,-2.4,25,false)}
  ${panel('land',379,66,182,182,38.2,1.66,61)}
  ${panel('ramp',379,292,182,182,37.79,-8.07,102)}
  <g fill="none" stroke="#194955" stroke-width="1.8">
    <path d="M280 176 L363 160 H379 M258 424 L363 383 H379"/>
    <circle cx="238" cy="176" r="42" stroke="#fff"/>
    <circle cx="228" cy="420" r="30" stroke="#fff"/>
  </g>
  <text x="39" y="186" font-weight="bold">PETG back</text>
  <text x="39" y="302" font-weight="bold">Dummy</text>
  <text x="39" y="450">Screen</text>
  <text x="177" y="114" fill="white" font-size="18">TPU rim</text>
  <text x="586" y="123" font-weight="bold">Side pad</text>
  <text x="586" y="160">0.12 mm</text>
  <text x="586" y="189">inwards</text>
  <text x="586" y="349" font-weight="bold">Front ramp</text>
  <text x="586" y="386">0.08 mm</text>
  <text x="586" y="415">towards</text>
  <text x="586" y="444">the back</text>
</g>
</svg>\n`
writeFileSync('docs/images/arc/seat.svg',diagram)
