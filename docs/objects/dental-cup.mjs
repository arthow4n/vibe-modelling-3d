// Placed CAD shells in mm, together with deliberately approximate contents.
// These are viewing meshes. The two Q2C layouts have different placements.
import {oval} from './solids.mjs'
import {hand} from './myohand.mjs'
import {forearm} from './palm.mjs'

const lower={"side":"r","q":[0,0,0,0.0464206,0.6220233,-0.3644652,0.0959348,0.4419071,0.0641498,0.5394484,0.3301952,0.516873,-0.0579408,0.6602103,0.0329628,0.3532596,-0.1211564,0.8222992,0.0302524,0.03,-0.1769772,0.8574556,0.2084501],"R":[[0.0913734,-0.3249065,0.9413218],[0.3954084,-0.855726,-0.3337443],[0.9139492,0.4027019,0.0502801]],"wrist":[94.1131433,-58.2797469,0.1719718]}
const upper={"side":"l","q":[0,0,0,0.0463983,0.6849826,-0.3699911,0.1324559,0.4422642,-0.0156462,0.7448805,0.1982061,0.5583507,-0.1141734,0.6453492,0.0772578,0.4721436,-0.2394574,0.6529678,0.0360364,0.0250541,-0.251799,0.8306089,0.2547804],"R":[[0.0364,-0.2920024,0.9557247],[-0.4208016,-0.8719179,-0.2503702],[0.9064221,-0.393057,-0.1546129]],"wrist":[-93.9107553,-58.7798392,127]}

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
   return [-18+x*Math.cos(a)-y*Math.sin(a),-1.6+x*Math.sin(a)+y*Math.cos(a),z+3.6]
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
export function grasp(press=0, lift=0) {
  function pose({q,R,side,wrist},dz,delta) {
    const angles=q.slice()
    angles[4]-=delta
    return hand(side,angles,R,[wrist[0],wrist[1],wrist[2]+dz])
  }
  return [pose(lower,0,.0048+.0368*press),pose(upper,lift,0)]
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
  return {press:Math.min(value/12,1),
    lift:value<=12 ? 0 : value<36 ? value-12 : 24+159*(value-36)/64}
}

export function scenes(meshes) {
  function cad(id,mesh=meshes[id]) {
    return {name:locations[id],mesh,color:tones[id]||tones.base}
  }
  const cover=[cad('lid'),cad('pad')]
  const load=contents()
  const main=[cad('base'),cad('boot')]
  return (key,value)=>{
    let parts,eye,target,span,aspect,still
    if(key==='open') {
      const {press,lift}=stroke(value)
      const [a,b]=grasp(press,lift)
      parts=[cad('fixed'),cad('leaf',bent(meshes.leaf,press)),cad('boot'),...load,
        ...at(cover,[0,0,lift]),{name:'cup hand',mesh:forearm(a,225),color:'#cb9169'},
        {name:'lifting hand',mesh:forearm(b,225),color:'#cb9169'}]
      eye=[.12,-1,.27]
      target=[0,-4,115+lift*.53]
      span=304+lift*.70
      aspect=.91
      if(value===0)still='press'
      if(value===100)still='lift'
    } else if(key==='reach') {
      const take=p=>value===1 ? !tube(p) : value===2&&tube(p)
      const kept=load.filter(p=>!take(p))
      parts=[...main,...(value===3?[]:kept)]
      eye=[-.55,-1,value===3?1.67:.66]
      target=value===3?[0,0,66]:[-4,0,131]
      span=value===3?164:193
      aspect=1.08
      still=['reach',null,null,'empty'][value]
    } else if(key==='inside') {
      const items=value===0 ? load:[]
      parts=[cad('boot'),...items]
      eye=[.36,-1,value===0?.41:.8]
      target=[0,0,value===0?90:42]
      span=value===0?176:145
      aspect=value===0?.82:1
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
export function passage(degrees) {
  const {abs,sin,cos,min,max,hypot}=Math
  const a=degrees*Math.PI/180
  const point=(x,y)=>[-18+x*cos(a)-y*sin(a),-1.6+x*sin(a)+y*cos(a)]
  const corners=[[-27.5,1],[27.5,1],[27.5,-1],[-27.5,-1]].map(p=>point(...p))
  function rect(x,y,w,d,r=0) {
    const u=abs(x)-w+r,v=abs(y)-d+r
    return hypot(max(0,u),max(0,v))+min(0,max(u,v))-r
  }
  let gap=Infinity,at,limit
  function test(p) {
    const [x,y]=p
    const scores=[-rect(x,y,41.72,28.72,17.72),
      hypot(x-(22-162*1.5/94),y-(7.3-162*1.7/94))-15,
      ...jaws.map(([u,v])=>rect(x-u,y-v,3.225,2.08))]
    const g=min(...scores)
    if(g<gap) {
      at=p
      gap=g
      limit=['hood','handle','catch','catch','catch','catch'][scores.indexOf(g)]
    }
  }
  for(const s of [-1,1]){
    for(let i=-550;i<=550;i++)test(point(i/20,s))
    for(let i=-19;i<=19;i++)test(point(s*27.5,i/20))
  }
  return {gap,at,limit,corners}
}
