// A single motion function drives the manual pose, guided playback and video.
// The shape at zero is the re-opened STEP. Only the free brush can flex.
export const steps = [
  {id:'tuck', name:'Fold', title:'Bring the tail close', seconds:2.6, from:0, to:1,
    text:'Hold the shoulders and guide the wide part of the tail towards the ears. Leave a sliver of light between them.',
    limit:'The 7° bend is a calculation. Grip and load are untested.'},
  {id:'open', name:'Open', title:'Open the curve', seconds:3.1, from:1, to:-1,
    text:'Keep the hip still. Carry the brush back through upright, then down and away. Keep the root seated.',
    limit:'The 9° outward bend would tip an unsupported figure.'},
  {id:'rest', name:'Let go', title:'Watch the root', seconds:1.9, from:-1, to:0,
    text:'Ease the brush back. Release it first and keep the body steady until the tail stands by itself.',
    limit:'Return and long-term sag need a print. This is a guided path.'},
  {id:'release', name:'Remove', title:'Lift along the slope', seconds:3.2, from:0, to:36, slide:true,
    text:'Hold the shoulders. Take the wide part of the brush and lift it straight back and up at 34°. Keep hold of both parts.',
    limit:'The stem has no latch. Do not lift the figure by its tail.'},
  {id:'refit', name:'Refit', title:'Ridge up, then down and in', seconds:3.5, from:36, to:0, slide:true,
    text:'Aim the peaked edge upwards. Guide the stem into the hip until it stops. Let go of the brush before the body.',
    limit:'Stop if it binds. The nominal fit allows 0.25 mm per wall.'}
]

export const cameras = {
  three:{eye:[-.33,-1,.21], target:[10,0,57], span:168},
  side:{eye:[0,-1,.04], target:[13,0,57], span:167},
  front:{eye:[-1,0,.07], target:[0,-1,57], span:168},
  back:{eye:[.8,1,.26], target:[9,0,57], span:177},
  face:{eye:[-.45,-1,.11], target:[-16,-5,77], span:82},
  root:{eye:[.50,-1,.34], target:[31,0,27], span:107},
  wide:{eye:[.24,-1,.25], target:[28,0,65], span:205}
}
export const duration = steps.reduce((n,s)=>n+s.seconds,0)
export function atTime(t,one) {
  const list = one ? [steps.find(s=>s.id===one)] : steps
  for(const s of list) {
    if(t<=s.seconds || s===list.at(-1))return {s, at: Math.min(1,Math.max(0,t/s.seconds))}
    t-=s.seconds
  }
  throw Error('Unknown action')
}

function warp(data,amount) {
  if(!amount) return data.brush
  const {start,end,root,axis:[c,,s],curves}=data
  const k=curves[amount>0?'tuck':'open'].map(n=>n*Math.abs(amount))
  const ds=(end-start)/k.length
  let a=0, x=start, z=0
  const sinc=t=>Math.abs(t)<1e-10?1:Math.sin(t)/t
  const joints=k.map(curve=>{
    const j={x,z,a}, da=curve*ds
    x+=ds*sinc(.5*da)*Math.cos(a+.5*da)
    z+=ds*sinc(.5*da)*Math.sin(a+.5*da)
    a+=da
    return j
  })
  const points=data.brush.points.map(p=>{
    const dx=p[0]-root[0], dz=p[2]-root[2]
    const u=c*dx+s*dz, v=-s*dx+c*dz
    if(u<start)return p
    const i=Math.min(k.length-1,Math.floor((u-start)/ds))
    const local=Math.min(ds,u-start-i*ds), da=k[i]*local
    const j=joints[i], angle=j.a+da, centre=j.a+.5*da
    const len=local*sinc(.5*da), out=Math.max(0,u-end)
    const du=j.x+len*Math.cos(centre)-v*Math.sin(angle)+out*Math.cos(angle)-u
    const dv=j.z+len*Math.sin(centre)+v*Math.cos(angle)+out*Math.sin(angle)-v
    return [p[0]+c*du-s*dv,p[1],p[2]+s*du+c*dv]
  })
  return {points,faces:data.brush.faces}
}

export function pose(data,step,at,look,contrast) {
  const f=step.slide?at:at*at*(3-2*at)
  const value=step.from+(step.to-step.from)*f
  const offset=step.slide?value:0
  const selected=cameras[look] || cameras.three
  const whole=step.slide&&['three','side','front','back'].includes(look)
  const target=whole?[look==='front'?0:28,0,65]:selected.target
  const span=whole?205:selected.span
  const color='#d09260'
  return {alt:'Sprig with a raised, removable tail. '+step.title+'.',
    eye:selected.eye,focus:{target,span,aspect:1.22},
    parts:[
      {name:'PETG body',mesh:data.body,color},
      {name:'TPU brush',mesh:warp(data,step.slide?0:value),color:contrast?'#569286':color,
       shift:data.axis.map(d=>d*offset)}
    ]}
}
