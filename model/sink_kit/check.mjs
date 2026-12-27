import {normal,checkSolid} from '../../docs/objects/solids.mjs'
import {kit as k,hood,rack,contents,attempt,squeeze,pushLoad,roofGrip} from '../../docs/objects/sink-kit.mjs'
import {liftGap,padProbe} from '../../examples/fit/clearance.mjs'

// The hood moves in +Y relative to a fixed tray. Sweep its downward
// ceiling triangles to the back. A point on a vertical scan of that sweep
// reaches its minimum on the triangle itself or on one of its three edges.
function sweptRoof(shell,k) {
  const end = k.D+1
  const p = shell.points, n = p.length
  const points = p.concat(p.map(([x,y,z]) => [x,end,z])), faces = []
  for (const f of shell.faces) {
    const [a,b,c] = f.map(i => p[i])
    if (Math.min(a[2],b[2],c[2])<k.H+k.g+k.s-k.outerR-1e-5) continue
    const v = normal(a,b,c)
    if (v[2]>=-1e-9 || Math.min(a[1],b[1],c[1])>=k.D) continue
    faces.push(f)
    for (let j=0; j<3; ++j) {
      let i = f[j], m = f[(j+1)%3]
      if (p[i][0]===p[m][0]) continue
      if (p[i][0]<p[m][0]) [i,m] = [m,i]
      faces.push([i,m,i+n],[m,m+n,i+n])
    }
  }
  return {points,faces}
}

function pickup(k,tray,items) {
  const {min,cos,sin,PI} = Math
  const side = padProbe(tray,[30,33,0],[61,117,43])
  const mouth = padProbe(tray,[69,18,0],[114,45,46])
  const underside = padProbe(items[5][2],[95,18,7],[114,45,38])
  const tail = r => {
    let path=Infinity, tube=Infinity
    for (let i=0; i<=60; ++i) {
      const p = i<36 ? [83,k.tubeY,48-i] : [83+(i-36)*.65,k.tubeY,12.7]
      path = min(path,mouth(p,r))
      tube = min(tube,underside(p,r))
    }
    return {path,tube}
  }
  const grip = r => {
    let path=Infinity
    const z = k.seat+15*Math.hypot(1,k.slope)
    for (const dir of [-1,1]) for (let i=0; i<=110; ++i) {
      const t = i<=40?0:min(1,(i-40)/30)
      const theta = 12.5*t*PI/180
      const u = (15+r)*cos(theta)+.4*(1-t)
      const lift = i<=40 ? (40-i)*.8 : Math.max(0,i-70)*.8
      const p = [46,k.brushY+dir*u,z-(15+r)*sin(theta)+lift]
      path = min(path,side(p,r))
    }
    return path
  }
  return [8,9,9.5,10,10.5,11].map(radius => ({radius,brush:grip(radius),...tail(radius)}))
}

function compare(k) {
  const ranges = {}
  let n = 0
  function save(key,x) {
    const [a,b] = ranges[key] || [Infinity,-Infinity]
    ranges[key] = [Math.min(x,a), Math.max(x,b)]
  }
  for (const aim of [5,k.aim,11]) for (const t of [1.5,1.6,1.7])
    for (const E of [1300,2100,2600]) for (const radius of [8,10,11.5])
      for (const stroke of [5.5,5.75,6]) {
        const p = squeeze(k,stroke,{aim,t,E,radius,loss:.6})
        for (const key of ['force','rootStrain','margin','front','back','stop','pad']) {
          save(key,p[key])
        }
        n++
      }
  const pressed = squeeze(k,5.75), free = squeeze(k,0)
  function drive(x) {
    let count = 0, binds = 0, peak = 0, aboveSeven = 0
    for (const mu of [.18,.32,.45,.55]) for (const massX of [117,137,156])
      for (const weight of [1.2,3.8,5.1]) for (const miss of [-8,0,8])
        for (const braceY of [20,k.brace,27]) {
          let maximum = 0
          // At fixed hand positions and sign, the shortest remaining
          // diagonal gives the largest force. Check both ends of each phase.
          for (const [slide,p] of [[0,pressed],[14,pressed],[14,free],[28,free]]) {
            const load = pushLoad(k,p,{mu,slide,weight,massX,pushX:x+miss,braceY})
            maximum = Math.max(maximum,load.total)
          }
          if (maximum===Infinity) binds++
          else peak = Math.max(peak,maximum)
          if (maximum>7) aboveSeven++
          count++
        }
    return {x,count,binds,aboveSeven,peak}
  }
  const byPosition = [34.5,115,120,125,130,135,153,221].map(drive)
  return {n,ranges,byPosition}
}

function handFits(k,skin) {
  const grip = padProbe(skin,[101,0,38],[149,49,66])
  const port = padProbe(skin,[96,94,5],[154,98,35])
  const side = padProbe(skin,[-6,0,0],[1,36,37])
  let brace=Infinity, opening=Infinity, thumb=Infinity
  for (const r of [8,10,11.5]) {
    const {Y,Z} = roofGrip(k,r)
    brace = Math.min(brace,grip([k.rearX,Y,Z],r))
    for (const e of [-8,0,8]) {
      // The shank is a cylinder passing through the same cross section.
      opening = Math.min(opening,port([k.rearX+e,k.D+k.g,19.85],r))
    }
    for (const aim of [5,7.8,11]) for (const travel of [0,5,14])
      for (let i=0; i<=12; ++i) {
        const [x,y] = squeeze(k,i/2,{radius:r,aim}).tip
        thumb = Math.min(thumb,side([x,y-travel,k.zone],r))
      }
  }
  return {brace,opening,thumb}
}

function verify(ok,message) {
  if (!ok) throw Error(message)
}

const skin = hood(k), tray = rack(k)
const parts = contents(k)
const solids = [skin,tray,rack(k,squeeze(k,5.75))].map(checkSolid)
verify(solids[0].genus===2 && solids.slice(1).every(s => s.genus===1),'Topology')
const report = compare(k)
for (const key of ['margin','front','back','stop','pad']) {
  verify(report.ranges[key][0]>0,'Release hits '+key)
}
verify(report.n===243 && report.ranges.force[1]<7.2,'Force window')
const central = report.byPosition.find(x => x.x===k.rearX)
verify(central.count===324 && central.aboveSeven===0,'Move the rear grip')
verify(report.byPosition[0].binds>0,'Missing corner failure')

const free = attempt(k,{})
verify(free.stop==='ready' && free.slide===28,'Complete stroke')
verify(attempt(k,{stroke:0}).stop==='caught','Push must meet the stop')
verify(attempt(k,{stroke:2}).stop==='caught','Early push')
verify(attempt(k,{force:1}).stop==='stall','Insufficient force')
verify(attempt(k,{force:0}).slide===0,'Squeeze cannot open the tray')
verify(attempt(k,{pushX:34.5,mu:.55,force:8}).stop==='bind','Corner control')
verify(k.ramp-14<k.notch,'Tooth must clear the side before release')
const fingers = handFits(k,skin)
verify(Math.abs(fingers.brace)<1e-6 && fingers.opening>1 && fingers.thumb>.6,'Hand paths')
const reach = pickup(k,tray,parts)
verify(reach.filter(row => row.radius<=10.5).every(row =>
  Math.min(row.path,row.brush,row.tube)>.5),'Leave more space to pick up the contents')

// Known positive, touching and interpenetrating controls for the same clipping code.
const low = {points:[[0,0,0],[4,0,0],[0,4,0]],faces:[[0,1,2]]}
for (const dz of [-1,0,1]) {
  const high = {points:[[0,3,dz],[3,3,dz],[3,0,dz]],faces:[[0,1,2]]}
  verify(Math.abs(liftGap(low,high).gap-dz)<1e-9,'Clipped height')
}
const roof = sweptRoof(skin,k)
const clearances = []
for (const [label,,mesh] of [['Tray',null,tray],...parts]) {
  const below = mesh===tray ? null : liftGap(tray,mesh).gap
  const above = liftGap(mesh,roof).gap
  verify(below===null || (Number.isFinite(below) && below>-.00001),'Blocked pickup '+label)
  verify(Number.isFinite(above) && above>(mesh===tray?.4:3),'Roof hits '+label)
  clearances.push({label,below,above})
}
// Loading and lifting are independent since the two articles have disjoint Y ranges.
const ys = ([,,part]) => part.points.map(p => p[1])
const separate = Math.min(...parts.slice(0,5).flatMap(ys))-Math.max(...parts.slice(5).flatMap(ys))
verify(separate>4,'Articles overlap')
console.log(JSON.stringify({solids,report,reach,fingers,clearances,separate},null,2))
