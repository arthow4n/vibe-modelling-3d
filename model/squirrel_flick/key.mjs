// The same section as the interactive inspection, with arrows showing
// the two independent moves. Keep one window and scale through the fit.
import {readFileSync,writeFileSync} from 'node:fs'
import {flickReview} from '../../docs/objects/flick.mjs'

const model=flickReview(JSON.parse(readFileSync('docs/objects/flick.json')))
const stroke=(d,width,colour)=>'<path d="'+d+'" stroke="'+colour+'" stroke-width="'+width+'" />'
function drawing(file,title,at,d){
  const {dx,dz}=model.pose({page:'refit',at})
  const marks=d?stroke(d,1.42,'#fff2cd')+stroke(d,.78,'#194d40'):
    '<circle cx="19.63" cy="8.2" r="2.68" stroke="#fff9e3" stroke-width=".79"/>'+
    '<circle cx="19.63" cy="8.2" r="2.68" stroke="#194d40" stroke-width=".39"/>'
  const picture=`<svg xmlns="http://www.w3.org/2000/svg" width="612" height="408" viewBox="11 -23 27 18">
<title>${title}</title>
<rect x="11" y="-23" width="27" height="18" fill="#faf7ef"/>
<g transform="scale(1,-1)" fill-rule="evenodd">
<path fill="#9f5938" stroke="#7b4024" stroke-width=".065" d="${model.bodySlice}"/>
<path fill="#ecaa52" stroke="#ae6a1e" stroke-width=".065" transform="translate(${dx} ${dz})" d="${model.tailSlice}"/>
<g fill="none" stroke-linecap="round" stroke-linejoin="round">${marks}</g>
</g>
</svg>\n`
  writeFileSync('docs/images/flick/'+file+'.svg',picture)
}
drawing('enter','Guide the toe above the sill.',.55,'M34.8 16.65H24 M26.3 14.8L24 16.65 26.3 18.5')
drawing('lower','Lower the toe 4.2 mm into the pocket.',1,'M17.34 14.2V10 M15.7 12L17.34 10 18.98 12')
drawing('catch','The toe now sits behind the lip.',2)
