import { curves } from './curves.mjs'
import { travel, resistance } from './loads.mjs'
import { pad, segments, pressure, contact, makeProfile, field, stroke } from './drive.mjs'

function check(test, why) {
  if (!test) throw Error(why)
}

const [blue] = curves
check(curves.length === 11 && new Set(curves.map(c => c.name)).size === 11, 'specimen list')
for (const c of curves) {
  check(c.up.length === 58 && c.down.length === 58, c.name + ' coverage')
  check([...c.down, ...c.up].every(f => Number.isInteger(f) && f > 0), c.name + ' loads')
}
check(!travel(blue, .60, 2.4, .08).closed, 'force peak before contact')
check(resistance(blue, 2.045, true) < .60, 'endpoint looks reachable')
check(!travel(blue, .80, 2.4, .21).home, 'drag can stop the return')
check(!travel(blue, .80, 2.4, .60).reopened, 'drag can hold a live contact')

const reserved = curves.slice(3)
for (const [force, stroke, closeCount, stopCount] of [
  [.8, 2.4, 8, 8], [.8, 2, 2, 8], [.6, 2.4, 7, 6]
]) {
  const result = reserved.map(c => travel(c, force, stroke, .08))
  const closed = result.filter(r => r.closed).length
  const atStop = result.filter(r => r.stopped).length
  check(closed === closeCount && atStop === stopCount, 'transfer results')
  check(result.every(r => r.home && (!r.closed || r.reopened)), 'unload')
  console.log(force, 'N through', stroke, 'mm |', closed, 'closed |', atStop, 'at stop')
}

const skin = pad(8,1.5)
const flat = segments([[-24,0],[24,0]])
check(pressure(flat,skin,0,8).V === 0, 'touch carries no load')
const plane = pressure(flat,skin,2,6.5,true)
check(Math.abs(plane.V-1) < 1e-10 && plane.H === 0 && Math.abs(plane.M-2)<1e-10, 'flat pad')
const ramp = segments([[-16,-12],[16,12]])
const tilted = pressure(ramp, skin, -3.9,5.2)
check(Math.abs(tilted.H-.6)<1e-10 && Math.abs(tilted.V-.8)<1e-10, 'rotated normal')
const edge = segments([[0, -20],[0,20]])
const wall = pressure(edge,skin,-6.5,7)
check(Math.abs(wall.H-1)<1e-10 && Math.abs(wall.M-7)<1e-10 && wall.V === 0, 'wall thrust')
check(stroke(makeProfile('flat'),blue).top === 0, 'zero traction')
check(stroke(makeProfile('ribs'),blue).top === 0, 'shallow ridges')
const p = makeProfile('shoulder')
const f = contact(p,-3,1,true)
const blocked = contact(makeProfile('shoulder',{share:.25,rim:2}),-3,1)
check(f.H > blocked.H && blocked.fixed > .1 && Math.abs(blocked.V+blocked.fixed-1)<1e-5, 'rim takes load')
check(Math.abs(f.patches.reduce((h,e) => h+e.s*e.force,0)-f.H)<1e-8, 'loaded footprint')
const direct = makeProfile('face')
check(!stroke(direct,blue,{effort:.85}).closed, 'effort ceiling')
const cycle = stroke(direct,blue)
check(cycle.home && cycle.reopened && cycle.closed && cycle.reason === 'stop', 'complete stroke')
check(cycle.frames[0].H === 0 && cycle.frames[0].q === 0, 'resting approach')
check(cycle.frames.at(-1).q === 0 && cycle.frames.at(-1).H === 0, 'release')
check(cycle.work > 1.2 && cycle.work < 1.21 && cycle.delivered > cycle.work+cycle.loss, 'work in mJ')
check(cycle.frames.some(a => a.phase === 'push' && a.peak > 0 && a.q === 0), 'load before motion')
check(!stroke(direct,blue,{idle:.7}).home, 'stuck return')

function challenge(curves, kind, options = {}) {
  const {step = .025, span = 16, floor = .45, offset = 5, idle = .08,
         axisZ = kind === 'face' ? 7 : -2, guide = .25, effort = 1.8, end = -1} = options
  const trials = []
  for (const R of [8,10]) for (const dent of [1,2]) for (const press of [.8,1.2]) {
    const profile = makeProfile(kind, {R, dent})
    const at = field(profile, press, step)
    for (const side of [0,offset]) for (const preload of [.1,.5]) for (const stop of [2.3,2.5]) {
      const config = {step, press, span, idle, floor, axisZ, guide, effort, offset: side, preload, stop, end}
      for (const curve of curves) {
        const run = stroke(profile, curve, config, at)
        const {closed, reopened, home, reason, top, held, delivered, loss, work} = run
        const reach = run.turn < 0 ? 0 : run.frames[run.turn].hand + 12
        const peak = run.peakEffort
        if (delivered - loss < work - 1e-8) throw Error("work balance")
        trials.push({R,dent,press,offset:side,preload,stop,name:curve.name,
                     closed,reopened,home,reason,top,held,reach,peak})
      }
    }
  }
  return trials
}

// Repeat the deliberately difficult controls at a second resolution.
function testGrid(kind, options, expected) {
  const cases = challenge(curves, kind, options)
  const totals = [
    cases.filter(t => t.closed).length,
    cases.filter(t => t.reason === 'stop').length,
    cases.filter(t => t.home).length
  ]
  check(cases.length === 704 && totals.every((x,i) => x === expected[i]), kind + ' grid')
  check(cases.every(c => c.reopened === c.closed), kind + ' opening after release')
  console.log(kind, options, 'closed / stop / home', totals)
  return cases
}

const every = [704,704,704]
for (const step of [.05, .025, .0125]) testGrid('face', {step}, every)
testGrid('shoulder', {}, [308,259,704])
testGrid('face', {idle: .18}, [704,704,576])
testGrid('face', {floor: .8}, [640,635,704])
testGrid('face', {end: -5}, [584,386,704])
for (const [step, atStop] of [[.05,186], [.025,201], [.0125,207]]) {
  const cases = challenge(curves, 'face', {step, span: 6})
  const centred = cases.filter(t => !t.offset && t.reason === 'stop')
  const outside = cases.filter(t => t.offset && t.reason === 'stop')
  check(centred.length === 352 && outside.length === atStop, 'short guide accuracy')
  console.log('6 mm guide', step, 'mm steps | off-centre to stop', outside.length)
}

// Separate check at the hand effort limit, without a moving grid.
// Integrate the pad with midpoint strips. Adjust its height for the
// exposed floor, then the wall gap for the available horizontal force.
function capacity({R, dent, press, effort, floor, axisZ, span, idle, guide, offset}, n = 256) {
  function strip(d, from, to) {
    const reach = Math.sqrt(Math.max(0, R*R - d*d))
    const a = Math.max(-reach, from), b = Math.min(reach, to)
    const w = Math.max(0, b-a)/n
    let force = 0, moment = 0
    for (let j = 0; j < n; j++) {
      const t = a + (j+.5)*w
      const f = w*(R - Math.sqrt(t*t + d*d))
      force += f
      moment += t*f
    }
    return {force, moment}
  }
  function solve(force, target) {
    let a = 0, b = R
    for (let j = 0; j < 32; j++) {
      const d = (a+b)/2
      if (force(d) > target) a = d
      else b = d
    }
    return (a+b)/2
  }
  const scale = strip(R-dent, -R, R).force
  const height = g => solve(z => strip(z, -R, g).force, press*scale)
  const H = effort - floor*press
  if (H <= 0) return {net: 0, gap: R}
  function wall(g) {
    const z = height(g)
    return strip(g, .4-z, 16-z)
  }
  const gap = solve(g => wall(g).force, H*scale)
  const bearing = wall(gap)
  const z = height(gap) + bearing.moment / bearing.force
  const net = H * (1 - 2*guide*(Math.abs(z-axisZ) + Math.abs(offset))/span) - idle
  return {net, gap, z}
}

for (const strips of [128,512]) for (const span of [6,16]) for (const offset of [0,5]) {
  let closed = 0, stopped = 0, minimum = Infinity
  for (const R of [8,10]) for (const dent of [1,2]) for (const press of [.8,1.2]) {
    const {net,gap,z} = capacity({
      R, dent, press, span, offset, guide: .25, idle: .08, floor: .45, axisZ: 7, effort: 1.8
    }, strips)
    check(gap > 3.5 && z > 5 && z < 10, 'inside sweep and moment bounds')
    minimum = Math.min(minimum, net)
    for (const preload of [.1,.5]) for (const stop of [2.3,2.5]) for (const c of curves) {
      // The records use 50 µm bins, so the load steps align with both allowances.
      let q = 0
      while (q < stop-1e-8 && resistance(c, preload+q, true) <= net) q += .05
      if (q >= stop-1e-8) stopped++
      if (Math.round((q+preload)*1000) >= c.close) closed++
    }
  }
  const short = span === 6 && offset === 5
  check(closed === (short ? 252 : 352) && stopped === (short ? 217 : 352), 'continuous force limit')
  check(span !== 16 || minimum > .90, 'minimum available force')
  console.log(strips, 'strips | span', span, 'offset', offset, 'closed', closed, 'stop', stopped)
}
