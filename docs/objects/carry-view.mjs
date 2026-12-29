// Both inspection and video use the same named views and framing.
import {product,original} from './sunglasses-use.mjs'

function camera(kind,step,hands,side,at) {
  const slide=kind==='slide'
  let eye,span,target
  if(step==='case'){
    eye=[.52,-1,.59];span=235;target=[0,0,35]
  }else if(step==='loaded'||step==='empty'){
    eye=slide?[.37,-1,1.27]:[.48,-1,.72]
    span=slide?285:296
    target=slide?[0,42,37]:[0,10,92]
  }else if(step==='take'||step==='return'){
    eye=[-.48,-1,.77]
    span=hands?322:287
    target=slide?[10,30,72]:[10,7,92]
  }else if(slide){
    eye=step==='open'?[-.48,-1,.66]:[-1,.32,.34]
    span=hands?361:288
    target=[9,33,45]
  }else{
    const p=step==='open'?at:100-at
    const lift=Math.max(0,Math.min(1,(p-52)/34))
    eye=step==='open'?[-1+.51*lift,-.6-.4*lift,.07+.54*lift]:[-.78,-1,.37]
    span=hands?304+54*lift:266+54*lift
    target=[2,-22+31*lift,28+72*lift]
  }
  if(side)eye=[-eye[0],-eye[1],step==='case'?.34:eye[2]*.74]
  return {eye,focus:{span,target,aspect:1.04}}
}

export function carryView(models,kind,step,at,{hands=true,side=false,plain=false}={}) {
  const scene=kind==='printed'?{parts:original(models.printed)}:
    product(models[kind],kind,step,at,{hands,plain})
  // The return follows the pickup backwards. Keep the readout in the
  // direction of travel in inspection, copied captions and video alike.
  if(step==='return'&&at>60)scene.value=at<=72?'Release':'Withdraw'
  return {...scene,...camera(kind,step,hands,side,at)}
}
