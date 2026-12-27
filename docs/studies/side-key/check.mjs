import { curves } from './curves.mjs'
import { travel, resistance } from './loads.mjs'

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
