// Every link comes from the same flat-print bed. X points to the rear.
// Lay that bed upright, then rotate around the three moving centres.
import {unpack} from './solids.mjs'
import {transverse} from './sections.mjs'
import {action} from './use-sequence.mjs'

const degrees=Math.PI/180
const clamp=(value,limit)=>Math.max(0,Math.min(limit,Number(value)||0))
export const links=['lower','middle','tip']

function route(){
  const step=(page,title,cues)=>({...action(page,title,{page,look:'side'},0,cues),
    scale:page==='flick'?25:100})
  const steps=[
    step('flick','Lift, curl and settle',[
      [2,1.8,'Hold the stem. Lift the brush off the back, just enough to see daylight above the shoulders.'],
      [5,2.1,'Guide the first two bends up. Move one joint at a time as needed.'],
      [7,1.8,'Let the lower section start back as the end keeps going over the top.'],
      [8,1.4,'Fold the last joint down towards the stem. Keep fingers out of the seams.'],
      [13,2.3,'Ease the curl open. Keep the low stem in the same place.'],
      [16,1.7,'Curl the tip again. The filmed comparison ends here.'],
      [20,2.8,'Guide the links back over the shoulders by hand. There is no return spring.']
    ]),
    step('remove','Lift and take off',[
      [1,2.5,'Brace the shoulders. Hold the stem below the first bearing. Lift 4.2 mm to clear the lip.'],
      [2,3.3,'Pull straight back without twisting. Hold both pieces. If the toe catches, check the lift.']
    ]),
    step('refit','Slide in and lower',[
      [1,3.3,'Aim the toe down. Keep the folded tip over the back. Slide the key in above the sill.'],
      [2,2.5,'Lower the toe behind the lip. Pick the toy up by its body.',{look:'portrait'}]
    ])
  ]
  return {name:'Flick · Three bends',notice:'Unprinted PETG · Slow hand-guided poses',steps}
}

export function chain(data,bends){
  let [x,z]=data.first,turn=0
  return bends.map((angle,i)=>{
    turn+=angle
    const a=degrees*(data.rest[i]-turn),frame={x,z,a}
    x+=Math.cos(a)*data.pitch[i]
    z+=Math.sin(a)*data.pitch[i]
    return frame
  })
}

export function placement(data,{page='flick',at=0,bends=[]}={}){
  const u=page==='remove'?clamp(at,2):page==='refit'?2-clamp(at,2):0
  const dx=data.draw*Math.max(0,u-1),dz=data.lift*Math.min(1,u)
  const progress=page==='flick'?clamp(at,20):0
  const frame=Math.min(progress,data.poses.length-1)
  const settle=(progress-frame)/4
  const [,low]=data.poses[Math.floor(frame)],[,high]=data.poses[Math.ceil(frame)]
  const angles=low.map((a,i)=>page==='bend'?clamp(bends[i],data.travel[i]):
    (a+(high[i]-a)*(frame-Math.floor(frame)))*(1-settle))
  return {angles,dx,dz,frame,settle}
}

const profile=(mesh,y)=>transverse({
  points:mesh.points.map(([x,y,z])=>[y,x,z]),faces:mesh.faces
},y).map(loop=>'M'+loop.map(([x,z])=>x.toFixed(3)+','+z.toFixed(3)).join('L')+'Z').join('')

export function flickReview(data){
  const shapes=unpack(data.parts)
  const bed=chain(data,data.print)
  const local=links.map((key,i)=>shapes[key].points.map(([x,z,h])=>
    [x-bed[i].x,data.side-h,z-bed[i].z]))
  const stem={points:shapes.stem.points.map(([x,z,h])=>[x,data.side-h,z]),faces:shapes.stem.faces}
  const bodySlice=profile(shapes.body,data.centre)
  const tailSlice=profile(stem,data.centre)
  let last,brush,height
  function pose(state={}){
    const {page='flick',plain,look}=state
    const {angles,dx,dz,frame,settle}=placement(data,state)
    const shift=[dx,0,dz],paint=+plain?'#bf7849':''
    const off=page==='off'
    const parts=[{name:'Body',mesh:shapes.body,color:paint||'#9f5938'}]
    if(!off){
      if(!last||last.some((a,i)=>a!==angles[i])){
        brush=chain(data,angles).map(({x,z,a},i)=>{
          const c=Math.cos(a-bed[i].a),s=Math.sin(a-bed[i].a)
          const points=local[i].map(([u,y,v])=>[x+u*c-v*s,y,z+u*s+v*c])
          return {points,faces:shapes[links[i]].faces}
        })
        height=0
        for(const mesh of brush)for(const p of mesh.points)height=Math.max(height,p[2])
        last=angles
      }
      parts.push({name:'Stem',mesh:stem,shift,color:paint||'#d58e3a'})
      brush.forEach((mesh,i)=>parts.push({name:['Lower','Middle','Tip'][i],mesh,shift,
        color:paint||['#ecaa52','#d58e3a','#ecaa52'][i]}))
    }
    const root=look==='root',side=look==='side',fan=page==='flick'||page==='bend'
    const eye=root?[.81,-1,.29]:side?[0,-1,.001]:look==='back'?[.24,1,.21]:
      off?[.8,-1,.27]:fan?[-.55,-1,.24]:[.42,-1,.23]
    const focus=root?{target:[29+dx*.5,0,15+dz*.4],span:46+dx,aspect:1.04}:
      off?{target:[-9,0,21],span:91,aspect:1.24}:
      fan&&side?{target:[1,0,55],span:130,aspect:1.015}:
      fan?{target:[1,-1,height*.5],span:Math.max(116,height+23),aspect:1.04}:
        {target:[1+dx*.5,0,37+dz*.5],span:116+dx,aspect:1.23}
    const alt=off?'A crouching squirrel with a rounded rump and an open slot.':
      root?'A narrow stem fits between the hips.':'A crouching squirrel with three bends in its brush.'
    const value=off?'Tail off':page==='bend'?angles.map(a=>Math.round(a)+'°').join(' · '):
      settle?settle===1?'Folded':'Hand return':fan?((data.poses[0][0]+frame)/25).toFixed(2)+' s in film':
        dx>0?+dx.toFixed(2)+' mm out':dz>0?+dz.toFixed(2)+' mm up':'Seated'
    return {parts,eye,focus,alt,value,angles,dx,dz}
  }
  return {id:'flick',pose,data,bodySlice,tailSlice,guide:route()}
}
