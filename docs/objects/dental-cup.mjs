// Placed CAD shells in mm, together with deliberately approximate contents.
// These are viewing meshes. The two Q2C layouts have different placements.
import {oval} from './solids.mjs'
import {hand} from './myohand.mjs'
import {forearm} from './palm.mjs'

const lower={"side":"r","q":[0,0,0,0.0464206,0.6220233,-0.3644652,0.0959348,0.4419071,0.0641498,0.5394484,0.3301952,0.516873,-0.0579408,0.6602103,0.0329628,0.3532596,-0.1211564,0.8222992,0.0302524,0.03,-0.1769772,0.8574556,0.2084501],"R":[[0.0913734,-0.3249065,0.9413218],[0.3954084,-0.855726,-0.3337443],[0.9139492,0.4027019,0.0502801]],"wrist":[94.1131433,-58.2797469,0.1719718]}
const upper={"side":"l","q":[0,0,0,0.0463983,0.6849826,-0.3699911,0.1324559,0.4422642,-0.0156462,0.7448805,0.1982061,0.5583507,-0.1141734,0.6453492,0.0772578,0.4721436,-0.2394574,0.6529678,0.0360364,0.0250541,-0.251799,0.8306089,0.2547804],"R":[[0.0364,-0.2920024,0.9557247],[-0.4208016,-0.8719179,-0.2503702],[0.9064221,-0.393057,-0.1546129]],"wrist":[-93.9107553,-58.7798392,127]}

const brushHand={"side":"r","R":[[-0.6601572,-0.137578,0.7384205],[0.3231607,-0.9394679,0.1138738],[0.6780558,0.3138031,0.6646562]],"wrist":[116.6482122,-60.1174977,171.0507705],"q":[0,0,0,-0.413978,0.5523012,-0.0852597,0.418332,0.9796297,0.2418364,0.4319103,0.018,0.7802166,-0.0405193,0.6014221,0.5214328,0.5318488,-0.0861386,1.127933,0.6284484,0.5745613,-0.1345764,1.0938468,0.5227467]}
const tubeHand={"side":"l","R":[[0.490758,-0.0737445,0.8681695],[-0.536264,-0.8108905,0.2342597],[0.686715,-0.5805329,-0.4374975]],"wrist":[-123.8479572,-35.0572701,168.3305252],"q":[0,0,0,-0.3467956,0.6846816,-0.034922,0.3683985,0.9547142,0.2031389,0.6658681,0.0418909,0.516873,-0.0579408,0.6602103,0.0329628,0.3532596,-0.1411564,0.8222992,0.0302524,0.03,-0.1969772,0.8574556,0.2084501]}

function rr(rows,n=12){
 let points=[],faces=[]
 const count=n*4
 for(const [z,x,y,w,d,r] of rows){
   let offset=points.length
   for(let j=0;j<4;j++)for(let i=0;i<n;i++){
     let t=Math.PI*.5*(j+i/(n-1))
     let u=points.length,v=offset+(u-offset+1)%count
     points.push([x+(j===0||j===3?1:-1)*(w/2-r)+r*Math.cos(t),y+(j<2?1:-1)*(d/2-r)+r*Math.sin(t),z])
     if(offset)faces.push([u-count,v-count,v],[u-count,v,u])
   }
 }
 let end=points.length-count
 for(let i=1;i<count-1;i++)faces.push([0,i+1,i],[end,end+i,end+i+1])
 return {points,faces}
}
export const tones={base:'#146067',lid:'#abdaca',boot:'#edaa65',pad:'#edaa65'}
export function contents(angle=127,diameter=30,height=160,brushX=22,brushY=7.3){
 const brush=(z,x,y)=>[brushX+x-1.5*(z+2)/94,brushY+y-1.7*(z+2)/94,z+3.6]
 const tube=(z,x,y)=>{
   const a=angle*Math.PI/180
   return [-18+x*Math.cos(a)-y*Math.sin(a),-1.6+x*Math.sin(a)+y*Math.cos(a),z+37.6]
 }
 const out=[]
 function part(name,mesh,color,frame,kind){
   out.push({name,mesh:{points:mesh.points.map(([x,y,z])=>frame(z,x,y)),faces:mesh.faces},color,kind})
 }
 const shape=rows=>oval(2,rows.map(([z,r,q=r,x=0,y=0])=>[z,x,y,r,q]),52)
 const r=diameter/2
 part('handle',shape([[0,r-2],[.6,r-.7],[2,r],[6,r],[7,r-.12],[8,r],[128,r],[138,r-.3],[151,r-1],[159,r-2.6],[164,r-4],[165,r-4.9]]),'#f8f6ea',brush,'soft')
 part('joint',shape([[165,10.05],[166.4,10.05]]),'#717c83',brush)
 part('neck',shape([[166.4,10],[168,10],[175,8],[182,6.3],[212,4.3],[222,4.1],[227,4.4],[231,6,4],[236,7.5,4],[249,7.5,4],[253,5.6,3.8],[255,2,2]]),'#f8f6ea',brush)
 part('power',oval(1,[[-r-.4,115,0,4.6,7],[-r,115,0,5.4,8.2],[-r+1.6,115,0,6,8.6]],26),'#71848a',brush)
 for(let row=0;row<6;row++)for(let col=-1;col<=1;col++){
   let size=row===0||row===5?1.64:1.75,u=col*3.65
   part('fibres',oval(1,[[-(col===0?18.6:20.9),231.5+3.68*row,u,size,size],[-2,231.5+3.68*row,u,1.3,1.4]],12),row===0||row===5?'#337ba1':col===0?'#d1f6ed':'#5ac5c7',brush)
 }
 part('cap',shape([[0,13.4],[.6,14.7],[1.5,15],[5.3,15],[5.65,14.7],[6,15],[19,15],[20,14.6],[21,13.4]]),'#efefdf',tube,'gloss')
 part('paste',shape([[21,11],[22,14],[25,18.9],[28,20],[35,20],[54,20.5,19],[85,21.8,16],[118,23.5,13],[140,25.8,7.5],[height-5,27.5,1.15],[height,27.5,.7]]),'#f1bd72',tube)
 part('seal',rr([[height-5,0,0,55,2.1,.7],[height,0,0,55,1.45,.64]]),'#cc8445',tube)
 return out
}

// Both hands are independently posed on the finished section. The 4.7 N
// reference case uses a 1.43 mm press. The hood lift is prescribed.
export function grasp(press=0, lift=0,approach=0) {
  function pose({q,R,side,wrist},dz,delta) {
    const angles=q.slice()
    if(side==='r'){
      // Keep the tip clear of the fixed wall while rolling the pad in.
      angles[3]-=.032
      angles[4]-=delta
      angles[5]+=.0064
      angles[6]+=.21
    }
    const pos=[wrist[0],wrist[1],wrist[2]+dz]
    if(side==='l'&&approach>0){
      const open=Math.min(1,approach*4),d=Math.max(0,(approach-.26)/.74)
      angles[3]+=.018*open
      angles[4]+=.08*open
      angles[5]+=.124*open
      for(const j of [7,11,15,19]){
        angles[j]-=Math.min(.16,q[j]-.015)*open
        angles[j+2]-=.16*open
        angles[j+3]-=Math.min(.08,q[j+3]-.01)*open
      }
      pos[0]-=52*d
      pos[1]-=17*d
      pos[2]+=8*d
    }
    return hand(side,angles,R,pos)
  }
  return [pose(lower,0,.00195+.03025*press),pose(upper,lift,0)]
}

function bent(leaf,fraction) {
  // Illustration only. Follow the short beam calculation at the
  // neutral axis. Exact initial surfaces are available with the case shut.
  const points=leaf.points.map(([x,y,z])=>{
    const a=Math.max(0,Math.min(1,(z-29)/41))
    const dz=Math.max(z-70,0)
    const v=1.426*a*a*(3-a)/2+.05142*dz
    const theta=.05142*a*(2-a)
    return [x,y+fraction*v,z+fraction*((1.75-y-30)*theta-.028*a*a-.00132*dz)]
  })
  return {points,faces:leaf.faces}
}

export function unpack(data) {
  function triples(a,divisor) {
    const out=[]
    for(let i=0;i<a.length;i+=3)out.push([a[i]/divisor,a[i+1]/divisor,a[i+2]/divisor])
    return out
  }
  return Object.fromEntries(Object.entries(data).map(([id,[p,t]])=>
    [id,{points:triples(p,100),faces:triples(t,1)}]))
}

const locations={base:'cup',fixed:'cup',leaf:'thumb release',lid:'hood',boot:'soft insert',pad:'end pad'}
const at=(items,shift)=>items.map(p=>({...p,shift}))
const tube=p=>['cap','paste','seal'].includes(p.name)

export function stroke(value) {
  return {press:Math.max(0,Math.min(value/12,1)),approach:Math.max(0,-value/20),
    lift:value<=12 ? 0 : value<36 ? value-12 : 24+159*(value-36)/64}
}

// Negative travel approaches with open fingers. Positive travel lifts
// the hand and the item together. These poses illustrate a proposed action.
export function pickup(isTube,travel=0) {
  const grip=isTube?tubeHand:brushHand
  const p=Math.max(0,-travel/40),open=Math.min(1,p*6)
  const approach=Math.max(0,(p-.16)/.84)
  const lift=Math.max(0,travel)
  const shift=isTube?[0,0,lift]:[-1.5*lift/94,-1.7*lift/94,lift]
  const lead=isTube?[-45,4,49]:[52,-16,19]
  const wrist=grip.wrist.map((v,j)=>v+shift[j]+approach*lead[j])
  const q=grip.q.slice()
  q[4]+=(isTube?.068:.102)*open
  q[7]-=.111*open
  q[9]-=.064*open
  q[5]+=.057*open
  return {moving:hand(grip.side,q,grip.R,wrist),shift,
    held:isTube?grasp()[0]:null}
}

export function scenes(meshes) {
  function cad(id,mesh=meshes[id]) {
    return {name:locations[id],mesh,color:tones[id]||tones.base}
  }
  const cover=[cad('lid'),cad('pad')]
  const load=contents()
  const main=[cad('base'),cad('boot')]
  return (key,value,travel=0)=>{
    let parts,eye,target,span,aspect,still
    if(key==='open') {
      const {press,lift,approach}=stroke(value)
      const [a,b]=grasp(press,lift,approach)
      parts=[cad('fixed'),cad('leaf',bent(meshes.leaf,press)),cad('boot'),...load,
        ...at(cover,[0,0,lift]),{name:'cup hand',mesh:forearm(a,225),color:'#cb9169'},
        {name:'lifting hand',mesh:forearm(b,225),color:'#cb9169'}]
      eye=[.12,-1,.27]
      target=[0,-4,115+lift*.53]
      span=304+lift*.70
      aspect=value===100?925/1130:.91
      if(value===0)still='press'
      if(value===100)still='lift'
    } else if(key==='reach') {
      if(value===1||value===2){
        const isTube=value===2
        const {moving,held,shift}=pickup(isTube,travel)
        const lifted=load.map(p=>tube(p)===isTube?{...p,shift}:p)
        parts=[...main,...lifted,{name:'taking hand',mesh:forearm(moving,225),color:'#cb9169'}]
        if(held)parts.push({name:'cup hand',mesh:forearm(held,225),color:'#cb9169'})
        eye=isTube?[.25,-1,.3]:[-.17,-1,.32]
        target=[0,0,125+.53*Math.max(0,travel)]
        span=315+.75*Math.max(0,travel)
        aspect=.97
        if(travel===0)still=isTube?'tube':'brush'
      } else {
        parts=[...main,...(value===3?[]:load)]
        eye=value===3?[.25,-1,1.67]:[-.55,-1,.66]
        target=value===3?[0,0,68]:[-1,0,125]
        span=value===3?164:232
        aspect=value===3?880/847:880/1100
        still=value===3?'empty':'reach'
      }
    } else if(key==='inside') {
      const items=value===0 ? load:[]
      parts=[cad('boot'),...items]
      eye=value===0?[.36,-1,.41]:[-.24,-1,.79]
      target=[0,0,value===0?90:42]
      span=value===0?180:145
      aspect=value===0?.73:780/775
      still=value===0?'inside':'insert'
    } else {
      const group=(list,d,angle)=>list.map(p=>{
        const c=Math.cos(angle),s=Math.sin(angle)
        return {...p,mesh:{points:p.mesh.points.map(([x,y,z])=>[x*c-y*s+d,x*s+y*c,z]),faces:p.mesh.faces}}
      })
      parts=[...group([cad('base'),cad('lid')],-58,.06),...group([...main,...load],58,.08)]
      eye=[.41,-1,.27]
      target=[0,0,130]
      span=283
      aspect=1000/1140
      still='pair'
    }
    return {parts,eye,focus:{target,span,aspect},still:still?'../images/dental/'+still+'.webp':null}
  }
}

// Signed clearance along the path of a straight lift. The rear and front
// catches have these full projections at the opening. Model a straight
// 55 × 2 mm crimp; its end is 160 mm above the seated cap.
export const jaws=[-1,1].flatMap(f=>[-1,1].map(s=>[f*(15.75+s*7.825),-f*27.92]))
export function passage(degrees,width=55) {
  const {abs,sin,cos,min,max,hypot}=Math
  const a=degrees*Math.PI/180
  const point=(x,y)=>[-18+x*cos(a)-y*sin(a),-1.6+x*sin(a)+y*cos(a)]
  const half=width/2
  const corners=[[-half,1],[half,1],[half,-1],[-half,-1]].map(p=>point(...p))
  function rect(x,y,w,d,r=0) {
    const u=abs(x)-w+r,v=abs(y)-d+r
    return hypot(max(0,u),max(0,v))+min(0,max(u,v))-r
  }
  let gap=Infinity,at,limit
  function test(p) {
    const [x,y]=p
    const scores=[-rect(x,y,41.72,28.72,17.72),
      hypot(x-(22-196*1.5/94),y-(7.3-196*1.7/94))-5.5,
      ...jaws.map(([u,v])=>rect(x-u,y-v,3.225,2.08))]
    const g=min(...scores)
    if(g<gap) {
      at=p
      gap=g
      limit=['hood','neck','catch','catch','catch','catch'][scores.indexOf(g)]
    }
  }
  for(const s of [-1,1]){
    for(let i=-width*10;i<=width*10;i++)test(point(i/20,s))
    for(let i=-19;i<=19;i++)test(point(s*half,i/20))
  }
  return {gap,at,limit,corners}
}
