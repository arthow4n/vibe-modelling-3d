import { resistance } from './loads.mjs'

// A 2D section through a translational control. Coordinates in mm, forces in N.
// x increases along the desired stroke, z points up from the landing.
export function section(height, slope = 80, radius = 0.8, facets = 6) {
  if (!Number.isFinite(height) || height < 0 || !(slope > 0 && slope <= 90) ||
      !(radius >= 0) || !Number.isInteger(facets) || facets <= 0) throw RangeError('profile')
  if (!height) return [[-30, 0], [30, 0]]
  const a = slope * Math.PI / 180
  const r = Math.min(radius, height / (2 * (1 - Math.cos(a))))
  const straight = Math.max(0, height - 2 * r * (1 - Math.cos(a))) / Math.sin(a)
  const half = r * Math.sin(a) + 0.5 * straight * Math.cos(a)
  const foot = []
  for (let i = 0; i <= facets; i++) {
    const t = a * i / facets
    foot.push([-half + r * Math.sin(t), r * (1 - Math.cos(t))])
  }
  const crown = foot.map(([x, z]) => [-x, height - z]).reverse()
  return [[-30, 0], ...foot, ...crown, [30, height]]
}

export function segments(points) {
  const edges = []
  for (let i = 1; i < points.length; i++) {
    const [x, z] = points[i-1]
    const dx = points[i][0] - x
    const dz = points[i][1] - z
    const length = Math.hypot(dx, dz)
    if (length < 1e-10) continue
    if (dx < -1e-10) throw RangeError('overhang')
    edges.push({x, z, c: dx / length, s: dz / length, length})
  }
  return edges
}

// For a foundation with line pressure k(R-r)+, integrate the pressure and
// first moment exactly along each straight segment cut by the free pad.
// u runs along the segment from the foot of the perpendicular.
function primitive(u, d, R) {
  return R * u - 0.5 * (u * Math.hypot(u, d) + (d ? d*d * Math.asinh(u/d) : 0))
}

export function pad(R, dent) {
  if (!(R > dent && dent > 0) || !Number.isFinite(R)) throw RangeError('pad section')
  const d = R - dent
  const k = 0.5 / primitive(Math.sqrt(R*R - d*d), d, R)
  return {R, k}
}

export function pressure(edges, skin, X, Z, details = false) {
  const {R, k} = skin
  const patches = details ? [] : null
  let H = 0, V = 0, M = 0, peak = 0
  for (const {x,z,c,s,length} of edges) {
    const dist = Math.abs((X-x)*s - (Z-z)*c)
    if (dist >= R) continue
    const radius = Math.sqrt(R*R - dist*dist)
    const at = (X-x)*c + (Z-z)*s
    const lo = Math.max(-at, -radius)
    const hi = Math.min(length-at, radius)
    if (hi <= lo) continue
    const P = k * (primitive(hi, dist, R) - primitive(lo, dist, R))
    if (P < 1e-12) continue
    const moment = k * (0.5*R*(hi*hi-lo*lo) -
      (Math.hypot(hi,dist)**3 - Math.hypot(lo,dist)**3)/3)
    const localPeak = R - Math.hypot(dist, Math.max(0, lo, -hi))
    H += s*P
    V += c*P
    M += (x*c + z*s + at)*P + moment
    peak = Math.max(peak, localPeak)
    if (details) patches.push({x,z,c,s,from: at+lo, to: at+hi, force: P, centre: at+moment/P})
  }
  return {H, V, M, peak, patches}
}

// Adjust the height of the pad until total upward reaction balances the press.
// A fixed rim can carry a fraction of the width alongside the moving surface.
export function contact(profile, X, press, details = false) {
  const {edges, skin, top, rim = 0, share = 0} = profile
  if (!(press > 0) || !(share >= 0 && share < 1)) throw RangeError('press or rim fraction')
  const {R, k} = skin
  const support = Z => {
    const d = Z - rim
    return share && d < R ? 2 * share * k * primitive(Math.sqrt(R*R-d*d), d, R) : 0
  }
  let lo = Math.max(top, rim), hi = lo + R
  for (let step = 0; step < 21; step++) {
    const mid = 0.5 * (lo + hi)
    const V = pressure(edges, skin, X, mid).V * (1-share) + support(mid)
    if (V < press) hi = mid
    else lo = mid
  }
  const Z = 0.5 * (lo + hi)
  const {H,V,M,peak,patches} = pressure(edges, skin, X, Z, details)
  const fixed = support(Z)
  if (Math.abs(V*(1-share) + fixed - press) > 0.0001) throw RangeError('press exceeds upper contact branch')
  if (patches) for (const patch of patches) patch.force *= 1-share
  return {X,Z,H: H*(1-share), V: V*(1-share), M: M*(1-share), peak, fixed, patches}
}

// The hand approaches from the left. The stationary landing runs underneath
// the upright cap. Count only the exposed vertical bearing strip on the cap.
export function makeProfile(kind, {R = 8, dent = 1.5, height, slope, radius,
                                share = 0, rim = 0, facets} = {}) {
  const skin = pad(R, dent)
  let points
  if (kind === 'face') {
    if (share || rim || !((height ?? 16) > .4)) throw RangeError('exposed face')
    points = [[0, 0.4], [0, height ?? 16]]
  } else if (kind === 'ribs') {
    points = [[-30,0]]
    for (let x = -6; x <= 3; x += 2.25) {
      points.push([x-.85,0], [x-.25,.5], [x+.25,.5], [x+.85,0])
    }
    points.push([30,0])
  } else if (kind === 'flat' || kind === 'shoulder') {
    points = section(kind === 'flat' ? 0 : height ?? 5, slope, radius, facets)
  } else throw RangeError('surface')
  const top = Math.max(...points.map(p => p[1]))
  return {kind, skin, top, share, rim, points, edges: segments(points)}
}

// The only horizontal drive credited to the moving part comes from normals.
// Friction against the stationary landing spends hand effort.
export function field(profile, press, step = .025) {
  if (!(step > 0) || !(press > 0)) throw RangeError('field')
  const cache = new Map()
  const face = profile.kind === 'face'
  const landing = face && {skin: profile.skin, edges: segments([[-30,0],[0,0]]), top: 0}
  const floor = face && contact(landing, -12, press)
  const width = face && Math.sqrt(profile.skin.R**2 - floor.Z**2)
  return function sample(index, details = false) {
    if (!details && cache.has(index)) return cache.get(index)
    const X = index * step
    let out
    if (face) {
      if (X >= 0) throw RangeError('pad centre crossed face')
      const {Z} = X <= -width ? floor : contact(landing, X, press)
      const a = pressure(profile.edges, profile.skin, X, Z, details)
      out = {...a, X, Z, fixed: press}
    } else {
      out = contact(profile, X, press, details)
    }
    if (!details) cache.set(index, out)
    return out
  }
}

export function reactions(a, p) {
  const {H, V, M, fixed} = a
  const pitch = M - p.axisZ*H - p.axisX*V
  const pair = Math.max(Math.abs(V), 2*Math.abs(pitch) / p.span)
  const yaw = 2*Math.abs(p.offset*H) / p.span
  const drag = p.idle + p.guide*(pair + yaw)
  return {drag, net: H - drag, effort: H + p.floor*fixed, pitch, pair, yaw}
}

export const standard = {
  start: -12, end: -1, press: 1, effort: 1.8, floor: .45, offset: 0,
  guide: .18, idle: .05, span: 16, axisZ: -2, axisX: -2,
  preload: .3, stop: 2.4, step: .025
}

// Advance the hand on a displacement grid with a force ceiling. The slider
// has its own coordinate. Cross only intervals whose resistance is overcome.
// Reverse travel uses the upstroke. No spring assistance during the push.
export function stroke(profile, curve, options = {}, sample) {
  const p = {...standard, ...(profile.kind === 'face' ? {axisZ: 7} : {}), ...options}
  const {step, press, effort, preload, stop, idle} = p
  if (!(step > 0 && step <= .05 && stop > 0 && preload >= .1 && stop + preload <= 3.0000001 &&
        p.span > 0 && idle >= 0 && p.guide >= 0 && p.floor >= 0 && effort > 0 &&
        p.start < p.end && p.end < 0 && press > 0)) throw RangeError('drive')
  const tick = mm => {
    const n = Math.round(mm/step)
    if (Math.abs(n*step - mm) > 1e-8) throw RangeError('travel must fit the grid')
    return n
  }
  const last = tick(stop), begin = tick(p.start), end = tick(p.end)
  tick(.05)
  tick(preload)
  const at = sample ?? field(profile, press, step)
  let q = 0, hand = begin, max = 0, reason = 'sweep'
  let work = 0, delivered = 0, loss = 0, peakEffort = 0
  const frames = []
  function state(i, j) {
    const a = at(i-j)
    return {...a, ...reactions(a,p)}
  }
  function advance(i, phase) {
    let a = state(i,q)
    const forward = q < last && a.net >= resistance(curve, preload + q*step, true)
    if (forward) {
      while (q < last) {
        const load = resistance(curve, preload + q*step, true)
        const b = state(i,q+1)
        if (Math.min(a.net, b.net) < load || Math.max(a.effort, b.effort) > effort) break
        work += step * load
        delivered += step * (a.H + b.H) / 2
        loss += step * (a.drag + b.drag) / 2
        q++
        a = b
      }
    } else {
      while (q > 0 && a.H + a.drag < resistance(curve, preload + q*step, false)) {
        const b = state(i,q-1)
        if (b.H + b.drag >= resistance(curve, preload + q*step, false)) break
        q--
        a = b
      }
    }
    max = Math.max(max,q)
    if (phase === 'back') a.effort = a.H - p.floor*a.fixed
    const stem = preload + q*step
    frames.push({...a, phase, hand: i*step, q: q*step, stem, demand: resistance(curve, stem, true)})
    return a
  }
  for (; hand <= end; hand++) {
    const push = state(hand,q).effort
    if (push > effort) {
      reason = 'effort'
      hand--
      break
    }
    peakEffort = Math.max(peakEffort, push, advance(hand, 'push').effort)
    if (q === last) {
      reason = 'stop'
      break
    }
  }
  const turn = frames.length - 1
  const held = q*step
  for (let i = Math.min(end, hand)-1; i >= begin; i--) advance(i, 'back')
  while (q > 0 && idle < resistance(curve, preload + q*step, false)) q--
  const top = max*step
  const home = q === 0
  const closed = Math.round(1000*(preload+top)) >= curve.close
  const reopened = closed && Math.round(1000*(preload+q*step)) <= curve.open
  return {frames, turn, held, top, home, closed, reopened,
          work, delivered, loss, peakEffort, reason, rest: q*step}
}
