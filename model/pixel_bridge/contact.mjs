// A separate sensitivity check. Keep both representations, then use the
// *first* contact of either at each sample. No rescaling or penetration
// allowance. This hand-only experiment does not supply the carry forces.
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
import {review,entries,load,digit,distance} from './engage.mjs'
import {reaching} from '../../docs/objects/three-hand.mjs'
import {forearm} from '../../docs/objects/palm.mjs'
import {inspectSurface} from '../../examples/fit/hand-clearance.mjs'
import {approach} from '../pixel_three/sweep.mjs'

const fixed=entries(0).filter(p=>p.key!=='ring')
const middle=h=>h.shapes.filter(p=>p.name.includes('ph3_'))
const low=s=>s.a?Math.min(s.a[2],s.b[2])-s.r:s.c[2]-Math.hypot(...s.size.map((r,i)=>r*s.R[i][2]))
const shift=(shape,y)=>{
  const move=([u,v,w])=>[u,v+y,w]
  return shape.a?{...shape,a:move(shape.a),b:move(shape.b)}:{...shape,c:move(shape.c)}
}

const ranges=[],tilt=8
let last,largestStep=0,fixedGap=1,driverError=0,minSkinDrive=Infinity,poses=0
function check(p,ring){
  const h=reaching(p),skin=forearm(h,144)
  if(last)largestStep=Math.max(largestStep,Math.hypot(p.y-last.y,p.z-last.z))
  last=p
  for(const {key,index} of [...fixed,{key:'ring',index:ring}]){
    assert(!index.against(skin).length,'Crossing '+key+' at '+p.a)
    for(const shape of h.shapes){
      const gap=index.bound(shape,1)
      assert(gap>=0,shape.name+' through '+key+' at '+p.a+' and '+p.y+' by '+gap)
      if(key!=='ring')fixedGap=Math.min(fixedGap,gap)
    }
  }
  poses++
  return {h,skin}
}

for(let a=0;a<=95;a++){
  const init=load(a).p
  const p={...init,tilt,y:0,z:0}
  p.z=Math.max(Math.max(1.05,init.z-1.6)-Math.min(...middle(reaching(p)).map(low)),init.z)
  const driver=middle(reaching(p)),mesh=review.raised(a),ring=inspectSurface(mesh)
  const hit=y=>driver.some(s=>ring.bound(shift(s,y))<0)
  let y=init.y-8,b=y+1
  assert(!hit(y))
  while(!hit(b)&&b<init.y+12){y=b;b++}
  assert(hit(b))
  for(let i=0;i<20;i++){
    const m=(y+b)/2
    if(hit(m))b=m
    else y=m
  }
  const touch=approach(forearm(reaching({...p,y:-112}),144),[0,1,0])(mesh)
  const skinY=touch.point?touch.travel-112:Infinity
  const onSkin=skinY<y
  p.y=onSkin?skinY-.0002:y
  if(!a)for(let d=40;d>0;d--){
    check({...p,y:p.y-d,z:p.z+Math.min(4.5,.4*d)},ring)
  }
  const {h,skin}=check(p,ring)
  let label
  if(onSkin){
    label='skin'
    const [,v,w]=touch.force,[,j,k]=touch.point
    const drive=(k-2.60)*v-(j+29.55)*w
    assert(drive>0)
    minSkinDrive=Math.min(minSkinDrive,drive)
    driverError=Math.max(driverError,distance(inspectSurface(digit(skin,'middle')),touch.point))
  }else{
    const contacts=middle(h).filter(s=>ring.bound(s)<.00001)
    assert.equal(contacts.length,1)
    const s=contacts[0]
    label=s.name
    assert(inspectSurface(review.raised(a+.1)).bound(s)>0)
    assert(inspectSurface(review.raised(a-.1)).bound(s)<0)
    driverError=Math.max(driverError,ring.bound(s))
  }
  if(ranges.at(-1)?.label===label)ranges.at(-1).end=a
  else ranges.push({label,from:a,end:a})
}
assert(driverError<.001&&largestStep<1.2&&fixedGap>0)
const result={tilt,poses,ranges,driverError,largestStep,fixedGap,minSkinDrive}
writeFileSync(process.argv[2],JSON.stringify(result,null,2)+'\n')
console.log(result)
