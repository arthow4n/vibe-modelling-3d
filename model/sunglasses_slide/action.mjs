// The same eight actions, parts and poses that the carry page presents.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {fixedSurface} from '../../examples/fit/hand-clearance.mjs'
import {follow,materialPoint,pad,witness} from '../../examples/fit/action.mjs'
import {world} from '../../examples/fit/trace.mjs'
import {prepare,travel} from '../../docs/objects/sunglasses-motion.mjs'
import {actions,position,product,range} from '../../docs/objects/sunglasses-use.mjs'
import {support} from '../../docs/objects/sunglasses-grips.mjs'
import {rested} from '../../docs/objects/shades.mjs'
import {interfaces} from './interfaces.mjs'
import {comparisons} from './comparisons.mjs'

const asset=kind=>'docs/objects/sunglasses-'+kind+'.json'
export function partsFor(kind){
  assert(['slide','wrap'].includes(kind))
  const data=prepare(JSON.parse(readFileSync(asset(kind))))
  fixedSurface(data.well||data.cradle)
  fixedSurface(data.cup)
  return data
}

// Select in the part's *closed* material coordinates. In particular,
// a thumb following the roof's front edge still misses the groove.
export const groove=([x,y,z],n)=>Math.abs(x)<18&&y>=-35.41&&y<=-34.54&&z>=68.6&&n[1]>.4
const edge=([x,y,z],n)=>Math.abs(x)<18&&y< -51&&z>=65&&n[1]>.75
const rear=([x,y,z],n)=>Math.abs(x)<25&&y>=41.4&&z>=65&&n[1]<-.9
const underside=([x,y,z])=>Math.abs(x)<12&&y<-47&&z<7
const outside=([x,y,z])=>Math.abs(x)<12&&y<-53.2&&z>=.8&&z<16.8
const rim=([x,,z])=>x>14&&x<58&&z>=55
const contact=(digit,region,palmar=2,alignment=.55,gap=.20)=>({digit,region,palmar,alignment,gap})

export function rules(kind,step,m){
  const slide=kind==='slide',opening=step==='open'
  const hold={
    actor:'Support',object:slide?'well':'cradle',opposition:-.9,travelError:.01,
    pads:[contact('thumb',([x,y,z],n)=>x<0&&n[1]>.9&&
            (slide?y<=-41.9&&z>4&&z<14:y<=-41&&z<32),slide?2:1,slide?.5:.4,.26),
          contact('index',([,y],n)=>y>41&&n[1]<-.9,3,.8,.26)]
  }
  const spec={label:kind+' '+step,route:'#'+kind+'&view='+step,
    actor:'Right hand',...range(kind,step),neighbourGap:.26,support:hold}
  if(step==='take'||step==='return')return {...spec,
    acquire:step==='take'?40:0,release:step==='take'?100:60,
    object:'rim',reference:world(rested(),'rim'),travelError:.01,opposition:-.9,
    followers:['bridge','lens','nose pad','corner','pin','stud','arm'],
    pads:[contact('thumb',(p,n)=>rim(p)&&n[1]>.8),contact('index',(p,n)=>rim(p)&&n[1]<-.8)]
  }
  assert(opening||step==='close','Declare the new action')
  const park=slide?87:92
  const times={acquire:opening?12:100-park,release:opening?park:88}
  if(slide){
    const roof={...spec,...times,object:'roof',reference:m.cap,travelError:.025,followers:['pad']}
    if(!opening)return {...roof,pads:[contact('middle',rear)],drive:.9}
    return {...roof,release:64,pads:[contact('thumb',groove)],drive:.45,
      regrips:[{acquire:75,release:87,pads:[contact('thumb',edge)],travelError:.025,drive:.75}]}
  }
  return {...spec,...times,object:'loop',reference:m.face,
    followers:['rear bend','pad','roof','front bend','visor'],
    pads:[opening?contact('thumb',underside):contact('index',outside)],drive:opening?.2:.8,
    // The index rolls down the bar while closing. Do not allow this slip
    // on a pinch, or on the opening thumb that stays hooked underneath.
    travelError:opening?.025:1.6
  }
}

// The index joins the left flank as a lateral guide during the turn.
// It cannot do the thumb's work. Test both separately in the same scene.
function guide(){
  let last,tick
  return (pose,reference,at)=>{
    if(at<43||at>77)return
    const label='guide at '+at,{h,skin}=pose.actor('Right hand')
    const {mesh:object,target}=pose.object('loop')
    const hit=witness(h,skin,'index',target,.16)
    pad(label,hit,{gap:.16,palmar:3,alignment:.8,region:(_,n)=>{
      const [x,y,z]=materialPoint(hit,object,reference)
      return x< -15.7&&y< -49&&z>6&&z<13&&n[0]>.95
    }})
    const now={skin,object,hit}
    if(last)follow(label,last,now,{travelError:.35})
    if(Number.isInteger(at)){
      if(tick&&tick!==last)follow(label,tick,now,{travelError:.35})
      tick=now
    }
    last=now
  }
}

export function exercise(action,kinds=['wrap','slide']){
  for(const kind of kinds){
    const m=partsFor(kind),left=support(kind)
    const check=interfaces(m,kind),flank=guide()
    const seq=Object.keys(actions)
    for(const step of seq){
      const spec=rules(kind,step,m)
      function frame(at){
        const {parts}=product(m,kind,step,at)
        const {right}=position(kind,step,at)
        return {at,parts,hands:{'Support':left,'Right hand':right}}
      }
      function inspect(pose,at){
        if(kind==='wrap'&&step==='open')flank(pose,m.face,at)
        const {t,lift}=position(kind,step,at)
        check(pose,t,lift)
      }
      const tick=action({...spec,frame,inspect})
      for(let at=spec.start;at<=spec.end;at++){
        const {t}=position(kind,step,at)
        if(step==='open'&&(kind==='wrap'||at<=45||at>=87))
          assert.equal(position(kind,'close',100-at).t,t)
        if(step==='return'&&at<=100)assert.deepEqual(position(kind,'take',100-at),position(kind,step,at))
        if(step==='open'&&at===100)assert.equal(t,kind==='slide'?travel:1)
        tick(frame(at))
      }
    }
  }
}

export const review={
  page:'docs/reviews/sunglasses-carry.html',
  tasks:['wrap','slide'].map(kind=>({
    actions:Object.keys(actions).map(step=>kind+' '+step),
    record:'model/sunglasses_wrap/notes/comparison.md',
    chosen:kind==='wrap'?'Guide and lift clear':'Low brace and two pushes',
    alternative:kind==='wrap'?'Direct reach across the shield':'High brace and two pushes'
  })),
  assets:[asset('wrap'),asset('slide'),'model/sunglasses_wrap/observe.py','examples/fit/recordings.py',
          'model/sunglasses_slide/effort.py','model/sunglasses_slide/sites.mjs',
          'model/sunglasses_slide/notes/handling.md','physical_analysis/statics.py',
          'model/sunglasses_slide/beds.json','model/sunglasses_wrap/beds.json',
          ...['high-grip','high-under','low-grip','low-under'].map(
            file=>'model/sunglasses_slide/notes/'+file+'.webp'),
          'docs/objects/webxr-license.txt','docs/objects/myosim-license.txt',
          ...['sources.json','ATTRIBUTION.md','LICENSE'].map(
            file=>'model/sunglasses_wrap/notes/recordings/'+file)],
  step:{degrees:5,mm:6,surface:4},comparisons,exercise
}
