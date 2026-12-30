// First panel from the trial's own G-code. Next two from the same
// section as the orbiting review, cut through one of the two short ends.
import {readFileSync as file,writeFileSync as write} from 'node:fs'
import {lookoutReview,placement} from '../../docs/objects/lookout.mjs'
const source='model/squirrel_lookout/renders/paths/trial-eye.svg'
const section=JSON.parse(file(source,'utf8').match(/<metadata>(.*?)<\/metadata>/)[1])
const data=JSON.parse(file('docs/objects/lookout.json','utf8'))
const {bodySlice,tailSlice}=lookoutReview(data)
const dark='#0a584a',red='#bf2d4d',gold='#e6a543'
const fmt=n=>Number(n.toFixed(4))

function stroke(d,color=dark,width=.29){
  return '<path d="'+d+'" stroke="'+color+'" stroke-width="'+width+
    '" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
}
function save(name,description,view,content){
  const svg='<svg xmlns="http://www.w3.org/2000/svg" width="510" height="420" viewBox="'+view+
    '"><title>'+description+'</title><rect x="-20" y="-20" width="40" height="40" fill="#fbf9f2"/>'+
    '<g transform="scale(1,-1)" fill-rule="evenodd">'+content+
    '</g></svg>\n'
  write('docs/images/lookout/'+name+'.svg',svg)
}
function clean(){
  const colors={part:gold,bridge:'#0e746d',auxiliary:red}
  const bands=section.bands.map(({kind,intervals_mm,z_mm:[lo,hi]})=>intervals_mm.map(([x,end])=>
    '<rect x="'+fmt(x+section.start_mm[0])+'" y="'+fmt(lo)+'" width="'+fmt(end-x)+
    '" height="'+fmt(hi-lo)+'" fill="'+colors[kind]+'"/>').join('')).join('')
  const opening=section.bands.find(row=>row.kind==='auxiliary').intervals_mm
    .find(([a,b])=>a+section.start_mm[0]< -3.5&&b+section.start_mm[0]> -3.5)
  if(!opening)throw Error('Check the new brim before drawing')
  const arrow=stroke('M-3.5 -.2v-2m-.7 .7L-3.5 -2.2l.7 .7',red)
  save('peel','Peel the pink first-layer brim out of the slot under the round eye.',
    '-9 -11 17 14',bands+arrow)
}
function show(name,page,at,description,arrow){
  const {angle,shift}=placement(data,page,at)
  const [x,,z]=shift.map((v,i)=>fmt(v-data.pivot[i]))
  const body='<path d="'+bodySlice+'" fill="#965334"/>'
  const tail='<path d="'+tailSlice+'" fill="'+gold+'" transform="translate('+x+' '+z+
    ') rotate('+(data.arc-angle)+')"/>'
  save(name,description,'-11 -11 24.48 20.16',body+tail+stroke(arrow,dark,.48))
}
clean()
show('enter','refit',.8,'Keep the opening on the flat and slide down towards the nose.',
  'M4.5 8.5L2.7 3.8m-.6 1.6l.6 -1.6l1.5 .8')
show('sit','lift',0,'Turn the brush towards the head until it rests against the seat.',
  'M7 5Q3 8 -.3 8m1.3 1l-1.3 -1l1.3 -1')
