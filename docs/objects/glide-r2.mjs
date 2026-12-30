// Coordinates in mm from rear glass. +Y camera, +Z out, USB towards viewer.
// Use the existing case, frame of reference and original printed comparison.
// The new data contains just the members that changed and the unformed key.
import {oval,unpack} from './solids.mjs'
import {transverse} from './sections.mjs'

const scale=Math.PI/180
const pivot=-2.4,height=3.04,centre=-19.2
const map=(mesh,fn)=>({points:mesh.points.map(fn),faces:mesh.faces})
const shifted=(mesh,x,y,z)=>map(mesh,([a,b,c])=>[a+x,b+y,c+z])
const names={hub:'Carrier',axle:'2 × 40 mm steel axle',ring:'R2 hoop',keeper:'End keeper',
  shell:'Original shell',guard:'Camera guard',shield:'Shield',rest:'Rest',phone:'Size reference'}
const colours={hub:'#247778',axle:'#e6872d',ring:'#bddc9b',keeper:'#bd355f',shell:'#405969',
  guard:'#5c8183',shield:'#619294',rest:'#508080',phone:'#92a0a5'}
const item=(key,mesh,plain)=>({key,mesh,name:names[key],color:plain&&key!=='phone'?colours.shell:colours[key],
  kind:key==='axle'?'hardware':key==='phone'?'reference':'print'})

// Tangency to the two 3:4 ramps until the slot ends. See hoops.travel.
export function slide(fold){
  if(fold>=17.032589158515663)return 3.6
  const c=Math.cos(fold*scale),s=Math.sin(fold*scale)
  return 9.35*(c-1)+1.02*s+(9.35*s-1.02*(c-1))/.75
}
function pose(mesh,key,fold,travel,angle,dx=0){
  const c=Math.cos(fold*scale),s=Math.sin(fold*scale)
  const t=Math.cos(angle*scale),q=Math.sin(angle*scale)
  return map(mesh,([x,y,z])=>{
    if(key==='ring'){
      const u=y-pivot,v=z-height
      y=pivot+c*u+s*v+travel
      z=height-s*u+c*v
    }
    if(key==='axle'){x+=dx;y+=travel}
    return [t*x-q*y,centre+q*x+t*y,z]
  })
}

export const fit=[
  ['Hoop','Ramps towards USB. Lower the upright R2 hoop at the near end of the slots.'],
  ['Pin','Feed the smooth 2 × 40 mm stainless dowel from the right, into the blind pocket on the left.'],
  ['Keeper','From the back, push both straight posts through. Hold the keeper seated and dry cycle the hoop.'],
  ['Flat','Support the keeper off the case. Fold the hoop flat. An upright hoop can touch the hot tool.'],
  ['Stake','Practise first. Form two recessed heads separately. The purple tip shows clearance at the end of one stroke.'],
  ['Cool','Let both heads cool. Check for movement, cracks and binding before mounting the upright hoop.']
]

export function glideReview(release,family,reference){
  const r2=unpack(release)
  const {glide_shell:shell,glide_rest:rest,bow_shield:shield,
    glide_ring:ring,glide_axle:axle,glide_hub:hub}=unpack(family)
  const f=unpack(reference)
  const fixed={phone:shifted(f.phone,0,0,3.4),guard:shifted(f.guard,0,0,3.4),shell,shield,rest}
  const pinCheck={ring,axle,hub}
  function build({page='lift',at=0,detail=false,plain=false}){
    const test=page==='walk',key=page==='fit',turn=page==='turn',disc=page==='mount'
    const fold=key?(at===3||at===4?0:90):disc||test?0:turn?95:at
    const travel=key?0:slide(fold)
    const angle=turn||disc?at:0
    const u=test?Math.max(-.25,Math.min(.25,at)):key&&at===1?20:0
    const parts=[]
    if(!test&&!key)for(const [k,m] of Object.entries(fixed))parts.push(item(k,m,plain))
    function unit(data,old=false){
      for(const k of ['hub','ring','axle','keeper']){
        if(old&&k==='keeper'||key&&(k==='keeper'&&at<2||k==='axle'&&at===0))continue
        const src=key&&k==='keeper'&&at<4?r2.unformed:data[k]
        const part=item(k,pose(src,k,fold,travel,angle,old?at:u),plain)
        if(old){
          part.name=k==='axle'?'Rejected filament pin':'R1 '+(k==='ring'?'hoop':'carrier')
          part.color=plain?part.color:k==='axle'?'#d85c25':k==='hub'?'#607880':'#d5d9bb'
        }
        if(test)part.shift=[0,old?31:-31,0]
        if(key&&k==='keeper'&&at===2)part.shift=[0,0,-10]
        if(key&&k==='ring'&&at===0)part.shift=[0,0,10]
        parts.push(part)
      }
    }
    if(test)unit(pinCheck,true)
    unit(r2)
    if(key&&at===4){
      const row=(z,r)=>[z,18.85,centre-7,r,r]
      parts.push({name:'Tip clearance gauge',kind:'reference',color:'#958cb3',
        mesh:oval(2,[row(5.87,1.225),row(11.9,1.225),row(11.9,4),row(42,4)],64)})
    }
    if(disc)parts.push({name:'56 mm seating gauge',kind:'reference',color:'#d2a15d',
      mesh:oval(2,[[6.1,0,0,28,28],[11.1,0,0,28,28]],128)})
    const eye=test?[.01,-.12,1]:key&&at===2?[1,.5,-.65]:key&&at>=3?[.65,-.45,.53]:
      key?[.30,-.85,.78]:disc?[.84,-.14,.36]:detail?[.54,-1,.71]:[.46,-.78,1.22]
    const focus=(target,span,aspect=1.08)=>({target,span,aspect})
    const frame=test?focus([0,centre-3,3],133,1):key?
      at<2?focus([at*6,centre-8,14],at?102:91):
      focus([16,centre-2,at===2?0:7],at===5?80:47):
      detail?focus([0,centre-7,11],86):focus([0,0,2],187)
    const value=test?at.toFixed(2)+' mm requested':key?fit[at][0]:
      disc||turn?angle+'° swivel':fold+'° · '+travel.toFixed(2)+' mm slide'
    return {parts,eye,focus:frame,alt:'Glide R2 · '+value,value,travel,angle,fold}
  }
  return {id:'glide-r2',pose:build}
}

// Two exact cuts through the displayed mesh. Carry the cutting planes
// with the swivel. Shifted exploded views use their own stage captions.
export function sections({parts,angle,travel}){
  const c=Math.cos(angle*scale),s=Math.sin(angle*scale)
  const axis=[],posts=[]
  const path=loops=>loops.map(loop=>'M'+loop.map(([x,z])=>+x.toFixed(3)+' '+(-z).toFixed(3)).join('L')+'Z').join(' ')
  for(const {mesh,key} of parts){
    if(!['hub','axle','ring','keeper'].includes(key))continue
    const local=map(mesh,([x,y,z])=>[c*x+s*(y-centre),c*(y-centre)-s*x,z])
    const across=map(local,([x,y,z])=>[y,x,z])
    axis.push([colours[key],path(transverse(across,pivot+travel+.00001))])
    posts.push([colours[key],path(transverse(local,18.85001))])
  }
  return {axis,posts}
}

// Later cases use this same swivel in rear-glass coordinates.
export {pose as hingeMesh}
