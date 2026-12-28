// The same poses and part motion drive the illustrations and hands.mjs.
// mm, rear view, camera towards +Y. These are prescribed positions.
import {add,apply,hand,rotate,product} from './myohand.mjs'
import {flesh} from './palm.mjs'
import {subtract} from './solids.mjs'

const x=[1,0,0], z=[0,0,1], degrees=Math.PI/180
const pose=({side,q,R,wrist})=>hand(side,q,R,wrist)
const shift=(p,v)=>({...p,wrist:add(p.wrist,v)})
const swing=(p,t)=>({...p,wrist:apply(t,p.wrist),R:product(t,p.R)})
const yaw=a=>rotate(z,a*degrees), tilt=a=>rotate(x,a*degrees)
const around=(a,p,c)=>add(c,apply(a,subtract(p,c)))

const palm={"side":"l","wrist":[-74.036595582,-58.468654778,-52.305309336],"R":[[-0.462179076,0.883680046,0.074162519],[-0.885193637,-0.454722159,-0.09828521],[-0.053129338,-0.111073558,0.992391021]],"q":[0.17770429,-0.019071095,-0.041524322,0.688712111,-0.030495489,-0.145091612,-0.090014145,0.428194463,-0.115789811,0.401163809,0.008897332,0.300453265,-0.075148743,0.90612235,0.013598803,0.321451002,-0.140381919,0.816272648,0.008,0.031421922,-0.127070345,0.813227275,0.341739687]}
const offset={"side":"l","wrist":[-45.824954808,-34.3407842,-38.342718172],"R":[[-0.51360907,0.857425578,-0.032048424],[-0.857394385,-0.514304856,-0.019114989],[-0.032872341,0.017660507,0.999303515]],"q":[-0.095065018,-0.014842065,-0.070770389,0.688791152,0.174177516,-0.232579041,0.021148284,0.680469525,0.099147482,0.428840655,0.171420532,0.604894855,0.011249476,0.949978264,0.008,0.547146195,-0.160590268,1.080329004,0.308744237,0.351685658,-0.173260173,1.069427812,0.619042169]}
const scroll={"side":"r","wrist":[-97.896414957,-77.605575952,-21.682210355],"R":[[-0.375297517,0.805594499,-0.458442228],[-0.542590727,-0.591936557,-0.595991959],[-0.751496558,0.0250722,0.659260425]],"q":[0.203506535,0.038575471,0.14164875,-0.205237573,-0.003393944,-0.293553711,-0.042038497,0.504028967,0.173520719,0.259203877,0.018753022,0.651992251,-0.071584356,0.067205837,0.009651654,0.839944484,-0.147563922,0.106331096,0.011191826,0.733501213,-0.253799,0.138539141,0.056495637]}
const flick={"side":"r","wrist":[48.764563849,-159.307197956,43.976606559],"R":[[-0.992707522,-0.007883621,0.120289941],[0.01476947,-0.998295589,0.056459691],[0.119639849,0.057824654,0.991131942]],"q":[-0.149732932,-0.108836754,-0.15,0.258575574,0.082040119,-0.138741891,-0.272532336,1.170544426,0.25,0.01,0.359344833,0.050601583,0.108415837,0.940500721,0.645760369,0.031800402,-0.008399617,0.826732041,0.614349187,0.01,-0.115,0.277496402,0.485059699]}
const unlock={"side":"r","wrist":[52.4120767,-151.82446524,45.726754878],"R":[[-0.999294367,-0.024660351,0.02833162],[0.026364543,-0.997762416,0.061440942],[0.02675311,0.062144613,0.997708489]],"q":[-0.127222636,-0.080777086,-0.148777822,0.258575574,0.082040119,-0.138741891,-0.272532336,1.141715287,0.25,0.01,0.01,0.001,0.114501531,0.878270568,0.612986256,0.001,-0.002487331,0.789305375,0.59373063,0.001,-0.11552435,0.372795152,0.517721014]}
const relock={"side":"r","wrist":[138.936649103,2.765010626,39.893224645],"R":[[-0.189997316,-0.972400249,0.135420908],[0.975816775,-0.17185203,0.135086712],[-0.108086058,0.157812157,0.981535856]],"q":[-0.15,-0.051827979,-0.15,0.306614538,0.038272321,-0.118566809,-0.268870085,0.981155411,0.25,0.01,0.01,0.01,0.14,0.539817862,0.567333067,0.01,0.033,0.405025852,0.520911035,0.01,-0.115,0.01,0.01]}
const hook={"side":"r","wrist":[23.755135441,-145.868928892,50.11063728],"R":[[-0.880057372,-0.043981641,-0.472826223],[0.028398075,-0.998794048,0.04004995],[-0.47401748,0.0218189,0.880245059]],"q":[-0.147509283,-0.15,-0.019886323,0.353742627,-0.47653145,-0.003947463,-0.24641449,0.468359449,0.137984862,0.01,0.01,0.01,0.034372575,0.993478038,0.674851766,0.049199053,-0.056399239,0.892487157,0.641420528,0.034597531,-0.159269378,0.406740677,0.538040079]}
const crossed={"side":"r","wrist":[57.426771577,-141.634618618,59.624974651],"R":[[-0.999592398,0.020004559,-0.02036912],[-0.023130148,-0.985676321,0.167054193],[-0.016735469,0.167457312,0.985737228]],"q":[-0.127074461,-0.071853872,-0.148389756,0.244252845,0.100796784,-0.142296703,-0.273889075,1.100756186,0.25,0.01,0.01875512,0.112663362,0.118240969,1.025899772,0.623358399,0.113450017,0.002513322,0.943376387,0.611979396,0.01,-0.115,0.64496631,0.575963412]}

export const support=(old=false)=>pose(old?offset:palm)
const finger=flesh(pose(flick)).points[267]

// Trace the curved end of the band. Roll off the outside edge towards the
// underside as it rises. This assumes the tip can follow that corner.
export function raise(t,approach=0) {
  const corner=[0,-29.417,5.65]
  const pad=around(tilt(Math.min(78,t*.96)),finger,corner)
  const target=around(tilt(-t),pad,[0,5,5.177])
  const offset=add(subtract(target,finger),[0,-.045-approach,0])
  return {press:1,fold:87.59-t,rise:.327,right:pose(shift(flick,offset)),left:support()}
}

// Keep the phone free to turn in space. One way to split this between
// the two wrists is to turn the left palm half as far the other way.
export function drive(turn,returning=false,press=1,clear=0) {
  const upper=swing(returning?relock:unlock,yaw(turn))
  const right=pose(shift(upper,[0,0,1-press+clear]))
  return {turn,press,right,left:support()}
}

// This early pose clears on the outside but its native nail intersects.
export function missed() {
  return {...drive(40),right:pose(crossed)}
}

export function take(out=0,lift=0) {
  const rise=.20-1.70*Math.min(1,out/7)
  const upper=shift(hook,[0,-out,rise+lift-1])
  return {turn:40,press:1,lift,right:pose(upper),left:support()}
}

export function readScreen(mirror=false) {
  if(!mirror) return {angle:118,right:pose(scroll)}
  // Mirror the wrist and hand in the phone's centre, keeping the
  // actual side buttons and the off-centre release where they are.
  const reflect=([i,j,k])=>[-i,j,k]
  const [a,b,c]=scroll.R.map(reflect)
  const left=pose({...scroll,side:'l',R:[a,b,c.map(t=>-t)],wrist:reflect(scroll.wrist)})
  return {angle:-118,left}
}

// With the grip pulled home the receiver stays flush with the case back.
// Only the dial rotates during release. The other rings move axially.
export function locate({angle=0,turn=0,press=0,fold=0,rise=0,lift=0},name) {
  const move=[0,0,lift-press]
  if(name==='dial') {
    const spin=yaw(turn)
    return p=>add(apply(spin,p),move)
  }
  if(name==='hub') return p=>add(p,move)
  if(name==='carrier'||name==='hoop') {
    const spin=yaw(angle), roll=tilt(fold),axis=[0,5,5.85]
    return p=>{
      if(name==='hoop') p=add(around(roll,p,axis),[0,0,rise])
      return add(apply(spin,p),move)
    }
  }
  return p=>p
}
