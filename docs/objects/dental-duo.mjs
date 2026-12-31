// The same CAD, contacts and stops drive manual inspection and both videos.
// Rigid bodies follow placements. Only the named spring regions have an
// imposed displacement. This is a geometric illustration, not a force solve.
import {unpack} from './solids.mjs'
import {action} from './use-sequence.mjs'

const interval=(t,a,b)=>Math.max(0,Math.min(1,(t-a)/(b-a)))
const plus=(p,q)=>p.map((x,i)=>x+q[i])
const still=[0,0,0]
const colours={
  handle:'#e6edec',button:'#275c69',neck:'#dce3e1',head:'#d6e0e0',bristles:'#2c8194',
  shaft:'#8cc8d8',block:'#5b92b4',short:'#eace94',large:'#eace94',
  paste:'#f4e8d2',cap:'#325065',spacer:'#dbad70',pin_left:'#ddaf71',pin_right:'#ddaf71'
}
const finishes={cove:['#25665f','#91c6bb'],rail:['#9b503f','#e99b72']}
const camera={angle:[.41,-1,.86],side:[.001,-1,.04],end:[1,-.002,.04],top:[0,-.002,1],
  back:[-.42,1,.71],catch:[.17,-1,.22],seat:[1,-.40,.56]}
const contents=['handle','button','neck','head','bristles','paste','cap']

function guide(page){
  const cove=page==='cove',view={page,v:page}
  const move=(id,title,start,cues)=>action(id,title,view,start,cues)
  return {name:(cove?'Cove':'Rail')+' · Unpack and put away',
    notice:'Unprinted · Flex shown by assumption',steps:[
    move('release','Free the catch',0,[
      [10,4,cove?'Support the base from below. Press the small front button with your left thumb.':
        'Set the tray down. Hold the end loop on the right. Press the side button with your left thumb.',{look:'catch'}],
      [24,4,cove?'Lift at the ledge on the right. Ease your thumb off after the first degree. The rim must keep the spring in.':
        'Slide the cover left. Ease off after 2 mm. The wall must hold the button in for the remaining 28 mm.']
    ]),
    move('open',cove?'Lay the lid flat':'Lift the cover away',24,[
      [38,4,cove?'Support the hinge and keep hold of the lid as you set the base down. The change of grip is omitted.':
        'Take the cover in both hands and lift. The button must clear the lower rim. The hand change is omitted.'],
      [68,4,cove?'Guide the lid onto the counter behind the brush. Keep fingers clear of the hinge.':
        'Park the cover behind the tray with its rim down. Keep the end loop accessible.']
    ]),
    move('paste','Take the toothpaste',68,[
      [82,3.8,'Hold the tray and lift the cap end first. Keep the open spacer against its stop.'],
      [98,3.5,'Put the tube in front of the tray. Its space gives your thumb room beside the handle.']
    ]),
    move('brush','Lift the whole brush',98,[
      [106,3.6,'Brace the base. Grip between the two seats. The jaws have to spread and recover. Stop if they bind.',{look:'seat'}],
      [118,3.5,'Lift straight up. Keep the head attached and fingers off the power button.'],
      [132,3.5,'Set the brush down with bristles up. Brushing and washing are omitted. Let every piece dry.']
    ]),
    move('seat','Return the dry brush',132,[
      [146,3.5,'Lift the dry handle. Bring it above both V seats, head towards the vents.'],
      [158,3.6,'Check the neck between the two shoulder stops. Keep the power button up.'],
      [166,3.5,'Press the handle into both seats. It must stay captured without pressure on the head.',{look:'seat'}]
    ]),
    move('tube','Replace the tube',166,[
      [182,3.7,'Cap the tube. For this 160 mm length, keep the removable spacer at the right stop.'],
      [196,3.5,'Lower the tube beside the brush. Check that the seal lies inside the wall.']
    ]),
    move('close',cove?'Fold the lid down':'Refit the cover',196,[
      [226,4,cove?'Hold the tray down and raise the lid from behind. Keep fingers out of the hinge.':
        'Lift the cover with both hands. Centre it above the tray, offset 30 mm left.'],
      [240,4,cove?'Lower the lid. Its edge needs to push the sloping nose of the button inward.':
        'Lower the cover past the spring. All six tracks must be staggered. Check both edges.'],
      [254,4,cove?'Bring the two rims together without squeezing the tube.':
        'Hold the end loop. Slide the cover right until the side window meets the button.'],
      [264,4,'Check that the button returns. Gently try both ends without pressing. Stop if a corner opens.']
    ])
  ]}
}

// Build local vertex masks from the actual integrated tray. The gap around
// each spring matters. In particular, keep the adjacent front wall still.
function region(mesh,page){
  const cove=page==='cove',arms=[],spring=[]
  mesh.points.forEach(([x,y,z],i)=>{
    if(z<=2.2)return
    if(Math.min(Math.abs(x+103),Math.abs(x+46))<=4.51&&
       Math.abs(y-31.6)>12&&Math.abs(y-31.6)<17)
      arms.push([i,Math.sign(y-31.6)*bend(z,30.25)])
    if(Math.abs(x-(cove?-12:47))>9.91)return
    if(cove ? (y>=-53.86||z>25)&&y<=-51.44 : (y>=-54.36||z>20)&&y<=-52.74)
      spring.push([i,bend(z,cove?31.95:25)])
  })
  if(!arms.length||!spring.length)throw Error('Missing a travel case spring')
  return {arms,spring}
}

function bend(z,height){
  const t=(z-2.2)/(height-2.2)
  return t<=1?t*t*(3-t)/2:1+1.5*(t-1)
}

function flex(mesh,masks,press,spread){
  if(!press&&!spread)return mesh
  const points=mesh.points.slice()
  for(const [region,travel] of [[masks.spring,press],[masks.arms,spread]]){
    if(!travel)continue
    for(const [i,weight] of region){
      const [x,y,z]=points[i]
      points[i]=[x,y+weight*travel,z]
    }
  }
  return {points,faces:mesh.faces}
}

export function travel(page,at){
  // Read backwards for the return so every handoff has the same end pose.
  const t=Math.min(at,264-at),cove=page==='cove'
  const start=interval(t,10,24),clear=interval(t,24,38)
  const open=interval(t,38,61),park=interval(t,57,68)
  const press=1.95*interval(t,0,10)*(1-interval(t,cove?24:31,cove?27:34))
  const degrees=7*start+48*clear+125*open
  const cover=cove?still:[-30*start,132*interval(t,38,57),62*clear-73.8*park]
  const paste=[0,-74*interval(t,82,92),59*interval(t,68,82)-61.2*interval(t,92,98)]
  const lift=12*interval(t,98,106)+53*interval(t,106,118)
  const brush=[0,-176*interval(t,118,127),lift-76.7*interval(t,127,132)]
  return {t,press,lift,cover,brush,paste,degrees}
}

function rotateLid(mesh,angle){
  if(!angle)return mesh
  const a=angle*Math.PI/180,c=Math.cos(a),s=Math.sin(a)
  return {faces:mesh.faces,points:mesh.points.map(([x,y,z])=>
    [x,60.9+(y-60.9)*c+(z-25)*s,25-(y-60.9)*s+(z-25)*c])}
}

function measure(page,{t,press,brush,paste,cover,degrees}){
  if(!t)return 'Packed'
  if(t<=10)return press.toFixed(2)+' mm latch bend'
  if(t<68){
    if(page==='cove')return Math.round(degrees)+'° open'
    if(t<=24)return Math.round(-cover[0])+' mm slide'
    if(t<38)return Math.round(cover[2])+' mm lift'
    return 'Park cover'
  }
  if(t===68)return 'Open'
  if(t<=82)return Math.round(paste[2])+' mm lift'
  if(t<98)return 'Move tube'
  if(t<=118)return (+brush[2].toFixed(1))+' mm lift'
  return t===132?'Both out':'Move brush'
}

export function duo(data){
  const lib=unpack(data.meshes)
  const masks=Object.fromEntries(['cove','rail'].map(p=>[p,region(lib[p+'_tray'],p)]))
  function scene(page,at,plain,gauge){
    const cove=page==='cove',motion=travel(page,at)
    const {press,lift,cover,paste,brush,degrees}=motion
    const spread=data.spread[Math.round(lift*4)]??0
    const keys=['tray','lid','spacer',...(cove?['pin_left','pin_right']:[]),...contents]
    // The gauge sits below the throat. Reaching this seat through the
    // resting jaws requires spreading them, as disclosed beside this view.
    if(gauge){
      keys.splice(keys.indexOf('handle'),contents.length,'shaft','block',gauge)
      if(gauge==='large')keys.splice(keys.indexOf('spacer'),1)
    }
    const parts=keys.map(name=>{
      const raw=lib[page+'_'+name]||lib[name]
      const mesh=name==='tray'?flex(raw,masks[page],press,spread):
        cove&&name==='lid'?rotateLid(raw,degrees):raw
      const color=plain?'#b8c5c0':colours[name]||finishes[page][name==='lid'?1:0]
      const shift=name==='lid'?cover:['paste','cap'].includes(name)?paste:contents.includes(name)?brush:still
      return {name,mesh,color,shift}
    })
    return {parts,motion}
  }
  function pose({page,at=0,look='angle',plain=false,gauge}){
    if(gauge&&(at!==68||!['short','large'].includes(gauge)))throw Error('Use an open tray for the box check')
    if(page==='compare'){
      const {parts:top}=scene('cove',at,plain,gauge),{parts:bottom}=scene('rail',at,plain,gauge)
      const gap=146+123*interval(Math.min(at,264-at),10,68)+97*interval(Math.min(at,264-at),68,132)
      const stack=look==='side'||look==='end'?[0,0,gap*.70]:[0,gap,0]
      const offset=(items,key,scale)=>items.map(p=>({...p,name:key+' '+p.name,
        shift:plus(p.shift,stack.map(x=>scale*x))}))
      return {parts:[...offset(top,'Cove',.5),...offset(bottom,'Rail',-.5)],
        eye:look==='angle'?[.20,-.61,1]:camera[look],zoom:.94,value:measure('cove',travel('cove',at))}
    }
    const {parts,motion}=scene(page,at,plain,gauge)
    const focus=look==='catch'?{target:[page==='cove'?-5:47,-52,28],span:132,aspect:1.55}:
      look==='seat'?{target:[-76,29,25],span:112,aspect:1.55}:undefined
    return {parts,eye:camera[look]||camera.angle,focus,value:measure(page,motion)}
  }
  return {id:'dental-duo',pose,guide:{cove:guide('cove'),rail:guide('rail')}}
}

// One mesh fetch for the comparison page. Each worker loads its own
// single product walkthrough and uses these same placements.
let shared
async function readCases(){
  const response=await fetch(new URL('./dental-duo.json',import.meta.url))
  if(!response.ok)throw Error('Travel case mesh unavailable.')
  return duo(await response.json())
}
export async function caseGuide(which){
  const scene=await (shared??=readCases())
  if(!Object.hasOwn(scene.guide,which))throw Error('Unknown travel case')
  return {id:'dental-'+which,pose:scene.pose,guide:scene.guide[which]}
}
