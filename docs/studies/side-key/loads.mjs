// The conservative force envelope is upstream of the state observations.
// Input unit mm. Each bin covers the interval traversed, including its ends.
export function resistance(curve, mm, outward) {
  const pos = (mm * 1000 - 100) / 50
  if (!(pos >= -1e-8 && pos <= 58 + 1e-8)) throw RangeError('travel outside measured bins')
  const bin = outward ? Math.floor(pos + 1e-8) : Math.ceil(pos - 1e-8) - 1
  const i = Math.max(0, Math.min(57, bin))
  return (outward ? curve.down[i] : curve.up[i]) / 1000
}

export function travel(curve, available, end, reverseDrag) {
  if (!(available >= 0 && reverseDrag >= 0 && end > 0.1 && end <= 3)) throw RangeError('limit')
  let reached = 100
  while (reached < 1000*end && resistance(curve, reached/1000, true) <= available) {
    reached = Math.min(reached + 50, 1000*end)
  }
  let rest = reached
  while (rest > 100 && resistance(curve, rest/1000, false) > reverseDrag) {
    rest = Math.max(100, 50 * Math.floor((rest-1e-7)/50))
  }
  return {
    reached, rest, stopped: reached >= 1000*end, closed: reached >= curve.close,
    reopened: reached >= curve.close && rest <= curve.open, home: rest === 100
  }
}
